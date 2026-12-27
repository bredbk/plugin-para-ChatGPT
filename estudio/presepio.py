"""O gato do presépio. Cenários, acessórios e encenação no palco Scarlett."""
from contextlib import contextmanager
from math import pi,cos,sin
from dataclasses import replace
from .scarlett import Pincel,Humano,adesivo,VERMELHO,VERDE,AZUL,OURO,TINTA,PAPEL,BRANCO,ease,sk,tinta,pose
from .natal import pinheiro
from .geometria import piso_x

@contextmanager
def plano(d,x,y,k=1,ax=0,ay=0,giro=0):
    c=d.c
    c.save();c.translate(x,y);c.rotate(giro);c.scale(k,k);c.translate(-ax,-ay)
    try:yield
    finally:c.restore()

def estrela(d,x,y,r):
    d.pol([(x+sin(a*pi/5)*r*(.49 if a%2 else 1),y-cos(a*pi/5)*r*(.49 if a%2 else 1)) for a in range(10)],OURO,TINTA,4)

def rua(d,t,desloc=0):
    d.caixa(-90,300,900,1200,'#ffd598')
    d.oval(552,530,71,71,PAPEL)
    for j in range(-1,6):
        x=j*180-50-desloc*.2
        y=625+38*sin(27*j)
        d.caixa(x,y,183,430,'#816979' if j%2 else '#9e7780')
        for l in range(2):
            for n in range(3):
                d.caixa(x+20+n*48,y+25+l*73,26,46,'#ffdfa3',3)
    for j in range(-1,5):
        x=j*260-desloc-43
        y=626+93*sin(5*j)
        d.caixa(x,y,264,540,('#b7644e','#598f89','#c77d61','#8d6376')[j%4],0,TINTA)
        d.caixa(x-7,y-10,273,28,'#704544',3,TINTA)
        for l in range(2):
            for n in range(2):
                a,b=x+28+117*n,y+44+l*135
                d.caixa(a,b,82,101,AZUL,6,TINTA)
                d.caixa(a+8,b+8,66,85,PAPEL if (j+l+n)%2 else '#9dd1da')
                d.linha([(a+42,b+8),(a+42,b+93)],AZUL,5)
                d.linha([(a+7,b+44),(a+74,b+44)],AZUL,5)
        d.arco(x+131,y-6,130,62,0,180,13,'#295c48')
        for h in range(7):
            d.oval(x+130+128*cos(.26+h*.43),y-6+64*sin(.26+h*.43),7,9,[OURO,'#f3684f',PAPEL][h%3])
    d.caixa(-100,948,920,524,'#c8afa1',0,TINTA)
    for j in range(4):d.linha([(-50,952+j*96),(770,952+j*96)],'#a28a82',4)
    for j in range(-2,7):
        d.linha([(piso_x(j*180,y,desloc),y) for y in (950,1280)],'#a28a82',4)

def figura(d,x,lado):
    # Pequenas figuras de madeira do presépio, imóveis e distintas da fotógrafa.
    azul=lado<0
    with plano(d,x,975,.93,0,0,4*lado*-1):
        manto='#538eaf' if azul else '#bc615d'
        pele='#f8c498'
        cabelo='#714337'
        d.caixa(-89,-260,178,260,manto,65,TINTA,5)
        d.pol([(-24,-242),(22,-242),(54,-11),(-54,-11)],PAPEL if azul else '#ef9b82')
        d.oval(0,-274,106,124,PAPEL if azul else cabelo,TINTA,5)
        d.oval(0,-263,84,94,pele,TINTA,5)
        if not azul:
            d.oval(0,-194,69,51,cabelo,TINTA,4)
            d.oval(0,-232,53,26,pele)
        for j in (-1,1):
            d.arco(j*32,-266,13,9,10,170,5)
            d.oval(j*49,-244,10,5,'#e88c7c')
            d.linha([(j*61,-147),(j*16,-170)],TINTA,39)
            d.linha([(j*61,-147),(j*16,-170)],manto,30)
            d.oval(j*13,-172,16,21,pele,TINTA,4)
        d.arco(0,-239,12,8,15,165,4)
        if azul:d.arco(0,-266,88,99,195,345,9,'#82b8c7')

def cabana(d,t,parede=True):
    if parede:ambiente(d)
    estrutura(d,t)

def ambiente(d):
    d.caixa(-372,377,1460,924,'#97634b')
    for j in range(-2,14):
        for h in range(-3,9):
            x=h*146+(j%2)*72
            d.caixa(x,404+56*j,140,50,['#c97e63','#cd896a','#bb7259'][(j+h)%3],5)
    d.caixa(-300,948,1400,600,'#bf9169')
    for j in range(6):d.linha([(-300,968+j*68),(1010,968+j*68)],'#956948',4)

def estrutura(d,t):
    d.caixa(17,568,684,431,'#643d36',3,TINTA,6)
    d.pol([(13,578),(360,428),(707,578)],'#643d36')
    for j in range(10):d.linha([(46+69*j,583),(46+69*j,998)],'#563634',4)
    for j in (-1,1):
        d.caixa(343+321*j,575,34,433,'#965639',4,TINTA)
        a,b=(360,452),(360+344*j,596)
        d.linha([a,b],TINTA,48);d.linha([a,b],'#ad6849',37)
        d.linha([(360,470),(360+j*340,612)],'#345a46',12)
        for h in range(1,9):
            k=h/9
            d.oval(360+j*343*k,480+144*k,8,11,[OURO,'#ec6758',BRANCO][h%3],TINTA,2)
    estrela(d,360,485,53)
    d.caixa(1,973,718,61,'#965639',8,TINTA,5)
    figura(d,135,-1);figura(d,585,1)
    d.oval(360,1007,226,29,'#341b284c')

def cesto(d):
    d.pol([(175,905),(545,905),(503,1030),(217,1030)],'#b7363e',TINTA,7)
    for j in range(3):
        y=941+j*33
        d.linha([(200+11*j,y),(520-11*j,y)],'#7d2533',5)
        for k in range(7):
            x=227+41*k+(j%2)*7
            d.linha([(x,y+7),(x+12,y-7)],'#f78162',6)
    d.caixa(157,884,406,44,'#dc4947',21,TINTA,6)
    d.linha([(185,895),(535,895)],'#ff9782',5)
    for j in range(13):
        x=190+27*j
        d.linha([(x,918),(x+14,895)],'#992c36',5)

def gato(d,g,m,t,dur,progresso,giro,dorme=False,aceno=0):
    c=d.c
    q=pose('parar',m.emocao,t,t,dur)
    extra=dict(olhar=6*sin(t*3),cauda=0,abraco=0)
    if dorme:m=m.model_copy(update={'acao':'dormir'})
    y=776+5*sin(3*t)+230*(1-progresso)
    d.oval(360,896,195,41,'#4a2e33',TINTA,5)
    c.save()
    c.clipRect(sk.Rect.MakeLTRB(-300,200,1090,904))
    with plano(d,360,y,.91,246,229,giro):
        def cara(p):
            p.oval(245,358,140,105,g.pelo,TINTA,5)
            g.cabeca(p,t,m,q,0,extra,t,dur)
        adesivo(c,cara,8)
    c.restore()
    cesto(d)
    for j in (-1,1):
        f=ease((progresso-.49)/.45)
        if f>.01:
            with plano(d,360+j*72,901-11*f-35*aceno*(j==1),f):
                d.oval(0,0,32,25,BRANCO,TINTA,5)
                for n in (-1,1):d.arco(n*9,20,4,8,195,329,3)

class Fotografa(Humano):
    def gesto(self,s,m,local,extra,q):
        if 'foto' not in extra:return super().gesto(s,m,local,extra,q)
        a=extra['foto']
        ang=(10+15*a,-63-68*a)
        return ang,ang

def humana(d,h,m,x,y,k,t,dur,foto=None,olhar=0):
    q=pose(m.acao,m.emocao,t,t,dur)
    if m.acao=='dormir':q=replace(q,inclinacao=8+6*sin(t*3))
    extra=dict(olhar=olhar,abraco=0,alcance=0)
    if foto!=None:extra['foto']=foto
    d.oval(x,y,93*k,14*k,'#34283140')
    with plano(d,x,y,k,230,400):
        h.desenhar(d.c,t,m,q,0,extra,t,dur)
        em_maos=foto is not None
        passo=q.passo if m.acao=='andar' else 0
        cx=230+3*passo
        cy=h.juntas(1,*h.gesto(t,m,t,extra,q)[1])[2][1] if em_maos else 307+1.5*abs(passo)
        # A alça se afrouxa quando a fotógrafa levanta a câmera.
        for lado in (-1,1):
            pontos=[(230+lado*44,246),(230+lado*(50+5*(foto or 0)),cy-9+30*(foto or 0)),(cx+lado*48,cy-19)]
            d.linha(pontos,TINTA,8)
            d.linha(pontos,'#9d7260',3)
        with plano(d,cx,cy,1,230,0,2*passo):
            d.caixa(208,-44,44,22,AZUL,6,TINTA)
            d.caixa(171,-30,118,69,'#546379',11,TINTA,4)
            d.oval(230,4,31,31,'#20324c',TINTA,5)
            d.oval(230,4,20,20,'#77b4c0',TINTA,4)
            d.oval(223,-1,6,6,BRANCO)
            d.caixa(260,-21,13,9,OURO,2)
        h.maos(d,t,m,t,extra,q)

def cena(dr,d,c,t,dur,p,enc):
    id=c.id
    g=dr.atores['g']
    h=Fotografa(dr.ep.personagens['f'],1)
    m=c.elenco[0]
    u=ease(p)
    if id in ('rua','sono','viu','risada','fim'):
        # A câmera termina o travelling no mesmo ponto dos planos de reação.
        desloc=215*u if id=='rua' else 215
        rua(d,t,desloc)
        pinheiro(d,piso_x(343,964,desloc),964,.76,t)
        if id=='rua':
            humana(d,h,m,173+224*u,1054-9*abs(sin(9*t)),1.36,t,dur,None,8)
        if id=='sono':
            humana(d,h,m.model_copy(update={'acao':'dormir'}),390,1066,1.53,t,dur)
        if id=='viu':
            with plano(d,515,991,.49,360,1025):
                cabana(d,t,False);cesto(d)
            humana(d,h,m,197+22*u,1061,1.27,t,dur,None,14)
        if id=='risada':
            v=ease((p-.2)/.44)
            humana(d,h,m,339,1069-abs(sin(9*t))*10*(1-v),1.53,t,dur,v)
            if .68<p<.82:
                f=sin((p-.68)/.14*pi)
                for a in range(3):
                    x=456+39*a;y=852+24*a
                    d.linha([(x,y),(x+f*(19+9*a),y-f*(53-14*a))],OURO,9)
        if id=='fim':
            humana(d,h,m.model_copy(update={'acao':'dormir'}),410,1057,1.51,t,dur)
        return
    if id=='foto':
        rua(d,t,215)
        with plano(d,360,750+92*(1-ease(t/.36)),.87,360,750,-4+5*u):
            d.caixa(120,387,480,734,AZUL,48,TINTA,8)
            d.caixa(140,420,440,663,BRANCO,32)
            d.pata(189,487,.85,VERMELHO)
            d.texto(378,477,'Nova York',37,AZUL,260)
            d.c.save();d.c.clipRect(sk.Rect.MakeLTRB(143,523,577,931))
            with plano(d,360,732,.66,360,733):
                cabana(d,t)
                gato(d,g,m.model_copy(update={'emocao':'bravo','acao':'parar'}),.22,2,1,0)
            d.c.restore()
            for j in range(3):
                r=ease((p-.2-j*.17)/.16)
                if r>.01:d.coracao(238+119*j,1003,30*r,VERMELHO)
        return
    escala={'bigodes':1.02+.18*u,'cesto':.92+.11*u,'quem':1.08+.24*u,'gato':1.06+.05*u,'cara':1.24+.12*u,'cinco':1.36-.08*u,'cama':1.11-.14*u}[id]
    with plano(d,360,753-enc*120,escala,360,749):
        cabana(d,t)
        if id=='cesto':
            gato(d,g,m,t,dur,.025+.052*u,4*sin(t*5))
        else:
            prog={'bigodes':.43+.39*ease(p*1.9),'quem':.08+.29*ease(1.7*p),'gato':.37+.63*ease(p*2.4)}.get(id,1)
            tilt=sin(3*t)*2+{'bigodes':-8,'gato':8*sin(pi*p),'cara':-7*u,'cinco':-7+11*u,'cama':4+6*u}.get(id,0)
            gato(d,g,m,t,dur,prog,tilt,id=='cama' and p>.44,
                 sin(pi*p)**2 if id in ('cinco','gato') else 0)


    if id=='cesto':
        d.caixa(147,1193,426,44,TINTA,9)
        d.texto(360,1215,'ABC News • Link na descrição' if dr.idioma=='pt' else 'ABC News • Link in description',26,PAPEL,400)
