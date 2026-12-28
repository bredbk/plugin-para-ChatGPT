"""Desenha em blocos independentes, sem transferir matrizes de 6 MB entre processos."""
import tempfile,subprocess,os
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import av, skia as sk,imageio_ffmpeg
from estudio.scarlett import DiretorScarlett, Pincel
from estudio.episodio import Episodio
from estudio.efeitos import compor_efeitos
from zebby_arte import DiretorZebby,efeitos
trad={'Você perdeu':'Are you','uma gata?':'missing a cat?', 'Sim!':'Yes!', 'LIDO':'READ','Nova York':'New York','DIAS':'DAYS','DEZ • 2023':'DEC • 2023','AULAS DE GATO':'CAT SCHOOL'}
trad.update({'Família'[:i]:'Family'[:i] for i in range(1,8)})
trad.update({'TOC!':'TAP!', 'CREC!':'CREAK!', 'Alô?':'Hello?'})
texto=Pincel.texto
def rotulo(d,x,y,s,*a,**k):
    return texto(d,x,y,trad.get(s,s),*a,**k)
def diretor(ep,tl,w=1080,f=1):
    return (DiretorZebby if ep.id=='zebby' else DiretorScarlett)(ep,tl,w,f)
def iniciar(ep,tl,w):
    global D
    Pincel.texto=rotulo
    D=diretor(Episodio.model_validate_json(ep),tl,w)
def bloco(info):
    path,ini,fim,capa=info
    with av.open(str(path),'w') as out:
        st=out.add_stream('libx264',rate=D.fps)
        ctx=st.codec_context
        ctx.width,ctx.height,ctx.pix_fmt=D.saida,D.saida*16//9,'yuv420p'
        ctx.options={'preset':'veryfast','crf':'17','threads':'2','bf':'0'}
        for q in range(ini,fim):
            D.pintar(q)
            if q==capa:D.sup.makeImageSnapshot().save(str(path.parents[1]/'capa.png'))
            a=D.sup.toarray(colorType=sk.kBGRA_8888_ColorType)
            frame=av.VideoFrame.from_ndarray(a,format='bgra')
            frame.pts=q-ini
            for p in st.encode(frame):out.mux(p)
        for p in st.encode():out.mux(p)
def exportar(self,pasta):
    with tempfile.TemporaryDirectory(dir=pasta) as tmp:
        n=self.tl['quadros']
        capa=min(self.fim-1,self.tl['cenas'][0]['quadro_fim']*2//3)
        k=4*max(1,round(n/880))
        blocos=[(Path(tmp)/f'{i}.mp4',n*i//k,n*(i+1)//k,capa) for i in range(k)]
        with ProcessPoolExecutor(4,initializer=iniciar,initargs=(self.ep.model_dump_json(),self.tl,self.saida)) as pool:
            list(pool.map(bloco,blocos))
        f=Path(tmp)/'lista.txt'
        f.write_text(''.join(f"file '{p.name}'\nduration {(b-a)/self.fps:.9f}\n" for p,a,b,_ in blocos))
        subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-v','error','-y','-f','concat','-i',str(f),'-c','copy',str(pasta/'silencioso.mp4')],check=True)
def configurar(prod):
    DiretorScarlett.exportar=exportar
    prod.DiretorScarlett=diretor
    prod.compor_efeitos=lambda ep,tl:efeitos(tl) if ep.id=='zebby' else compor_efeitos(ep,tl)
    prod.credito_da_voz=lambda _: 'Narration: Pocket TTS 24L, Alba (Kyutai).'

