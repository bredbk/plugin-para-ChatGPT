"""Direção de arte do especial de Natal. Medidas no palco 720 x 1280."""
from math import sin,cos,pi
import skia as sk
from .scarlett import TINTA,PAPEL,BRANCO,OURO,VERMELHO,AZUL,VERDE,tinta,ease

def pelo(d):
    # A cabeça já está recortada pela oval do motor. Pontos antes dos olhos.
    d.oval(123,129,69,60,'#60413c')
    d.oval(119,124,40,53,'#ad6542')
    d.oval(357,267,66,31,'#69463e')
    d.oval(386,250,36,23,'#a26542')
    d.oval(212,250,14,13,'#bd8051')
    d.pol([(283,87),(305,92),(270,159)],'#664338')
    d.oval(126,278,39,25,'#553b38')
    d.oval(131,275,20,15,'#9c6146')

def morango(d,x,y,k=1,angulo=0):
    c=d.c;c.save();c.translate(x,y);c.rotate(angulo);c.scale(k,k)
    p=sk.Path().moveTo(0,-47)
    p.cubicTo(-94,-80,-64,32,-9,68).quadTo(0,75,9,68)
    p.cubicTo(64,32,94,-80,0,-47).close()
    c.drawPath(p,tinta('#e54d40'));c.drawPath(p,tinta(TINTA,6))
    for yy,xs in [(-11,[-35,-12,12,35]),(12,[-23,0,23]),(35,[-11,11])]:
        for xx in xs:d.oval(xx,yy,3.6,6.3,'#ffdf94')
    d.pol([(-4,-51),(-39,-73),(-30,-49),(-52,-33),(-12,-39),(0,-20),(12,-39),(52,-33),(30,-49),(39,-73),(6,-51),(3,-78)],'#3d8758',TINTA,4)
    c.restore()

def pinheiro(d,x,y,k,t):
    c=d.c;c.save();c.translate(x,y);c.scale(k,k)
    d.caixa(-26,-122,52,124,'#8a5637',8,TINTA,6)
    for i in range(3):
        w=159-i*31;top=-355-85*i
        d.pol([(-w,top+285),(0,top),(w,top+285)],['#245b49','#2b7558','#40845f'][i],TINTA,5)
        d.arco(0,top+182,w*.77,62,15,165,6,OURO)
        for j in range(3):
            f=j*.69+.88
            d.oval(cos(f)*w*.79,top+184+sin(f)*65,15,15,[VERMELHO,PAPEL,OURO][(i+j)%3],TINTA,3)
    pts=[]
    for j in range(10):
        a=j*pi/5-pi/2;r=47 if j%2==0 else 23
        pts.append((r*cos(a),-514+r*sin(a)))
    d.pol(pts,OURO,TINTA,4)
    for j,(xx,h,col) in enumerate([(-110,81,'#bd4337'),(-10,60,'#438993'),(69,89,'#da6a3e')]):
        d.caixa(xx,-h,86,h,col,6,TINTA)
        d.caixa(xx+34,-h+3,16,h-6,OURO)
        d.caixa(xx-4,-h-3,94,19,col,4,TINTA)
        for a in (-1,1):d.oval(xx+43+12*a,-h-8,14,8,OURO,TINTA,3)
    c.restore()

def fundo(d,id,t):
    if id in ('morango','reencontro','colo'):
        # Uma sala natalina sem sobrepor árvore, janela e abajur.
        d.caixa(-90,300,900,625,'#f5d6a4')
        d.caixa(-90,770,900,155,'#509183')
        d.caixa(-90,911,900,28,PAPEL,0,TINTA)
        d.caixa(445,482,194,215,PAPEL,9,TINTA,6)
        d.caixa(459,496,166,187,AZUL)
        d.oval(577,538,24,24,PAPEL);d.oval(568,530,22,22,AZUL)
        d.linha([(542,490),(542,691)],PAPEL,9)
        d.linha([(454,590),(630,590)],PAPEL,9)
        pinheiro(d,151,954,.85,t)
        for j in range(15):
            x=10+50*j;y=435+26*sin(j*pi/7)**2
            if j<14:d.linha([(x,y),(x+50,435+26*sin((j+1)*pi/7)**2)],VERDE,5)
            d.oval(x,y+7,8,12,[OURO,VERMELHO,BRANCO][j%3],TINTA,2)
    if id=='tempo':
        d.caixa(40,592,237,245,OURO,22,TINTA,6)
        d.caixa(40,631,237,206,PAPEL,18,TINTA,6)
        for x in (87,230):d.caixa(x,561,20,65,AZUL,10,TINTA)
        ano=2014+round(9*ease((t-.13)/1.06))
        d.texto(158,730,str(ano),80,VERMELHO,222)
    if id in ('busca','pergunta','pista','resposta'):
        d.caixa(-90,300,900,615,'#f8deb3')
        d.caixa(-90,791,900,124,'#72a299')

def telefone(d,id,t,dur):
    enviado=id in ('pista','resposta')
    c=d.c;c.save()
    c.translate(168 if enviado else 552,735+56*(1-ease(t/.34)))
    d.caixa(-137,-231,274,462,AZUL,35,TINTA,6)
    d.caixa(-120,-197,240,384,'#e3f4eb',17)
    d.caixa(-35,-219,70,10,PAPEL,5)
    d.caixa(-30,203,60,10,PAPEL,5)
    if id=='busca':
        d.caixa(-110,-165,220,58,BRANCO,16,TINTA,3)
        d.oval(-80,-140,13,13,None,TINTA,4)
        d.linha([(-73,-131),(-63,-121)],TINTA,4)
        d.texto(17,-137,'Família'[:max(1,round(7*ease(t/1.2)))],31,TINTA,142)
        for j in range(3):
            f=ease((t-.46-j*.22)/.23)
            if f>0:
                y=-55+j*82
                d.caixa(-107,y-32,214*f,62,'#b2dbcd' if j==1 else BRANCO,15)
                if f>.85:
                    d.oval(-73,y-6,11,11,VERDE)
                    d.oval(-73,y+12,20,8,VERDE)
                    d.caixa(-38,y-8,119,13,VERDE,6)
        if t>1.65:d.linha([(65,24),(73,33),(87,15)],VERMELHO,6)
    else:
        if t<.78 and not enviado:
            for j in range(3):d.oval(-38+j*38,-113+7*sin(10*t+j),8,8,VERDE)
        else:
            d.caixa(-106,-171,212,103,BRANCO,18)
            d.texto(0,-143,'Você perdeu',32,TINTA,188)
            d.texto(0,-100,'uma gata?',34,TINTA,184)
        if enviado:
            m=1 if id=='resposta' else ease((t-.17)/.5)
            if m>0:morango(d,0,16,m*(.81+.06*sin(4*t)),7*sin(t*3))
        if id=='resposta' and t>.28:
            d.caixa(-31,102,134,59,VERDE,16)
            d.texto(36,130,'Sim!',36,PAPEL,108)
    c.restore()

def frente(d,id,t,dur,onde):
    if id in ('busca','pergunta','pista','resposta'):telefone(d,id,t,dur)
    if id in ('morango','nome'):
        x=595
        f=ease((t-.08)/.36)
        if f>0:
            d.oval(x,630+9*sin(t*3),75*f,75*f,PAPEL,TINTA,5)
            morango(d,x,631+9*sin(t*3),.74*f,9*sin(3*t))
    if id=='dezembro':
        x,y,k,_=onde['g']
        p=ease((t-.12)/.73)-ease((t-dur+.6)/.55)
        yy=y-335-86*(1-p)
        d.caixa(x-93,yy-71,186,93,AZUL,20,TINTA,5)
        d.caixa(x-76,yy-53,152,55,'#e2efde',8)
        d.texto(x,yy-28,'CHIP' if t<1.5 else 'LIDO',34,VERDE,128)
        if t>1.5:d.oval(x+68,yy+11,6,6,OURO)
        for j in range(3):
            f=(t*1.6+j/3)%1
            if .3<t<1.9:d.arco(x,yy+10,16+39*f,25+46*f,50,130,5,VERDE)
