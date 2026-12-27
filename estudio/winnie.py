"""Winnie • A última adoção do ano. Palco Scarlett, 720 x 1280."""
from math import sin, cos, pi
from dataclasses import replace
from .scarlett import Pincel, Gato, Humano, OURO, PAPEL, BRANCO, TINTA, VERMELHO, sk, tinta, pose, ease, adesivo
from .presepio import plano, estrela
from .victor import brilho
from .chamine import gato
from .geometria import piso_x

AZUL='#253859'
PINHO='#216355'
MEL='#ffda80'
CORAL='#d15356'
CREME='#fff1d1'

def familia(ator):
    paletas=[('#dd8449','#a04231','rajado'),('#464150','#66525c','bicolor'),
             ('#b8997a','#614642','rajado'),('#fff6e3','#cab18c','liso'),('#888596','#43404f','rajado')]
    return [Gato(ator.model_copy(update=dict(cor=a,cor2=b,pelagem=p))) for a,b,p in paletas]

def pelagem(d,x):
    # Mandíbula clara, V assimétrico e uma pequena marca castanha junto ao nariz.
    d.oval(246,380,211,113,BRANCO)
    d.pol([(x-67,311),(x+2,159),(x+56,303)],BRANCO)
    d.oval(x-22,258,18,21,'#ba8c64')
    for j in (-1,1):
        d.pol([(x+39*j,180),(x+56*j,122),(x+70*j,118)],'#59403a')

def fogos(d,x,y,r,t,cor):
    u=t%1
    for j in range(14):
        a=j*pi/7
        def ponto(f):
            b=r*(1-(1-f)**2)
            return x+cos(a)*b,y+sin(a)*b+f*f*r*.26
        d.linha([ponto(max(0,u-.18)),ponto(u)],cor,4*(1-u)+.1)
        if .18<u<.85:brilho(d,*ponto(u),6*sin(pi*u))

def fundo(d,t,noite=False,clinica=False):
    d.caixa(-400,0,1600,1460,'#9bcfc4' if clinica else '#f5c189' if not noite else '#596991')
    for j in range(-4,15):
        x=j*74
        d.caixa(x,200,6,645,'#ffffff21')
    d.caixa(51,362,618,407,'#784f4c',33,TINTA,6)
    d.caixa(63,367,594,391,CREME,27)
    d.caixa(81,378,558,354,AZUL if noite else '#90d4e2',15)
    if noite:
        for j in range(19):brilho(d,102+(j*171)%526,427+(j*79)%218,3+1.5*sin(t*2+j))
        d.oval(512,516,47,47,'#ffe6b6')
        d.oval(527,501,42,42,AZUL)
        fogos(d,193,532,87,t*.55,MEL)
        fogos(d,553,588,62,t*.61+.45,'#ffb3ad')
    else:
        d.oval(523,515,49,49,'#ffe294')
        for x,y in ((191,523),(430,560)):
            a=x+21*sin(.36*t)
            for j in (-1,0,1):d.oval(a+j*38,y+14*abs(j),39,33-12*abs(j),PAPEL)
    for j in range(8):
        x=81+70*j
        y=649+25*cos(j*1.7)
        d.caixa(x,y,70,733-y,'#364f6d' if noite else ['#cc7968','#f8bf77','#7cb4a6'][j%3])
        d.pol([(x,y),(x+34,y-31),(x+70,y)],'#3c4865')
        for k in (13,41):
            for f in (12,42):d.caixa(x+k,y+f,15,21,MEL if noite else '#ffefc6',2)
    for x in (269,437):d.caixa(x,370,14,371,CREME)
    d.caixa(80,575,562,13,CREME)
    d.caixa(32,736,656,30,'#ac6245',8,TINTA)
    d.caixa(-400,803,1580,83,'#a45d46')
    d.caixa(-400,796,1580,19,CREME,2,TINTA)
    d.caixa(-400,875,1580,500,'#ce8960')
    for y in range(875,1380,75):d.linha([(-400,y),(1150,y)],'#ab6045',4)
    for j in range(-5,13):
        d.linha([(piso_x(j*140,y,0,horizonte=875),y) for y in (875,1350)],'#b97052',3)
    d.oval(360,1000,440,108,'#457d79' if not noite else '#b24454',TINTA,4)
    d.oval(360,1000,413,94,None,'#fce1a4',5)
    d.oval(360,1000,392,84,None,'#ffdc9355',4)
    if not clinica:
        for s in (-1,1):
            x=360+s*323
            d.pol([(x-77,374),(x+77,374),(x+s*15+24,632),(x+57,789),(x-57,789),(x+s*15-24,632)],'#a44152' if noite else '#378476',TINTA,5)
            d.caixa(x+s*15-34,623,68,16,OURO,5,TINTA)
        d.arco(360,371,360,102,5,175,8,TINTA)
        for j in range(19):
            a=.17+.156*j
            x,y=360+353*cos(a),380+100*sin(a)
            d.oval(x,y,10,13,[MEL,'#ff9181',CREME][j%3],TINTA,2)
            if sin(t*3+j*2)>.55:brilho(d,x,y,9)

def almofada(d):
    d.oval(360,1003,333,52,'#381f363d')
    d.caixa(42,780,636,240,'#8b3445',94,TINTA,7)
    d.oval(360,895,302,99,'#fa9476',TINTA,5)
    d.oval(360,915,272,70,'#fbd7a4')

def borda(d):
    d.caixa(41,935,638,90,CORAL,39,TINTA,6)
    for j in range(8):d.pata(105+j*73,986,.62,'#ffd3ae')

def filhotes(d,dr,m,t,dur,capa=False,bebes=False):
    for j,filho in enumerate(dr.filhotes):
        x=360+(j-2)*(131 if capa else 119)
        y=(1065 if capa else 954)-6*(j-2)**2
        k=.304 if capa else .268
        a='dormir' if bebes else 'parar'
        mm=m.model_copy(update={'emocao':'curioso' if j%2==0 else 'feliz','acao':a})
        gato(d,filho,mm,x,y,k,t+j*.53,dur,(2-j)*6,(j-2)*4+sin(t*3+j)*3,0,1,0,False)

def capa(d,dr,m):
    fundo(d,.6,True)
    with plano(d,360,885,1.09,360,837):
        almofada(d)
    gato(d,dr.atores['g'],m,360,1015,1.31,.23,3,2,-5,0,1,0,False)
    filhotes(d,dr,m,.26,3,True)
    with plano(d,360,1045,1.12,360,935):borda(d)

def retratos(d,dr,m,t,dur,p):
    fundo(d,t)
    for j,filho in enumerate(dr.filhotes):
        x,y=[(143,598),(360,598),(577,598),(245,907),(475,907)][j]
        u=ease((p-.015-.155*j)/.16)
        with plano(d,x,y-10*sin(pi*u),.93,giro=(-1)**j*4):
            d.caixa(-104,-114,208,244,CREME,13,TINTA,5)
            d.caixa(-90,-100,180,179,['#e9a368','#9fc6c1','#eaa09d'][j%3],6)
            gato(d,filho,m,0,72,.343,t+j*.51,dur,3*sin(j+3*t),0,0,1,0,False)
            d.caixa(-43,-126,86,22,'#ffdc88',3)
            if u>.01:d.coracao(0,102,27*u,'#d84052')
            else:d.pata(0,107,.61,'#ad8a7b')

def cama(d,t):
    d.caixa(34,795,652,195,'#579f91',37,TINTA,6)
    d.caixa(15,767,690,68,'#d0eee5',26,TINTA,6)
    d.caixa(63,855,593,103,'#89beae',17,TINTA,4)
    for j in range(3):d.caixa(119+194*j,882,83,15,CREME,6,TINTA,3)

class Veterinaria(Humano):
    def gesto(self,s,m,local,extra,q):
        return (58,104),(0,0)

def consulta(d,dr,m,t,dur,p):
    fundo(d,t,clinica=True)
    # O visor fica livre acima da gata.
    with plano(d,197,456,.505,350,542):
        d.caixa(114,474,472,136,CREME,20,TINTA,5)
        d.caixa(143,493,100,100,'#d95b50',50)
        d.caixa(181,507,24,72,BRANCO,4)
        d.caixa(157,531,72,24,BRANCO,4)
        pontos=[(263,550),(310,550),(326,528),(343,568),(372,490),(391,582),(413,538),(436,550),(562,550)]
        d.linha(pontos,'#258879',7)
        x=263+299*((2*p)%1)
        for (x0,y0),(x1,y1) in zip(pontos,pontos[1:]):
            if x0<=x<x1:d.oval(x,y0+(x-x0)*(y1-y0)/(x1-x0),10,10,CORAL)
    h=Veterinaria(dr.atores['v'].a)
    hm=m.model_copy(update={'emocao':'feliz'})
    q=pose('parar','feliz',t,t,dur)
    e=dict(olhar=-12,alcance=0,abraco=0)
    with plano(d,450,857,1.08,230,400):
        h.desenhar(d.c,t,hm,q,0,e,t,dur)
    # Olivas junto às orelhas, haste em Y e tubo que passa pela mão.
    for lado in (-1,1):
        x=450+lado*108
        d.tracado(sk.Path().moveTo(x,600).cubicTo(x+lado*12,695,477+lado*43,726,477,732),AZUL,7)
        d.oval(x,600,8,9,MEL,TINTA,3)
    d.tracado(sk.Path().moveTo(477,732).cubicTo(473,773,356,755,303,702),AZUL,9)
    cama(d,t)
    gato(d,dr.atores['g'],m,227,794,.621,t,dur,10,-5,0,1,.46)
    x,y=h.juntas(-1,58,104)[2]
    x,y=450+1.08*(x-230),857+1.08*(y-400)
    d.linha([(267,721),(x,y)],AZUL,12)
    d.oval(267,721,21,21,'#87bed0',TINTA,4)
    d.oval(267,721,12,12,'#f5f4dd')
    d.oval(x,y,20,19,h.a.cor,TINTA,3)



def abrigo(d,t):
    d.caixa(-490,70,1700,1370,'#a7ddec')
    d.oval(165,505,62,62,'#ffe998')
    for j in range(4):
        x=190*j+25*cos(.62*t+j)
        for i in range(3):d.oval(x+43*i,540-21*(i%2)+33*cos(j*4),42,29,PAPEL)
    d.caixa(-330,851,1470,460,'#84af7e')
    d.pol([(227,945),(492,945),(890,1310),(-172,1310)],'#edc597')
    for x in (32,684):
        d.caixa(x-20,672,43,284,'#955746',6,TINTA)
        for i in range(3):d.oval(x+58*(i-1),698-96*(i%2),87,117,'#397653' if i%2 else '#559966',TINTA,5)
    d.caixa(84,678,552,284,'#f6c68c',7,TINTA,6)
    d.pol([(41,707),(132,579),(589,579),(680,707)],'#bd5850',TINTA,6)
    d.caixa(43,692,634,28,'#93433c',6,TINTA)
    for x in (121,486):
        d.caixa(x,749,110,142,'#62a8bb',7,TINTA,5)
        d.linha([(x+55,754),(x+55,886)],PAPEL,8)
        d.linha([(x+7,816),(x+102,816)],PAPEL,8)
    d.caixa(274,734,172,228,PINHO,12,TINTA,6)
    d.caixa(287,752,146,118,'#72b4c5',4,TINTA)
    d.oval(421,902,10,10,MEL,TINTA)
    d.caixa(168,599,384,89,CREME,19,TINTA,6)
    d.pata(222,654,1.3,CORAL)
    d.texto(397,645,'BATTERSEA',38,PINHO,253)
    for j in range(4):
        x=117+66*j if j<2 else 395+66*j
        d.oval(x,951,58,38,'#4f9163',TINTA,4)
        for n in (-1,0,1):d.oval(x+25*n,937+12*(n==1),8,9,MEL)

def calendario(d,t,p):
    # Folhas caem antes do total. Não confundir a duração com um dia do mês.
    d.caixa(265,534,389,367,'#623c41',23,TINTA,7)
    d.caixa(278,535,363,347,PAPEL,15,TINTA,4)
    d.caixa(278,535,363,82,CORAL,13,TINTA)
    for j in range(5):d.caixa(299+73*j,507,27,56,OURO,11,TINTA)
    d.texto(460,727,'195',145,AZUL,290)
    d.texto(462,827,'DIAS',43,CORAL,200)
    for j in range(3):
        u=ease((p-.08*(2-j))/.39)
        if u>.999:continue
        with plano(d,460,616,1,0,0,6*u):
            d.c.scale(1,1-u)
            d.caixa(-174,0,348,254,CREME,9,TINTA)
            for i in range(4):
                for h in range(6):
                    d.caixa(-149+h*52,29+i*51,39,39,CORAL if h==5 else '#8fb4b6',6)

def humano(d,h,m,x,y,k,t,dur,colo=None,abrir=0):
    q=pose(m.acao,m.emocao,t,t,dur)
    e=dict(olhar=-8 if x>360 else 8,abraco=0,alcance=0)
    if colo:e['colo']=abrir
    d.oval(x,y,93*k,14*k,'#36263848')
    with plano(d,x,y-q.altura*k,k,230,400):
        h.desenhar(d.c,t,m,q,0,e,t,dur)
        if colo:
            g,gm=colo
            gato(d,g,gm,230,374,.314,t,dur,-6,4,0,1,.21,False)
            h.maos(d,t,m,t,e,q)

def banco(d):
    d.oval(360,1027,356,56,'#3925354d')
    for x in (57,606):d.caixa(x,973,57,60,'#874e3b',9,TINTA)
    d.caixa(21,673,678,332,PINHO,62,TINTA,6)
    for j in range(2):d.caixa(30+332*j,687,327,214,'#499688',45,TINTA,5)
    d.caixa(41,864,638,95,'#72b4a0',34,TINTA,6)
    for x in (-9,631):
        d.caixa(x,823,98,176,'#378173',32,TINTA,6)
        d.oval(x+49,836,49,46,'#72b4a0',TINTA,6)

def brinquedos(d,t,p):
    # Centro da bola no contato, junto à pata. Rebotes e rolagem depois do toque.
    f=ease((p-.35)/.60)
    x=407+177*f
    if p<=.35:y=977
    elif p<.64:y=977-46*sin(pi*(p-.35)/.29)
    elif p<.82:y=977-30*sin(pi*(p-.64)/.18)
    else:y=977-8*sin(pi*(p-.82)/.18)
    d.oval(x,1010,44,8,'#321d3649')
    with plano(d,x,y,1,giro=310*f):
        d.oval(0,0,36,36,MEL,TINTA,5)
        d.arco(-24,0,34,34,296,64,9,CORAL)
        d.arco(24,0,34,34,116,244,9,CORAL)
        d.oval(-11,-16,7,5,BRANCO)

def caixa(d):
    d.caixa(432,771,243,107,'#dc7762',25,TINTA,6)
    for i in range(4):
        x=472+i*53
        d.oval(x,799-29*(i%2),36,34,[MEL,'#ccb6df','#5bc1a7','#ffa640'][i],TINTA,5)
        d.arco(x,780-29*(i%2),25,27,20,160,4,PAPEL)
    d.caixa(427,813,253,108,'#ca6352',13,TINTA,6)
    d.caixa(419,801,269,36,'#f89472',11,TINTA,5)
    d.pata(552,884,1.29,CREME)

def cena(dr,d,c,t,dur,p,enc,relogio):
    id=c.id
    a=dr.atores
    g=a['g']
    m=c.elenco[0]
    u=ease(p)
    alegre=m.model_copy(update=dict(acao='parar',emocao='feliz'))
    if id in ('cinco','mamae','nome','ninho'):
        z={'cinco':1+.033*u,'mamae':1.04+.145*u,'nome':1.185-.135*u,'ninho':1.06+.052*u}[id]
        with plano(d,360,748,z,360,749+(1 if id=='ninho' else 0)):
            fundo(d,relogio)
            almofada(d)
            gato(d,g,m,360,932,.997,t,dur,8*cos(t*2),(-6 if id=='mamae' else 4)*u,0,1,.55)
            if id in ('cinco','ninho'):filhotes(d,dr,m,t,dur,bebes=id=='ninho')
            if id=='nome':
                v=ease(t/.4)
                d.coracao(580,610-55*u,34*v,CORAL)
                d.coracao(153,670-80*u,23*v,CORAL)
            borda(d)
        return
    if id=='chegada':
        with plano(d,360,743,1+.13*u,360,733+38*u):abrigo(d,t)
        return
    if id=='lares':
        retratos(d,dr,m,t,dur,p)
        return
    if id=='saude':
        with plano(d,360,750,1+.06*u,360,735):consulta(d,dr,m,t,dur,p)
        return
    if id=='melhor':
        fundo(d,t)
        # A borboleta chega ao alcance da gata, que faz um gesto curto.
        x=240+61*ease(p*1.8)
        f=sin(pi*ease((p-.16)/.77))**2
        gato(d,g,m,x,1010,1.02,t,dur,13,-6*f,f,1,.72)
        bt=ease(p/.55)
        bx=613-137*bt+137*ease((p-.61)/.35)
        by=641+182*bt-227*ease((p-.61)/.35)
        for j in (-1,1):
            with plano(d,bx,by,1,giro=j*(25+12*sin(t*22))):
                d.oval(j*19,-8,16+4*sin(23*t),28,OURO,TINTA,4)
                d.oval(j*16,15,12,14,CORAL,TINTA,3)
        d.oval(bx,by+4,6,18,TINTA)
        return
    if id in ('dias','calendario'):
        fundo(d,relogio)
        if id=='dias':
            d.oval(474,695,183,183,'#af5144',TINTA,6)
            d.oval(474,695,166,166,CREME,TINTA,5)
            for j in range(12):
                r=j*pi/6
                d.oval(474+139*sin(r),695-139*cos(r),6,6,AZUL)
            for v,l,w in ((p*2*pi,106,10),(1+p*pi/6,72,12)):
                d.linha([(474,695),(474+l*sin(v),695-l*cos(v))],AZUL,w)
            d.oval(474,695,14,14,CORAL)
        else:calendario(d,t,p)
        gato(d,g,m,166,1023,.71,t,dur,13,-6+8*u,0,1,.3)
        return
    if id=='casal':
        fundo(d,relogio)
        for j,h in enumerate(('m','p')):humano(d,a[h],alegre,144+432*j,981,1.146,t+.22*j,dur)
        gato(d,g,m,292+73*ease(p*1.35),1073,.578,t,dur,14*sin(4*t),4*sin(t*3),0,1,.22)
        for i in range(3):
            f=ease((p-.33-.15*i)/.18)
            if f>.01:d.coracao(330+i*46,718-60*f-38*(i%2),21*f,CORAL)
        return
    if id in ('virada','ultima'):
        fundo(d,relogio,True)
        if id=='virada':
            d.caixa(40,559,265,276,CREME,20,TINTA,6)
            d.caixa(40,559,265,76,CORAL,14,TINTA,6)
            for x in (82,221):d.caixa(x,538,37,51,MEL,13,TINTA)
            d.texto(171,712,'31',118,AZUL,211)
            d.texto(171,795,'DEZ • 2023',32,AZUL,221)
            humano(d,a['m'],alegre,505-24*u,1049,1.405,t,dur,(g,m))
        else:
            humano(d,a['m'],alegre,270,1053,1.55,t,dur,(g,m))
            for j in range(3):
                f=ease((p-.1*j)/.54)
                d.coracao(486+54*j,641-132*f+j*65,27+7*sin(t*3+j),[CORAL,MEL,CORAL][j])
        return
    if id in ('bola','lugar'):
        fundo(d,relogio,True)
        caixa(d)
        f=sin(pi*ease((p-.08)/.54))**2 if id=='bola' else 0
        gato(d,g,m,224+30*(ease(p/.3) if id=='bola' else 1),1020,.849,t,dur,14,7*f-6*u,f,1,.65,alvo=(57,52))
        brinquedos(d,t,p if id=='bola' else 1)
        if id=='lugar':
            d.texto(500,630-37*u,'?',116,MEL,140,6)
        return
    if id=='colo':
        with plano(d,360,753-enc*85,1+.085*u,360,758):
            fundo(d,relogio,True)
            banco(d)
            humano(d,a['p'],alegre,492,974,1.178,t+.23,dur)
            humano(d,a['m'],alegre,226,983,1.202,t,dur,(g,m))
            for i in range(3):
                f=(t*.46+i/3)%1
                d.coracao(361+18*sin(7*f),732-200*f,22*sin(pi*f),CORAL)
