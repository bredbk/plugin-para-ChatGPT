"""O miado da chaminé. Episódio 09 no palco Scarlett."""
from math import sin,cos,pi
from dataclasses import replace
from .scarlett import (Pincel,Humano,VERMELHO,OURO,TINTA,PAPEL,BRANCO,sk,tinta,pose,ease,adesivo)
from .presepio import plano,estrela
from .victor import brilho,bola
from .geometria import piso_x

MEL='#ffc565'
PINHO='#19564c'
TIJOLO='#bb5c47'
CEU='#233950'
CREME='#ffedc9'

def miado(sr,dur,k):
    """Efeito curto do visitante atrás da lareira. Formantes por síntese aditiva."""
    import numpy as np
    u=np.arange(int(dur*sr))/sr
    x=u/dur
    interp=lambda v:np.interp(x,[0,.13,.34,.56,.77,.93,1],v)
    hz=k*interp([516,710,859,791,582,456,429])+8*np.sin(47*u)
    fase=2*pi*np.cumsum(hz)/sr
    volume=interp([0,.47,.95,1,.64,.15,0])
    centro=interp([2100,2620,2520,1850,1170,1060,950])
    onda=sum((.36/h+.67*np.exp(-((hz*h-centro)/550)**2)+.13*np.exp(-((hz*h-3580)/730)**2))*np.sin(fase*h+.31*h) for h in range(1,9))
    return .128*volume*onda

def manchas(d,x):
    d.oval(246,218,198,165,'#34323e')
    d.oval(x,326,110,62,'#fff9ec')
    d.oval(x,283,58,43,'#f2e7d7')
    for j in (-1,1):
        d.oval(x+j*106,267,37,29,'#524952')
        for i in range(3):
            d.oval(x+j*(25+i*15),305+6*sin(i*4+j),6,4,'#ada0a0')
    for a,b,r in ((-18,115,7),(12,138,4),(-33,132,4),(-22,146,3),(22,122,8)):
        d.oval(x+a,b,r,r*.85,'#867a75')

def lacinho(d,x,y,k):
    with plano(d,x,y,k):
        for j in (-1,1):
            d.pol([(0,0),(j*11,41),(j*25,32),(j*13,0)],VERMELHO,TINTA,3)
            with plano(d,20*j,-7,1,giro=-j*23):
                d.oval(0,0,24,17,VERMELHO,TINTA,4)
        d.oval(0,0,12,13,'#ed6051',TINTA,3)

def guirlanda(d,x,y,r):
    d.oval(x,y,r,r,None,PINHO,.4*r)
    for j in range(14):
        a=pi*j/7
        with plano(d,x+.81*r*cos(a),y+.81*r*sin(a),r/65,giro=j*180/7):
            d.oval(0,0,14,19,'#387658' if j%2 else PINHO)
            d.oval(0,0,7,7,OURO if j%2 else '#ec5642')
    lacinho(d,x,y+r*.75,r/74)

def meia(d,x,y,lado):
    with plano(d,x,y,.88,giro=lado*10):
        d.caixa(-22,-2,44,86,'#bd3b48',18,TINTA,4)
        d.oval(lado*17,68,32,21,'#bd3b48',TINTA,4)
        d.oval(lado*9,58,15,14,'#bd3b48')
        d.caixa(-29,-4,58,24,CREME,8,TINTA,4)
        brilho(d,0,41,11)

def rua(d,t):
    d.caixa(-200,200,1150,1120,CEU)
    d.oval(143,503,48,48,'#ffdf91')
    for j in range(24):brilho(d,(j*277)%820-50,432+(j*91)%217,4+2*sin(t*2+j))
    for j in range(-2,9):
        x=j*129
        y=721+54*sin(j*1.62)
        d.caixa(x,y,132,310,'#39516a')
        d.pol([(x,y),(x+63,y-77),(x+132,y)],'#34475f')
        for n in range(3):d.caixa(x+16+34*n,y+30,21,39,MEL,3)
    d.caixa(-180,947,1050,500,'#acccda')
    d.oval(362,1000,338,46,'#88b3c8')
    d.caixa(136,656,444,331,'#ae5847',3,TINTA,6)
    d.caixa(448,495,90,197,'#b95a43',2,TINTA)
    for j in range(5):d.linha([(452,520+24*j),(533,520+24*j)],'#733d37',4)
    d.caixa(435,481,116,35,'#e7f5f4',9,TINTA,5)
    d.pol([(78,710),(240,556),(476,556),(642,710)],'#476073',TINTA,7)
    d.linha([(78,702),(240,552),(476,552),(642,702)],'#d5eff4',18)
    d.caixa(80,695,560,29,'#733e39',6,TINTA)
    for j in range(17):
        d.oval(105+j*32,726,7,10,[OURO,'#ff6255',BRANCO][j%3],TINTA,2)
    for x in (167,441):
        d.caixa(x,765,111,137,'#713f38',7,TINTA)
        d.caixa(x+10,775,91,116,'#ffda8b',4)
        d.linha([(x+55,773),(x+55,894)],'#763f39',7)
        d.linha([(x+8,829),(x+104,829)],'#763f39',7)
    d.caixa(302,767,115,222,PINHO,14,TINTA,5)
    d.oval(396,894,8,8,OURO,TINTA,2)
    guirlanda(d,359,836,37)
    for j in range(74):
        d.oval((j*137+17*sin(.6*j+t))%820-50,343+(j*41+t*(37+j%16))%820,2+j%3,2+j%3,BRANCO)

def sala(d,t):
    d.caixa(-550,-300,1860,1800,'#618c89')
    for j in range(-8,22):
        d.caixa(j*56,108,5,734,'#709d95')
    d.caixa(-490,807,1700,123,'#985e46')
    d.caixa(-490,802,1700,19,'#ffc486',1,TINTA)
    d.caixa(-490,907,1700,530,'#d69a6b')
    for y in range(907,1381,78):d.linha([(-400,y),(1200,y)],'#aa6954',4)
    for j in range(-5,13):
        d.linha([(piso_x(j*145,y,0,horizonte=907),y) for y in (907,1360)],'#b87758',3)
    d.oval(361,1031,461,99,'#a43e45',TINTA,5)
    d.oval(361,1031,429,87,None,'#ed9766',6)
    for j in (-1,1):
        x=360+344*j
        d.caixa(x-74,464,148,274,CREME,14,TINTA,5)
        d.caixa(x-59,480,118,241,CEU,7)
        for h in range(6):brilho(d,x+38*sin(5*h),512+29*h,6+sin(t*2+h))
        d.caixa(x-63,592,126,9,CREME)
        d.caixa(x-4,478,8,246,CREME)
        d.caixa(x-87,729,174,21,'#bc764b',7,TINTA)
    d.caixa(117,240,486,686,'#7c413c',3,TINTA,6)
    for j in range(15):
        for k in range(5):
            x=121+k*120-(j%2)*60
            l=max(121,x)
            d.caixa(l,291+j*43,min(x+115,599)-l,38,('#c17156','#b15a47','#c56a50')[(j+k)%3],4)
    guirlanda(d,360,476,68)
    d.caixa(98,549,524,414,'#d9a279',18,TINTA,6)
    d.caixa(145,613,430,342,'#65413e',24,TINTA,6)
    d.caixa(167,635,386,316,'#24202e',13,TINTA,6)
    for j in (-1,1):
        for k in range(6):
            d.caixa(360+239*j-15,644+49*k,30,43,'#ffd39f',5,'#94503e',3)
    d.caixa(69,539,582,54,'#90482e',10,TINTA,6)
    d.caixa(74,540,571,15,'#f3ba75',5)
    d.arco(360,535,277,73,8,172,17,PINHO)
    for j in range(17):
        a=.2+.171*j
        d.oval(360+268*cos(a),541+72*sin(a),8,10,[MEL,VERMELHO,CREME][j%3],TINTA,2)
    for j in (-1,1):meia(d,360+215*j,581,j)
    d.caixa(69,925,582,49,'#914933',9,TINTA,6)
    d.caixa(72,929,575,13,'#eb9964',4)

def frente(d,x=360,y=925):
    with plano(d,x,y):
        d.caixa(-189,-278,378,281,'#383a49',16,TINTA,6)
        d.caixa(-170,-252,340,227,'#1f1c29',17,'#655e60',6)
        for j in range(-4,5):
            d.caixa(j*35-5,-244,10,217,'#545461',4)
        d.caixa(-180,-109,360,82,'#41424e',6,TINTA,6)
        d.caixa(-148,-84,296,35,'#292433',10,'#7c7474',3)
        d.caixa(-32,-79,64,24,'#c48a47',6,TINTA)
        d.caixa(-196,-32,392,33,'#565461',6,TINTA,6)
        for j in (-1,1):d.oval(176*j,-62,10,10,OURO,TINTA,3)

def som(d,x,y,t):
    for j in range(3):
        k=(t*1.23+j/3)%1
        r=25+k*55
        d.arco(x,y,r,r,132,225,.4+7*sin(pi*k),OURO)

def gato(d,g,m,x,y,k,t,dur,olhar=9,giro=0,pata=0,lado=1,cauda=.44,sombra=True,tempo=None,alvo=(57,-49)):
    q=pose(m.acao,m.emocao,t,t,dur)
    q=replace(q,inclinacao=giro+.52*q.inclinacao)
    extra=dict(olhar=olhar,cauda=cauda,abraco=0,alcance=pata,alvo=alvo)
    if sombra:d.oval(x,y,109*k,16*k,'#26172c48')
    with plano(d,x,y-q.altura*k,k):
        d.c.scale(lado,1)
        d.c.translate(-246,-532)
        g.desenhar(d.c,t if tempo is None else tempo,m,q,0,extra,t,dur)

class Resgate(Humano):
    def gesto(self,s,m,local,extra,q):
        if 'mao' in extra:
            a=extra['mao']
            return (18*a,76*a),(0,0)
        return super().gesto(s,m,local,extra,q)

def pessoa(d,h,m,x,y,k,t,dur,gesto=None,colo=None):
    q=pose(m.acao,m.emocao,t,t,dur)
    ext=dict(olhar=-12,alcance=0,abraco=0)
    if gesto is not None:ext['mao']=gesto
    if colo:ext['colo']=0
    d.oval(x,y,97*k,15*k,'#3e253945')
    with plano(d,x,y,k,230,400):
        h.desenhar(d.c,t,m,q,0,ext,t,dur)
        if isinstance(h,Resgate):
            d.caixa(176,315,108,13,'#b5dbd6',4)
            d.caixa(246,264,38,37,'#c5f0eb',10,TINTA,2)
            d.pata(265,287,.44,PINHO)
        if colo:
            gm,mm=colo
            gato(d,gm,mm,230,363,.307,t,dur,2,-3,0,1,.2,False)
            h.maos(d,t,m,t,ext,q)

def sofa(d):
    d.oval(360,1011,354,39,'#3c1c364c')
    for x in (63,604):d.caixa(x,933,55,83,'#86523b',12,TINTA)
    d.caixa(23,568,674,379,'#deb899',69,TINTA,6)
    for j in range(3):
        d.caixa(39+216*j,588,210,216,CREME,47,TINTA,4)
        d.oval(145+216*j,698,10,10,'#dfbca2')
    d.caixa(23,792,674,190,'#e5be99',45,TINTA,6)
    d.caixa(37,790,646,145,'#fff7df',56,TINTA,6)
    d.linha([(77,914),(639,914)],'#efc7a5',5)
    for x in (-39,653):
        d.caixa(x,736,105,230,'#efcda9',44,TINTA,5)
        d.oval(x+53,778,51,45,CREME,TINTA,5)

def carimbo(d,x,y,k,ang):
    with plano(d,x,y,k,giro=ang):
        d.oval(0,8,18,13,'#52444a')
        for i in range(4):
            d.oval(-18+i*12,-12+6*(i in (0,3)),5.4,7.5,'#52444a')
        d.oval(23,13,2,2,'#897374')
        d.oval(-16,18,2,2,'#9a8580')

def capa(d,g,m):
    sala(d,.4)
    with plano(d,360,820,1.78,360,706):
        sala(d,.3)
        gato(d,g,m,360,1017,.87,.27,2,-2,-8,0,1,0,False)
        d.caixa(163,865,395,243,'#484551',15,TINTA,6)
        d.caixa(154,865,413,43,'#786e6d',9,TINTA,5)
        for x in (297,423):
            d.oval(x,869,30,26,'#a9a0a0',TINTA,5)
            for dx in (-7,7):d.linha([(x+dx,882),(x+dx,889)],TINTA,3)

def cena(dr,d,c,t,dur,p,enc,relogio):
    id=c.id
    m=c.elenco[0]
    g=dr.atores['g']
    a=dr.atores['a']
    r=Resgate(dr.ep.personagens['r'],1)
    u=ease(p)
    if id=='noite':
        with plano(d,360,732,1+.14*u,360,732-32*u):
            rua(d,relogio)
        return
    if id in ('mia','lareira','olhar','som','aqui','quem','ajuda'):
        z={'mia':1.06+.09*u,'lareira':1,'olhar':1+.16*u,'som':1.16-.15*u,
           'aqui':1.01+.05*u,'quem':1.06+.25*u,'ajuda':1}[id]
        with plano(d,360,765,z,360-185*(z-1),765+271*(z-1)):
            sala(d,relogio)
            frente(d)
            if id=='aqui':
                pessoa(d,dr.atores['f'],m.model_copy(update={'acao':'parar','emocao':'preocupado'}),555,1038,1.16,t,dur)
            if id=='ajuda':
                pessoa(d,r,m,755-196*u,1042,1.26,t,dur)
            if id=='lareira':
                x=188+194*(1-cos(2*pi*p))/2
                gato(d,a,m,x,1041,.68,t,dur,11*cos(2*pi*p),0,0,1,.48)
            else:
                ma=m.model_copy(update={'acao':'parar','emocao':'curioso' if id!='som' else 'preocupado'})
                x=188+42*u if id=='olhar' else 230 if id in ('som','aqui','quem') else 188
                if id=='mia':x=208
                f=sin(pi*u)**2 if id=='olhar' else 0
                gato(d,a,ma,x,1040,.73 if id!='ajuda' else .58,t,dur,13,-4-8*u,f)
                if id in ('mia','som','quem') and (id=='mia' or p>.52):
                    som(d,451,766,relogio)
                    if id=='mia':d.texto(456,695,'MIAU?' if dr.idioma=='pt' else 'MEOW?',38,MEL,153,3)
        return
    if id=='abrir':
        # A mão acompanha a alça lateral até sair do enquadramento com a peça.
        f=ease((p-.28)/.65)
        z=1.04
        with plano(d,360,754,z,410,788):
            sala(d,relogio)
            pega=ease(p/.22)
            ang=(18,76)
            junta=r.juntas(-1,*ang)[2]
            x=360+409*f
            y=925+24*ease(f*5)
            k=1.08
            hx=x+176+(230-junta[0])*k
            hy=y-62+(400-junta[1])*k
            escondido=m.model_copy(update={'ator':'g','acao':'parar','emocao':'preocupado'})
            gato(d,g,escondido,360,923,.49+.043*f,t,dur,-7,-8,0,1,.04,False,tempo=t-dur)
            pessoa(d,r,m,hx,hy,k,t,dur,pega)
            frente(d,x,y)
            if pega>.7:
                mao=r.juntas(-1,18*pega,76*pega)[2]
                d.oval(hx+(mao[0]-230)*k,hy+(mao[1]-400)*k,18.5*k,17.5*k,r.a.cor,TINTA,4)
        return
    if id=='outro':
        with plano(d,360,763,1.17+.27*u,360,787):
            sala(d,relogio)
            d.c.save()
            d.c.clipRect(sk.Rect.MakeLTRB(169,636,551,924))
            gato(d,g,m,360,923,.533,t,dur,-7+14*u,-8+14*u,0,1,.04,False)
            d.c.restore()
        return
    if id=='sair':
        with plano(d,360,776,1.1-.1*u,368,786):
            sala(d,relogio)
            mr=m.model_copy(update={'acao':'parar','emocao':'feliz'})
            pessoa(d,r,mr,568,1014,1.16,t,dur,ease(p*3)*(1-.45*u))
            f=ease((p-.1)/.74)
            gato(d,g,m,360-87*f,924+121*f-41*sin(pi*f),.53+.17*f,t,dur,9,-3,0,1,.35*f)
        return
    if id=='colo':
        with plano(d,360,731,1+.08*u,360,731):
            sala(d,relogio)
            pessoa(d,r,m,322,1064,1.6,t,dur,colo=(g,m))
        return
    if id in ('presente','patas','marcas'):
        with plano(d,360,742-enc*85,1,360,742):
            sala(d,relogio)
            sofa(d)
            if id=='presente':
                gato(d,g,m,360,897,.88,t,dur,11*sin(t*4),8*sin(3*t),0,1,.7)
                d.texto(593,619,'?',100,OURO,89,4)
            if id=='patas':
                with plano(d,360,768,1.29+.115*u,360,711):
                    sofa(d)
                    ac=m.model_copy(update={'acao':'acenar'})
                    gato(d,g,ac,337,871,.78,t,dur,11,-7,0,1,.45)
            if id=='marcas':
                x=148+407*ease((p-.06)/.80)
                for j in range(5):
                    q=.19+.133*j
                    if p>q:
                        dx=148+407*ease((q-.06)/.80)-37
                        carimbo(d,dx,876+12*(-1)**j,.93*ease((p-q)/.042),56+24*(j%2))
                gato(d,g,m,x,867,.627,t,dur,11,-4,0,1,.54)
        return
