"""Audição de tomadas naturais do Rafael para os próximos episódios Scarlett.
Uso a partir da raiz: python -m estudio.direcao_pt estudio/exemplos/winnie-v1.1.json saidas/Nome/Tom
"""
import os
from pathlib import Path
import argparse
from estudio.episodio import Episodio
from estudio.narracao import narrador
from estudio.voz.timeline import Cache,fala_da_cena,semente_da_cena,sintetizar_fala
from estudio.voz.audio import fim_do_som,gravar_wav
from estudio.voz.entonacao import direcao,medidas

def main():
    p=argparse.ArgumentParser()
    p.add_argument('json',type=Path);p.add_argument('destino',type=Path)
    p.add_argument('--cenas',nargs='*');p.add_argument('--inicio',type=int,default=0)
    p.add_argument('--quantidade',type=int)
    a=p.parse_args()
    ep=Episodio.model_validate_json(a.json.read_bytes()).voz()
    ids = {c["id"] for c in ep["cenas"]}
    if a.cenas and set(a.cenas) - ids:
        p.error("Cena não encontrada no roteiro")
    if a.inicio < 0 or a.inicio >= 100 or (a.quantidade is not None and a.quantidade < 1):
        p.error("Use índices de 0 a 99 e uma quantidade positiva")
    from estudio.fila import Fila
    os.environ['ESTUDIO_MOTOR_PT']='pocket'
    cache=Cache(Fila().base/'cache'/'pt')
    motor=narrador('local','pt')
    cfg=ep['idiomas']['pt']
    motor.configurar(cfg.get('temperatura'),cfg.get('passos'))
    a.destino.mkdir(parents=True,exist_ok=True)
    faixas=[]
    for c in ep['cenas']:
        if a.cenas and c['id'] not in a.cenas:continue
        d=direcao(c)
        txt=fala_da_cena(c,'pt',ep.get('dicionario_pronuncia',{}).get('pt'),ep.get('nomes_foneticos',{}).get('pt'))
        if d=='explicacao':txt=txt.rstrip('!.')+'.'
        n=a.quantidade or {'pergunta':6,'explicacao':3,'natural':1}[d]
        if a.inicio+n>100:
            p.error("A última tomada deve ser no máximo 99")
        faixas.extend((i,c['id'],txt,d) for i in range(a.inicio,a.inicio+n))
    for i,k,txt,d in sorted(faixas,key=lambda f:f[0]):
        f=sintetizar_fala(motor,txt,'pt',1.0,semente_da_cena(cfg['semente'],k,i),cache,1,None,False)
        y=f.y*10**(-1.4/20) if d=='explicacao' else f.y
        gravar_wav(str(a.destino/f'{k}-{i}.wav'),y,f.sr)
        print(k,i,d,round(fim_do_som(f.y,f.sr),2),round(f.caracteres_por_s,1),medidas(f),f.problemas,flush=True)
if __name__=='__main__':main()
