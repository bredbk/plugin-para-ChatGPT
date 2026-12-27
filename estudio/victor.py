"""Victor e as mexericas. Palco Scarlett vertical em coordenadas 720 × 1280."""
from math import pi, sin, cos
from dataclasses import replace
from .scarlett import Pincel, Humano, TINTA, PAPEL, BRANCO, OURO, VERMELHO, sk, tinta, pose, ease
from .presepio import plano, estrela
from .geometria import piso_x

VERDE='#195448'
MARFIM='#fff5d6'
VINHO='#a13947'
OURO_CLARO='#ffdc83'

def mascara(d,x):
    # V branco entre as manchas tigradas. O focinho acompanha o eixo dos olhos.
    d.oval(246,228,188,148,BRANCO)
    for lado in (-1,1):
        d.oval(x+lado*123,138,111,138,'#b9a59c')
        d.oval(x+lado*144,123,94,119,'#94817a')
        for j in (0,1):
            a=x+lado*(36+34*j)
            d.pol([(a-lado*22,79),(a+lado*13,77),(a+lado*7,146+11*j)],'#69585a')
            y=182+28*j
            d.pol([(x+lado*195,y-14),(x+lado*105,y+11),(x+lado*198,y+6)],'#69585a')
    d.pol([(x,130),(x-54,282),(x+54,282)],BRANCO)

def brilho(d,x,y,r):
    d.pol([(x+cos(j*pi/4)*(r if j%2==0 else .34*r),y+sin(j*pi/4)*(r if j%2==0 else .34*r)) for j in range(8)],'#ffedaf')

def sala(d,t,memoria=False):
    d.caixa(-700,-250,2150,1700,'#e6b983' if memoria else '#76aaa1')
    for j in range(-10,22):
        x=j*64
        d.linha([(x,165),(x,880)],'#f2cc98' if memoria else '#84b6aa',4)
    # A janela, os enfeites e as tábuas compartilham a transformação da sala.
    d.caixa(350,434,299,358,'#804938',28,TINTA,6)
    d.caixa(366,451,267,319,'#629fbc' if memoria else '#223554',15)
    if memoria:
        d.oval(568,515,38,38,'#ffe095')
    for j in range(14):
        x=391+(j*97)%216
        y=478+(43*j)%109
        brilho(d,x,y,4+2*sin(2*t+j))
    for j in range(6):
        x=368+44*j
        y=628+37*sin(j*7.1)
        d.caixa(x,y,45,769-y,'#3b566d')
        d.pol([(x,y),(x+22,y-24),(x+45,y)],'#263e58')
        for h in (12,28):
            for l in range(2):d.caixa(x+h,y+12+27*l,8,13,OURO_CLARO,2)
    d.caixa(492,445,14,329,'#c78356')
    d.caixa(363,594,275,13,'#c78356')
    d.caixa(329,766,340,26,'#ffdcaa',9,TINTA)
    d.caixa(297,395,404,27,OURO_CLARO,11,TINTA)
    for lado in (-1,1):
        x=499+lado*141
        d.pol([(x-48,417),(x+48,417),(x+lado*13+16,590),(x+37,752),(x-37,752),(x+lado*13-16,590)],VINHO,TINTA,4)
        d.caixa(x+lado*13-24,578,48,18,OURO,6,TINTA,3)
    d.caixa(-500,814,1750,70,'#955949')
    d.caixa(-500,811,1750,18,'#f8d399',1,TINTA)
    d.caixa(-500,864,1750,650,'#d69870')
    for y in range(864,1320,72):
        d.linha([(-430,y),(1200,y)],'#ac6e59',4)
    for j in range(-4,10):
        d.linha([(piso_x(j*144,y,0,horizonte=864,abertura=.65),y) for y in (864,1390)],'#b97c5c',3)
    d.oval(319,1005,437,109,'#963b40',TINTA,5)
    d.oval(319,1005,407,93,None,'#ffbd82',6)
    d.oval(319,1005,383,80,None,'#c96153',3)
    for j in range(-1,4):
        x=260*j
        d.arco(x+130,396,132,77,0,180,17,VERDE)
        for i in range(6):
            a=.24+i*.532
            d.oval(x+130+126*cos(a),399+75*sin(a),8,11,[OURO_CLARO,'#e8534d',PAPEL][i%3],TINTA,2)
    if memoria:
        d.caixa(37,537,144,169,'#965442',10,TINTA)
        d.caixa(51,552,116,138,MARFIM,4)
        d.pata(109,621,.86,VINHO)

def mexerica(d,x,y,r=26,casca=0,angulo=0):
    with plano(d,x,y,r/36,giro=angulo):
        d.oval(0,0,38,34,'#f58722',TINTA,4)
        d.oval(-3,-4,30,24,'#ffa334')
        d.arco(-4,-2,24,21,202,255,5,'#ffdb78')
        for dx,dy in [(10,17),(21,12),(17,21),(-15,16)]:d.oval(dx,dy,2,2,'#ca5e27')
        if casca:
            d.oval(0,-20,27*casca,13*casca,MARFIM)
            for j in (-1,0,1):d.oval(j*14*casca,-20,6*casca,9*casca,'#ffb442')
            d.linha([(17,-21),(36,-15+21*casca),(37,42*casca),(52,48*casca)],TINTA,12*casca)
            d.linha([(17,-21),(36,-15+21*casca),(37,42*casca),(52,48*casca)],'#ffa334',7*casca)
        else:
            d.linha([(0,-25),(4,-38)],'#6b4b34',6)
            with plano(d,13,-33,giro=-25):
                d.oval(6,0,18,8,'#4f9258',TINTA,3)

def bola(d,x,y,r,cor=VERMELHO,angulo=0):
    with plano(d,x,y,r/33,giro=angulo):
        d.caixa(-10,-42,20,17,OURO,4,TINTA,3)
        d.oval(0,0,34,34,cor,TINTA,4)
        d.arco(0,-10,30,17,14,166,4,OURO_CLARO if cor==VERMELHO else '#d7a056')
        d.oval(-12,-13,7,6,BRANCO)
        brilho(d,7,13,7)

def pinheiro(d,t):
    d.oval(174,975,185,34,'#492a373e')
    d.caixa(149,786,52,186,'#724433',8,TINTA)
    d.pol([(99,891),(253,891),(235,978),(118,978)],'#bd754c',TINTA,5)
    d.caixa(89,887,175,24,'#d18e58',7,TINTA)
    for j in range(3):
        x,y,w=175,838-114*j,223-j*54
        path=sk.Path().moveTo(x-w,y).quadTo(x-w*.34,y-155,x,y-185)
        path.quadTo(x+w*.32,y-162,x+w,y)
        for k in range(5):
            a=x+w-.4*w*k
            path.quadTo(a-.2*w,y+49,a-.4*w,y)
        path.close()
        d.c.drawPath(path,tinta([VERDE,'#21715e','#348468'][j]))
        d.tracado(path,TINTA,5)
        d.arco(x,y-106,w*.80,83,18,162,6,'#edbd60')
        for h in range(9):
            a=.39+.294*h
            d.oval(x+w*.80*cos(a),y-101+81*sin(a),5,7,OURO_CLARO if sin(h*5+2*t+j)>.25 else '#edd7ba')
        for h in (-1,0,1):
            cx=x+w*h*.6
            cy=y-45+14*(h==0)
            d.linha([(cx,cy),(cx,cy+30)],'#dfbf84',3)
            bola(d,cx,cy+46,23-2*j,[PAPEL,'#82cbdf',OURO_CLARO,VERMELHO][(j+h+1)%4])
    estrela(d,175,459,44)
    brilho(d,165,448,12)

def sofa(d):
    d.oval(360,1008,335,39,'#45233947')
    for x in (88,587):d.caixa(x,955,46,58,'#76453b',7,TINTA)
    d.caixa(45,648,628,295,'#397073',64,TINTA,6)
    for j in range(3):
        d.caixa(64+j*197,669,196,186,'#579293',40,TINTA)
        d.oval(162+197*j,747,9,9,'#265361')
    d.caixa(44,863,637,116,'#37666b',30,TINTA,6)
    d.caixa(56,823,618,99,'#76b1ac',30,TINTA,6)
    for x in (10,623):
        d.caixa(x,768,85,201,'#478189',34,TINTA,6)
        d.oval(x+42,806,42,39,'#79b0a9',TINTA,5)

def felino(d,g,m,x,y,k,t,dur,olhar=10,giro=0,pata=0,cauda=.65,lado=-1,salto=0):
    q=pose(m.acao,m.emocao,t,t,dur)
    q=replace(q,inclinacao=.48*q.inclinacao+giro)
    extra=dict(olhar=olhar,cauda=cauda,abraco=0,alcance=pata,alvo=(67,-42))
    if salto<12:d.oval(x,y,114*k,19*k,'#30193946')
    with plano(d,x,y-salto-q.altura*k,k):
        d.c.scale(lado,1)
        d.c.translate(-246,-532)
        g.desenhar(d.c,t,m,q,0,extra,t,dur)

class Irene(Humano):
    def gesto(self,s,m,local,extra,q):
        if 'fruta' not in extra:return super().gesto(s,m,local,extra,q)
        a=extra['fruta']
        return (7,-83),(10+13*a,-86-29*a)

def tutora(d,h,m,x,y,k,t,dur,fruta=None,sentada=False):
    q=pose('parar',m.emocao,t,t,dur)
    extra=dict(olhar=10 if sentada else -10,alcance=0,abraco=0)
    if fruta is not None:extra['fruta']=fruta
    if not sentada:d.oval(x,y,87*k,13*k,'#43203845')
    with plano(d,x,y,k,230,400):
        h.desenhar(d.c,t,m,q,0,extra,t,dur)
        if sentada:
            for j in (-1,1):d.oval(230+j*33,378,26,19,'#4b3843',TINTA,3)
        if fruta is not None:
            mexerica(d,230,287,28,fruta)
            h.maos(d,t,m,t,extra,q)

def vitrine(d,g,m,t,dur,p,capa=False):
    # As duas opções são grandes e simétricas na capa e na pergunta.
    sala(d,t)
    pinheiro(d,t)
    a=ease((p-.1)/.22)
    b=ease((p-.43)/.25)
    k=1.25 if capa else 1.09
    felino(d,g,m,360,1060 if capa else 1012,k,t,dur,13-27*b,-5+11*b,0,0,1)
    for j,u in ((-1,a),(1,b)):
        r=(104 if capa else 84)*(1 if capa else .87+.13*u+.07*sin(u*pi))
        x=360+j*(185 if capa else 191)
        y=(1021 if capa else 960)-16*sin(pi*u)
        d.oval(x,y+18,r+20,r+12,'#33243835')
        d.oval(x,y,r+18,r+18,MARFIM,TINTA,5)
        if j<0:bola(d,x,y+4,r*.93,VERMELHO,-15+7*sin(4*t))
        else:mexerica(d,x,y+2,r*.94,0,6*sin(4*t))
    if capa:
        for j in (-1,1):
            d.oval(360+j*77,1019,39,33,BRANCO,TINTA,6)
            for h in (-1,1):d.arco(360+j*77+10*h,1046,7,11,191,343,3)

def queda(p):
    if p<=.36:return 369,888,0
    f=min(1,(p-.36)/.64)
    x=369-171*(1-(1-f)**1.55)
    if p<.57:y=888+100*((p-.36)/.21)**2
    elif p<.73:y=988-31*sin(pi*(p-.57)/.16)
    elif p<.84:y=988-11*sin(pi*(p-.73)/.11)
    else:y=988
    return x,y,(x-369)*1.85

def anel(d,p=1,fundo=False):
    for j in range(14):
        a=-1.27+j*2*pi/14
        if (sin(a)<0)!=fundo:continue
        x=175+246*cos(a)
        y=977+80*sin(a)
        f=ease((p-.04-.054*j)/.127)
        if f>.001:
            r=24*(.93+.14*sin(a))
            d.oval(x,y,r*f,7*f,'#43253355')
            mexerica(d,x,y-.84*r-36*(1-f),r*f,0,j*29%42-20)

def cena(dr,d,c,t,dur,p,enc,relogio):
    id=c.id
    g=dr.atores['g']
    h=Irene(dr.ep.personagens['i'],2)
    m=c.elenco[0]
    u=ease(p)
    if id=='duas':
        vitrine(d,g,m,t,dur,p)
        return
    if id in ('sofa','fruta','susto','fuga'):
        # A lembrança aproxima a câmera do filhote, sem deslocar os móveis.
        z={'sofa':1+.07*u,'fruta':1.07+.26*u,'susto':1.33+.22*u,'fuga':1.55-.55*ease(p*2)}[id]
        with plano(d,360,756,z,360+(z-1)*152,756):
            sala(d,relogio,True)
            sofa(d)
            peel=0 if id=='sofa' else (ease((p-.2)/.58) if id=='fruta' else 1)
            mulher=m.model_copy(update={'ator':'i','acao':'parar','emocao':'curioso' if id=='fuga' else 'feliz'})
            tutora(d,h,mulher,232,938,1.14,t,dur,peel,True)
            f=ease((p-.1)/.81) if id=='fuga' else 0
            w=ease(p*2.2) if id=='susto' else float(id=='fuga')
            x=475+40*w+375*f
            y=884+116*ease((f-.34)*3.3)
            felino(d,g,m,x,y,.515,t,dur,13,8*w,0,.38,1 if id=='fuga' else -1,149*sin(pi*min(1,f*1.5)))
            if id=='susto':
                for j in range(3):
                    a=-.55+.47*j
                    v=sin(pi*u)
                    d.linha([(x-40+70*j,615),(x-40+70*j+34*sin(a)*v,615-47*cos(a)*v)],OURO,10)
        return
    if id in ('lembranca','ideia'):
        with plano(d,360,750,1+.05*u,360,750):
            sala(d,relogio)
            pinheiro(d,relogio)
            tutora(d,h,m,396 if id=='ideia' else 475,1022,1.39,t,dur,0 if id=='ideia' else None)
            if id=='lembranca':bola(d,198,988,31,VERMELHO,-300)
            a=ease((p-.36)/.22)
            if a>.01:
                with plano(d,130 if id=='ideia' else 194,595,a):
                    for j in range(2):
                        d.oval(99-30*j,75-18*j,10+4*j,10+4*j,BRANCO,TINTA,3)
                    d.oval(0,0,92,86,BRANCO,TINTA,5)
                    if id=='lembranca':mexerica(d,0,3,53,0,-8)
                    else:
                        d.oval(0,-11,40,40,OURO,TINTA,5)
                        d.caixa(-19,17,38,29,'#85aabc',8,TINTA)
                        for j in range(5):
                            r=pi+j*pi/4
                            d.linha([(52*cos(r),-9+52*sin(r)),(65*cos(r),-9+65*sin(r))],VERMELHO,7)
        return
    if id=='roda':
        # Vista aberta. Os frutos surgem em sequência sobre o mesmo piso.
        with plano(d,360,748,.95+.04*u,175,748+22*u):
            sala(d,relogio)
            anel(d,p,True)
            pinheiro(d,relogio)
            anel(d,p)
        return
    antes=id in ('natal','enfeite','toque')
    z={'natal':1,'enfeite':1+.21*u,'toque':1.21-.21*ease((p-.38)/.52),
       'passou':1,'longe':1+.065*u,'cima':1.065+.06*u,'baixo':1.125-.125*ease(p*2)}[id]
    with plano(d,360,751-enc*118,z,360+(58 if antes else 171)*(z-1),751+144*(z-1)):
        sala(d,relogio)
        if not antes:anel(d,1,True)
        pinheiro(d,relogio)
        if antes:
            x=690-158*ease(p*1.18) if id=='natal' else 532
            if id=='enfeite':x-=19*u
            if id=='toque':x=513+26*ease((p-.43)*3)
            f={'natal':0,'enfeite':.29*ease((p-.41)/.58),'toque':(.29+.71*ease((p-.10)/.26))*(1-ease((p-.39)/.31))}[id]
            bx,by,ang=queda(p if id=='toque' else 0)
            if id!='toque' or p<.36:d.linha([(369,841),(369,864)],'#713b31',4)
            else:d.oval(bx,1017,29,7,'#3a183e49')
            bola(d,bx,by,31,VERMELHO,ang)
            felino(d,g,m,x,1005,.78,t,dur,12,-5+9*f,f,.53)
        else:
            anel(d)
            x=674-118*ease(p*1.25) if id=='passou' else 556
            susto=ease((p-.42)/.26) if id=='baixo' else 0
            if id=='cima':
                for j in range(2):brilho(d,252+j*74,656-77*j,10+8*sin(6*t+j))
            if id=='baixo':
                for j in range(2):brilho(d,403-j*27,903+j*101,5+7*abs(sin(4*t+j)))
            felino(d,g,m,x+16*susto,991,.61,t,dur,11,(-8 if id=='cima' else 3)+7*susto,0,.35,-1,19*sin(pi*susto))
