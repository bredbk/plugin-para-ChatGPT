"""Direção de fala PT. Seleciona tomadas reais sem corrigir a altura da voz."""
import numpy as np
from scipy.signal import find_peaks

def curva(y,sr):
    # Autocorrelação normalizada em janelas de 50 ms, um ponto por 10 ms.
    x=y[::3].astype(float)
    hz=sr//3
    w=hz//20
    if len(x)<w or w<121:return np.array([])
    xx=np.lib.stride_tricks.sliding_window_view(x,w)[::hz//100]
    xx=xx-xx.mean(axis=1,keepdims=True)
    pw=np.cumsum(xx**2,axis=1)
    ac=np.fft.irfft(abs(np.fft.rfft(xx,n=1024))**2,n=1024)[:,:120]
    a=ac[:,1:]/np.sqrt(pw[:,-2:-121:-1]*(pw[:,-1:]-pw[:,:119])+1e-16)
    pitch=np.full(len(xx),np.nan)
    # Cada quadro guarda os tons possíveis, e o caminho contínuo decide entre eles. Escolher quadro a
    # quadro trocava 107 por 216 Hz no fim da fala, e uma pergunta que descia parecia subir.
    caminho,antes=[],None
    for k,r in enumerate(a):
        if pw[k,-1]<pw[:,-1].max()*.002: continue
        peaks=find_peaks(r,height=.53)[0]+1
        peaks=peaks[(peaks>hz/280)&(peaks<hz/70)]
        if len(peaks):
            nota,oitava=r[peaks-1]-.0005*peaks,np.log2(hz/peaks)
            volta=np.full(len(peaks),-1)
            if antes is not None and k-antes[0]<=12:
                m=antes[2][None,:]-1.5*abs(oitava[:,None]-antes[1][None,:])
                volta=m.argmax(axis=1);nota=nota+m.max(axis=1)
            caminho.append((k,peaks,volta,nota))
            antes=k,oitava,nota
    i=-1
    for k,peaks,volta,nota in reversed(caminho):
        if i<0:i=int(nota.argmax())
        pitch[k]=hz/peaks[i]
        i=int(volta[i])
    return pitch

def direcao(c):
    if c.get('tom_pt','auto')!='auto':return c['tom_pt']
    txt=c['texto']['pt'].rstrip(' ”’"')
    if txt.endswith('?'):return 'pergunta'
    if any(a in txt.lower() for a in ('quer dizer ', 'significa ', 'em outras palavras', 'ou seja,', 'é que ')):return 'explicacao'
    return 'natural'

def medidas(f):
    pitch=curva(f.y,f.sr)
    hz=pitch[np.isfinite(pitch)]
    if len(hz)<16:return [0,0,0]
    return [round(np.median(hz)),round(np.median(hz[-26:-13])),round(np.percentile(hz[-11:],70))]


def aviso_pergunta(cena,f):
    """Pergunta que termina descendo costuma soar neutra. O aviso não reprova: quem decide é o ouvido."""
    if direcao(cena)!='pergunta':return None
    medio,anterior,final=medidas(f)
    if not medio or final>=anterior:return None
    return (f"a pergunta termina descendo ({anterior} para {final} Hz). Ouça. Se soar neutra, compare leituras "
            "com direcao_pt.py ou termine a frase com “, hein?” ou “, vai?”")


def selecionar(cena,gerar,quantidade):
    """O autor pode fixar a tomada após audição. As medidas orientam a pré-seleção."""
    t=direcao(cena)
    if 'pt' in (cena.get('tomada') or {}) or t=='natural':
        f=gerar((cena.get('tomada') or {}).get('pt',0))
    else:
        alternativas=[]
        for i in range(min(quantidade,6 if t=='pergunta' else 3)):
            voz=gerar(i)
            medio,anterior,final=medidas(voz)
            alvo=(final-anterior)/max(medio,1)
            custo=abs(alvo-.34) if t=='pergunta' else abs(medio-127)/95+max(0,alvo)
            custo+=abs(voz.caracteres_por_s-15.6)*.055
            alternativas.append(((len(voz.problemas),not medio,custo),voz))
        f=min(alternativas,key=lambda a:a[0])[1]
    if t=='explicacao':f.y=f.y*10**(-1.4/20)
    return f
