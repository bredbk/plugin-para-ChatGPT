"""Capas vetoriais para os exemplos Scarlett, usando o mesmo elenco da animação."""
from contextlib import contextmanager
from pathlib import Path
import skia as sk
from estudio.episodio import Episodio, Movimento
from estudio.poses import Pose
from estudio.scarlett import (Cenario, Gato, Pincel, adesivo, TINTA,
                             PAPEL, VERMELHO, OURO, largura_do_texto)
BASE=Path(__file__).resolve().parent/'exemplos'
PLANOS=[
  ('Larry','sono','DORMIR É','TRABALHO?'),
  ('Dewey','caixa','A CAIXA','MIOU!'),
  ('Willow','cidade','5 ANOS','DEPOIS...'),
  ('Stubbs','gancho','GATO','PREFEITO?'),
  ('Truffles','exemplo','ELA USA','ÓCULOS?'),
]
@contextmanager
def plano(c,x,y,k,u=0,v=0):
    c.save()
    c.translate(x,y)
    c.scale(k,k)
    c.translate(-u,-v)
    try: yield
    finally: c.restore()

def manchete(d,cor,a,b):
    d.caixa(0,0,720,348,cor)
    d.texto(360,102,a,102,PAPEL,600,5)
    n=min(110,110*556/largura_do_texto(b,110))
    x=360-(largura_do_texto(b,n)+84)/2
    d.pol([(x,192),(720-x,185),(710-x,250),(720-x,311),(x,317),(x+10,250)],VERMELHO)
    d.texto(360,248,b,n,PAPEL,563,1)

def tribuna(d):
    d.caixa(93,980,534,400,'#995139',14,TINTA,7)
    d.caixa(133,1035,454,308,'#b77046',13,TINTA,6)
    d.caixa(60,949,600,70,'#db9158',16,TINTA,7)
    d.oval(360,1136,85,85,OURO,TINTA,6)
    d.pata(360,1155,1.98,'#995139')
    c=d.c
    c.save()
    c.translate(32,21)
    d.linha([(584,911),(584,897),(529,865)],TINTA,20)
    d.linha([(584,911),(584,897),(529,865)],'#8695a5',9)
    d.caixa(535,904,92,25,'#51516a',13,TINTA,5)
    c.save()
    c.translate(1,16)
    c.rotate(30,525,837)
    d.caixa(460,799,117,74,'#4b5264',36,TINTA,6)
    d.caixa(531,802,13,68,'#8e9bad',6,TINTA,3)
    c.restore()
    c.restore()

def ator(c,g,acao,angulo,cauda=0,espelho=False,apoio=None):
    m=Movimento(ator='g',acao=acao,de=.5,ate=.5)
    q=Pose(0,0,0,0,0,angulo,0,0,0)
    extra=dict(olhar=0,abraco=0,cauda=cauda,alcance=0,alvo=(0,0))
    def face(d):
        c.save()
        c.rotate(angulo,246,230)
        g.cabeca(d,1.4,m,q,0,extra,1.4,3)
        c.restore()
    if espelho:
        c.translate(492,0)
        c.scale(-1,1)
    if cauda:
        c.save()
        if acao=='alcançar':
            c.translate(492,0)
            c.scale(-1,1)
        c.translate(0,462)
        c.scale(1,.70)
        c.translate(0,-462)
        adesivo(c,lambda p:g.cauda(p,1.0,cauda,m.emocao),9)
        c.restore()
    def corpo(p):
        g.tronco(p,q,extra)
        face(p)
    c.save()
    if apoio is not None:
        c.clipRect(sk.Rect.MakeLTRB(-100,0,600,402))
    adesivo(c,corpo,9)
    c.restore()
    if apoio is not None:
        apoio()
    def patas(p):
        for lado in [-1,1]:
            x,y=246+lado*65,427
            if acao=='alcançar' and lado>0:
                x,y=350,307
            if apoio is not None:
                x,y=246+lado*71,397
                p.oval(x,y,37,28,g.patas,TINTA,4.8)
                if not p.folga:
                    for r in (-9,10):
                        p.arco(x+r,y+23,5,10,200,315,3)
            else:
                p.oval(x,y,25,34,g.patas,TINTA,4)
    patas(Pincel(c))

def quadro(c,i):
    nome,idc,a,b=PLANOS[i]
    ep=Episodio.model_validate_json((BASE/(nome.lower()+'-v2.json')).read_text('utf-8-sig'))
    cena=next(sc for sc in ep.cenas if sc.id==idc)
    cen=Cenario(ep,'pt')
    gato=Gato(ep.personagens['o' if i==4 else 'g'])
    d=Pincel(c)
    c.save()
    c.translate(0,[0,43,-38,12,-40][i])
    if i==2:
        c.translate(67,0)
    if i in (1,4):
        _,parede,rodape,piso=cen.paleta(cena)
        cen._interno(d,cena,parede,rodape,piso,'#8fd0de',False,False)
    else:
        c.drawPicture(cen.desenhar(cena))
    c.restore()
    manchete(d,cen.paleta(cena)[0],a,b)
    if i==0:
        with plano(c,360,1178,1.59,360,1042):
            cen.objeto(d,cena.model_copy(update={'posicao':.5}),1,3)
    if i in (0,1,3):
        k=[1.29,1.38,0,1.41][i]
        y=[942,915,0,968][i]
        def apoio():
            c.save()
            c.translate(246,397)
            c.scale(1/k,1/k)
            c.translate(-360,-y)
            if i==1:
                with plano(c,360,y,2.14,360,921):
                    cen.objeto(d,cena.model_copy(update={'posicao':.5}),1,3)
            elif i==3:
                tribuna(d)
            else:
                d.caixa(121,918,478,115,'#62b5a0',47,TINTA,6)
            c.restore()
        with plano(c,360,y,k,246,397):
            ator(c,gato,'dormir' if i==0 else 'parar',[-3,-9,0,0][i],apoio=apoio)
    else:
        d.oval(360,1170,209,25,'#2a1c1440')
        with plano(c,360,1172,1.42,246,532):
            ator(c,gato,'alcançar' if i==4 else 'parar',3 if i==2 else -3,
                 cauda=.83 if i==2 else .8,espelho=False)

ESPECIAIS = {"winnie": "winnie-v1.1", "victor": "victor-v1", "chamine": "chamine-v1"}
NOMES = [nome.lower() for nome, *_ in PLANOS]


def desenhar(canvas, nome):
    if nome in NOMES:
        quadro(canvas, NOMES.index(nome))
        return
    from .scarlett import DiretorScarlett

    ep = Episodio.model_validate_json((BASE / (ESPECIAIS[nome] + ".json")).read_bytes())
    dr = DiretorScarlett(ep, {"idioma": "pt", "fps": 60, "quadros": 1, "cenas": []}, 216)
    d = Pincel(canvas)
    if nome == "winnie":
        from .winnie import capa
        capa(d, dr, ep.cenas[2].elenco[0])
        manchete(d, "#263858", "E A", "MAMÃE?")
    elif nome == "chamine":
        from .chamine import capa
        capa(d, dr.atores["g"], ep.cenas[9].elenco[0])
        manchete(d, "#213e55", "QUEM MIOU", "NA CHAMINÉ?")
    else:
        from .victor import vitrine
        vitrine(d, dr.atores["g"], ep.cenas[0].elenco[0], .21, 3, .78, True)
        manchete(d, "#185547", "QUAL DELAS", "DÁ MEDO?")


def render(nome, pasta):
    pasta.mkdir(parents=True, exist_ok=True)
    arquivo = pasta / f"{nome}-Scarlett.png"
    if arquivo.exists():
        raise FileExistsError(arquivo)
    surface = sk.Surface(2160, 3840)
    with plano(surface.getCanvas(), 0, 0, 3):
        desenhar(surface.getCanvas(), nome)
    surface.makeImageSnapshot().save(str(arquivo))
    return arquivo


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("nome", choices=NOMES + list(ESPECIAIS))
    parser.add_argument("pasta", type=Path)
    args = parser.parse_args()
    print(render(args.nome, args.pasta))
