import av,numpy as np,os
from PIL import Image,ImageDraw,ImageFont,ImageOps
from math import *
from functools import lru_cache
nav='#16203c';cream='#fff1d6';gold='#ffcd74';fur='#f69342';rust='#b94927';teal='#358888'
@lru_cache(None)
def font(n):return ImageFont.truetype('C:/Windows/Fonts/seguibl.ttf',n)
def label(x,y,s,n,c=cream):
 while d.textlength(s,font=font(n))>610:n-=1
 d.text((x,y),s,font=font(n),anchor='mm',fill=c)
def oval(x,y,a,b,c):d.ellipse((x-a,y-b,x+a,y+b),fill=c)
def box(x,y,w,h,c,r=20):d.rounded_rectangle((x,y,x+w,y+h),r,c)
def line(p,c,w):d.line(p,c,width=w,joint='curve')
def cat(x,y,k,run=False):
 def o(a,b,u,v,c):oval(x+a*k,y+b*k,u*k,v*k,c)
 def p(points,c):d.polygon([(x+a*k,y+b*k) for a,b in points],fill=c)
 q=t*(14 if run else 2)
 trail=[(x+k*(-65-95*sin(i*.022)),y+k*(120-i+30*sin(q+i*.03))) for i in range(151)]
 line(trail,fur,int(34*k));line(trail[-36:],cream,int(34*k))
 o(0,100,87,94,fur);o(0,116,52,70,cream)
 for j in [-1,1]:
  h=sin(q)*j*(43 if run else 0)
  o(j*45+h,178+min(0,h*.5),35,20,cream)
 y+=k*5*sin(q)
 for j in [-1,1]:
  p([(j*99,-20),(j*(94+4*sin(q)),-116),(j*21,-68)],fur)
  p([(j*84,-35),(j*84,-93),(j*42,-57)],rust)
 o(0,0,109,86,fur)
 for j in [-1,0,1]:p([(j*26-9,-78),(j*26+9,-78),(j*22,-38+10*(j==0))],rust)
 for j in [-1,1]:
  if N==2:o(j*42,-8,22,26,gold)
  o(j*42,-8,15,1 if t%3.2<.14 else 21,nav)
  if t%3.2>=.14:o(j*42+4,-15,5,5,cream)
  o(22*j,33,31,23,cream)
  for i in range(3):line([(x+j*57*k,y+(22+i*9)*k),(x+j*127*k,y+(9+i*21)*k)],nav,max(1,int(2*k)))
 p([(-13,20),(13,20),(0,33)],rust)
def person(x,y,k,boy=False,sleep=False):
 def o(a,b,r,h,c):oval(x+a*k,y+b*k,r*k,h*k,c)
 skin='#f6ae80';hair='#dad5cd' if N==2 and not boy else '#502b37'
 o(0,0,115,111 if boy else 152,hair);o(0,5,92,93,skin)
 o(-39,-71,68,33,hair);o(52,-72,52,40,hair)
 for a in [-35,35]:
  o(a,8,8,2 if sleep else 12,nav);o(a*1.5,32,16,7,'#eb876c')
 o(0,28,10,6,'#cd694d')
 if not sleep and i in (9,10,12,13,14):o(0,55,10,12,hair)
 elif not sleep:d.arc((x-18*k,y+32*k,x+18*k,y+54*k),0,180,nav,4)
def eyes(x,y,k):
 for j in [-1,1]:
  oval(x+j*37*k,y,11*k,(2 if t%2.7<.12 else 15)*k,nav)
  if t%2.7>=.12:oval(x+(j*37+3)*k,y-5*k,4*k,4*k,white)
def human(x,y,k,adult=False,sad=False):
 oval(x,y+159*k,103*k,122*k,red if adult else '#ffc145')
 oval(x,y-9*k,99*k,110*k,'#61343b')
 if bird:oval(x-62*k,y-95*k,43*k,43*k,'#61343b')
 oval(x,y+4*k,89*k,89*k,skin)
 oval(x-36*k,y-68*k,59*k,28*k,'#61343b')
 eyes(x,y,k)
 if sad:oval(x,y+40*k,12*k,14*k,ink)
 else:d.arc((x-23*k,y+12*k,x+23*k,y+49*k),0,180,ink,max(2,int(6*k)))
def animal(x,y,k,flap=False):
 def o(a,b,w,h,c):oval(x+a*k,y+b*k,w*k,h*k,c)
 def l(a,b,c,w):line([(x+a[0]*k,y+a[1]*k),(x+b[0]*k,y+b[1]*k)],c,int(w*k))
 r=sin(t*17) if flap else sin(t*3)
 if bird:
  l((0,110),(79,253),'#177665',46)
  for j in [-1,1]:
   for h in range(3):
    a=1.2*r+.25*h if flap else 1.18+.13*h
    b=68*j+j*cos(a)*(130-16*h);e=70+sin(a)*125
    l((53*j,71),(b,e),[teal,'#148671',green][h],38);o(b,e,19,19,[teal,'#148671',green][h])
  o(0,95,87,104,green);o(0,105,66,78,'#d0e2be')
  for j in [-1,1]:o(j*33,190,24,11,fur)
  o(0,-8,105,102,green);o(0,6,87,78,'#e0ead6')
  for j in [-1,1]:o(64*j,23,15,9,'#faac7a')
  if flap:o(0,36,23,16+r*13,rust)
  o(0,19,29,18,fur)
  poly([(x-27*k,y+23*k),(x+27*k,y+23*k),(x,y+45*k)],fur)
 else:
  l((-48,124),(-145,86+r*35),ink,32);o(-145,86+r*35,16,16,ink)
  o(0,120,92,117,ink)
  for j in [-1,1]:
   o(j*52,215+j*r*16,40,23,'#384265')
   o(j*107,7+17*j*r,44,93,'#191d34')
  o(0,93,96,24,'#d8f1ff' if i>=15 else red)
  o(0,119,22,22,gold)
  o(0,-8,108,103,'#394264')
  for j in [-1,1]:o(j*37,-10,21,25,white)
  o(0,70,20,22+6*r,'#fd7e88')
  for j in [-1,1]:o(j*23,36,38,32,'#657597')
  o(0,21,27,18,'#11152a')
 eyes(x,y-10*k,k)
import sys
N=int(sys.argv[1])
name=['Tara','Masha','Piran','Lilly'][N]
bird=N%2
fur,rust,sky,accent=[('#bc8963','#70412d','#8bd9e3','#fc684c'),('#9c94aa','#524665','#7495c8','#fa6969'),('#43455c','#252641','#a9dfcd','#eaa521'),('#f7af58','#ad5130','#edaa80','#be4561')][N]
ink='#242340';white='#fff7dc';red='#e75842'
heads=['BAKERSFIELD  •  2014','OBNINSK  •  2015','CORNWALL  •  2021','OREGON  •  2021']
sources=['spcaLA','The Moscow Times','CBS News','PETA']
texts=["""O prêmio de cão herói|foi para uma... gata?
Pois é. Essa é a Tara.
E uma câmera gravou|o motivo da escolha.
Era maio de 2014,|na Califórnia.
Jeremy brincava de bicicleta|na frente de casa.
A mãe dele estava por perto.|Tara também.
De repente, o cachorro|do vizinho escapou.
Ele correu até Jeremy|e o derrubou da bicicleta.
Antes que a mãe reagisse,|Tara já estava a caminho.
A gata se lançou|contra o cachorro.
Ele soltou Jeremy.|Mas Tara não parou.
Foi atrás dele até tirá-lo|do quintal.
A câmera de segurança|registrou tudo.
O pai de Jeremy publicou|as imagens no YouTube.
Milhões de pessoas viram|o que Tara tinha feito.
Em 2015, a spcaLA abriu|uma exceção no prêmio.
A gata levou o título|de Cão Herói Nacional.
E a comida por um ano?|Essa veio certa. De gato!""","""Masha entrou numa caixa.|Já tinha alguém lá dentro.
Um bebê de cerca|de dois meses.
E fazia frio naquele inverno|na Rússia.
Masha vivia num prédio|na cidade de Obninsk.
Os moradores cuidavam dela|e davam comida à gata.
Em 10 de janeiro, foi a vez|de Masha cuidar de alguém.
Na entrada do prédio,|havia uma caixa de papelão.
Tinham deixado ali um bebê|de macacão.
Ao lado dele, fraldas|e comida de bebê.
Masha entrou na caixa|e se aconchegou junto dele.
O calor da gata ajudou|a aquecer o pequeno.
Ela chegou a lamber o bebê.
E os miados de Masha|chamaram a atenção.
Os moradores descobriram|quem estava ali com ela.
Uma ambulância chegou|para buscar o menino.
Masha seguiu os socorristas|até lá fora.
No hospital, os médicos|disseram que ele estava bem.
Naquele inverno, o primeiro|abraço veio de uma gata.""","""Piran miava à beira|de um barranco.
A pista estava mais de|20 metros abaixo dele.
E ninguém lá em cima|conseguia ver.
Na Inglaterra, uma senhora|de 83 anos desapareceu.
Já tinha passado|mais de uma hora.
Os vizinhos pediram ajuda.|A polícia começou as buscas.
Enquanto isso, Piran|continuava no alto.
O gato preto miava|sem parar.
Até que uma pessoa|que passava por ali ouviu.
Ela seguiu o som|e encontrou a tutora dele.
A senhora tinha caído|num riacho lá embaixo.
Eram cerca de 21 metros|até o alto do barranco.
O terreno irregular|dificultava o acesso.
A equipe de resgate usou|uma maca para içá-la.
Um helicóptero levou|a senhora ao hospital.
Ela estava em estado estável.
A polícia fez questão|de dar o crédito ao gato.
O miado de Piran mostrou|onde procurar.""","""Por que Lilly cheirava|sempre o mesmo lugar?
Era um cantinho da lareira|da casa nova.
E a insistência dela|protegeu uma família.
Poucos meses antes, Lilly|tinha sido abandonada.
Ela tinha três anos|quando conheceu um casal.
Sandi e Mike abriram|as portas para a gatinha.
Era um lar temporário.
Mas logo os dois decidiram|adotar Lilly de vez.
Em 12 de fevereiro,|algo chamou a atenção dela.
Lilly foi até a lareira a gás.
Cheirou bem de perto|uma pequena válvula.
E continuou farejando|aquele ponto.
O casal reparou em Lilly.|Havia um vazamento de gás.
A companhia de gás|foi até a casa.
A equipe vedou o vazamento.
A história rendeu a Lilly|um prêmio da PETA.
Sandi e Mike tinham dado|um lar à gatinha.
E foi o focinho dela que|ajudou a proteger os dois."""][N].splitlines()
def poly(p,c):d.polygon(p,c)
def hero(x=365,y=516,k=1.7):
 oval(x,838,186,22,'#384360')
 cat(x,y+7*r,k+.055*ease)
def human(x,y,k,who=0):
 for j in [-1,1]:
  line([(x+j*39*k,y+148*k),(x+j*46*k,y+236*k)],ink,int(k*41))
  oval(x+j*46*k,y+236*k,33*k,13*k,white)
 oval(x,y+123*k,105*k,112*k,[teal,accent,'#975c96','#5464ac'][who])
 person(x,y+4*r,k,who in (0,3))
 if who==2:
  for j in [-1,1]:d.ellipse((x+(j*35-28)*k,y-16*k,x+(j*35+28)*k,y+34*k),outline=ink,width=4)
def med(x,y,k=1):
 line([(x-66*k,y-90*k),(x,y),(x+66*k,y-90*k)],red,int(24*k))
 oval(x,y,61*k,61*k,gold);oval(x,y,48*k,48*k,'#e99427')
 poly([(x+sin(a*pi/5)*(38 if a%2==0 else 16)*k,y-cos(a*pi/5)*(38 if a%2==0 else 16)*k) for a in range(10)],cream)
def heart(x,y,k):
 for j in [-1,1]:oval(x+j*16*k,y,21*k,21*k,red)
 poly([(x-35*k,y+8*k),(x+35*k,y+8*k),(x,y+47*k)],red)
def wheel(x,y,k):
 oval(x,y,k,k,ink);oval(x,y,k-9,k-9,white)
 for a in range(8):line([(x,y),(x+(k-10)*sin(t*4+a*pi/4),y+(k-10)*cos(t*4+a*pi/4))],teal,4)
 oval(x,y,10,10,ink)
def bike(x):
 for j in [-1,1]:wheel(x+116*j,730,76)
 line([(x-116,730),(x-32,628),(x,730),(x+76,622),(x-32,628)],red,14)
 line([(x+116,730),(x+60,557),(x+101,557)],ink,10)
def wagon(x):
 box(x-158,537,316,161,white);box(x+73,574,104,123,white);box(x+94,591,65,50,teal)
 box(x-89,559,26,86,teal);box(x-119,589,86,26,teal)
 box(x-16,510,50,27,red if r>0 else gold)
 for j in [-1,1]:wheel(x+101*j,706,42)
def snow():
 for j in range(52):
  x=(j*193+32*sin(j+t))%720;y=(83*j+73*t)%950
  oval(x,y,3+j%4,3+j%4,white)
def baby(x,y):
 oval(x,y+76,87,125,'#71c7d8');oval(x,y,81,83,white);oval(x,y,65,64,'#ffbc93')
 for j in [-1,1]:line([(x+26*j-8,y+3),(x+26*j+8,y+3)],ink,5)
 oval(x,y+27,10,7,red)
 for j in range(3):oval(x,y+86+33*j,6,6,white)
def rays(x,y):
 for j in [-1,1]:
  for a in range(3):
   z=120+16*r;line([(x+j*z,y+24*a),(x+j*(z+39),y+42*a-18)],white,7)
def home(x,y):
 box(x-164,y,328,340,white);poly([(x-200,y),(x,y-139),(x+200,y)],accent)
 box(x-47,y+151,94,189,teal)
 for j in [-1,1]:box(x+j*90-41,y+37,82,83,gold if N==1 else '#89bbd4',10)
def render(f):
 global i,t,r,ease,d
 t=f/30;i=f//100;u=f%100/100;ease=.5-.5*cos(pi*u);r=sin(4*t)
 im=Image.new('RGB',(720,1280),sky);d=ImageDraw.Draw(im)
 oval(540,317,79,79,white if N==1 else gold)
 for j in range(3):
  x=(t*21+312*j)%1010-161;y=266+j*89
  for z in [-1,0,1]:oval(x+z*55,y,61,31 if z else 55,cream)
 box(-10,612,750,421,['#76b894','#dbeeff','#519e7a','#b45f50'][N])
 if N==0:
  home(200,391)
  for x in range(0,720,48):box(x,571,42,108,'#f8d998')
  box(-10,708,740,270,'#717a97')
  if i in (3,4,5,7):
   x=175+303*ease if i==4 else 245
   if i==5:human(560,393,.87,1)
   human(x,475,.81);bike(x)
   if i==7:animal(780-294*ease,607+9*r,.72,True)
   else:cat(589,761,.55)
  elif i in (6,8,9,10,11):
   x=475+(395*ease if i in (10,11) else 0)
   if i==6:x=810-409*ease
   if i in (8,9,10):human(106,590,.78)
   animal(x,601+17*sin(12*t),.85,True)
   if i!=6:cat([0,0,0,0,0,0,0,0,80+203*ease,234+131*ease,351+173*ease,320+275*ease][i],647-140*sin(pi*ease)+14*r,.86,True)
  elif i in (2,12,13,14):
   box(43,278,630,536,ink,38);box(66,301,584,478,'#6aadaf')
   human(200,486,.85);cat(382+129*ease,508+9*r,1.01,True)
   if i in (2,12):
    oval(113,348,12,12,red if r>0 else white);label(189,345,'REC',32)
   else:
    box(110,712,492,13,white,6);box(110,712,30+460*ease,13,red,6)
    label(355,859,'YouTube' if i==13 else 'MILHÕES DE VIEWS',35)
  else:
   hero()
   if i in (0,15,16):med(364,746+9*r)
   if i==17:
    box(169,726,390,140,red,45);label(364,790,'RAÇÃO FELINA',37)
 elif N==1:
  home(357,353)
  if i in (0,1,6,7,8,9,10,11,12,13):
   box(65,515,586,330,'#aa593c')
   if i==13:human(200,387,.73,1)
   if i!=6: baby(469,582+3*r)
   if i==8:
    box(132,545,145,190,white);box(146,518,118,47,teal);heart(201,608,.9)
   if i in (0,9,10,11,12,13):
    x=213+64*ease
    cat(x,574-172*sin(pi*ease) if i in (0,9) else 574+10*r,1.03)
    if i==12:rays(x,555)
    if i==11:heart(374,435+10*r,.73)
   box(56,698,605,175,'#dc9055');box(299,698,114,175,'#f3be77',1)
   if i==0 and u<.52:box(366,480,292,220,'#dc9055')
  elif i in (14,15):
   x=670-320*ease if i==14 else 344+363*ease
   wagon(x);cat(x-184,789+8*r,.65,True)
  elif i==16:
   box(85,302,550,543,white);box(101,330,520,471,teal);baby(363,519+r*6);heart(351,380,.64)
  elif i in (3,4,5):
   human(181,476,1.16,1);cat(484,586+r*8,1)
   box(330,765,285,80,red,38);heart(342,367+9*r,.72)
  else:hero()
  if i!=16:snow()
 elif N==2:
  for j in range(4):
   x=71+201*j;line([(x,456),(x,659)],'#844937',25);oval(x,446+10*sin(j+t),98,123,'#338275')
  box(-10,617,740,339,'#80c36c')
  if i in (0,1,2,6,7,8,9,10,11,12,13):
   box(-30,523,780,460,'#966346',5);box(-15,501,331,355,'#664741')
   box(-30,479,363,62,'#8dcb55');box(-15,868,750,95,'#47b9d3')
   for j in range(15):oval((t*77+j*109)%720,884+17*(j%3),25,4,white)
   for j in range(10):oval(420+98*(j%3),565+78*(j//3),27,14,'#b78354')
   cat(197,365+6*r,.62)
   if i in (0,6,7):
    for jj in range(3):
     a=(t*.5+jj/3)%1;oval(399+135*a,480+362*a,12,6,gold)
   if i in (0,6,7,8):rays(194,339)
   if i in (8,9,12,13):human(-81+149*ease if i==8 else 77,343,.53)
   if i in (9,10,11,12,13):
    y=749-(300*ease if i==13 else 0)
    if i==13:
     line([(250,478),(374,y+75),(604,y+75),(298,485)],white,5)
     box(351,y+67,278,29,gold)
    oval(521,y+29,86,38,'#964a91');person(409,y,.58)
   if i in (1,11):
    line([(334,497),(334,834)],cream,6)
    for yy in [497,834]:line([(314,yy),(353,yy)],cream,6)
    box(365,562,233,86,nav);label(480,601,'21 metros',36)
  elif i==14:
   x=145+395*ease;y=567-151*ease+6*r
   poly([(x-41,y-24),(x-196,y-72),(x-185,y-13),(x-42,y+29)],red)
   oval(x,y,115,78,red);oval(x+54,y-15,42,36,white)
   line([(x,y-61),(x,y-110)],ink,11)
   a=173*cos(t*23);line([(x-a,y-111),(x+a,y-111)],ink,10)
   line([(x-65,y+88),(x+80,y+88)],ink,9)
   for j in [-1,1]:line([(x+j*48,y+55),(x+j*48,y+87)],ink,8)
   cat(180,734,.77)
  elif i in (3,4,5,15):
   if i==4:
    oval(362,520,194,194,nav);oval(362,520,174,174,white)
    for j in range(12):oval(362+145*cos(j*pi/6),520+145*sin(j*pi/6),8,8,ink)
    line([(362,520),(362+133*sin(t*2),520-133*cos(t*2))],red,10)
    line([(362,520),(362+88*sin(ease*.69),520-88*cos(ease*.69))],nav,14)
   else:
    human(267,471,1.45,0 if i==5 else 2)
    cat(528,660,.94)
    if i==5:box(351,406,81,142,nav);box(361,415,61,106,sky)
    if i==15:heart(531,397+13*r,1)
  else:hero();heart(571,316+9*r,1)
 else:
  box(0,0,720,593,sky,0)
  for j in range(18):box(j*44,0,6,637,'#d68867')
  box(0,580,720,34,white,0)
  oval(354,811,330,86,'#de7d55')
  if i in (0,1,2,8,9,10,11,12,13,14):
   box(322,300,356,395,'#903c3a')
   for j in range(4):
    for h in range(3):box(334+h*110,315+j*93,103,84,'#ad5650',10)
   box(396,443,221,253,ink,54)
   box(284,290,428,53,'#623446');box(306,669,387,42,'#623446')
   for h in range(3):box(412+54*h,604-14*(h%2),78,39,'#a26443')
   line([(361,649),(361,581),(399,581)],cream,17)
   oval(361,581,27,27,ink);oval(361,581,20,20,gold)
   line([(349,581),(373,581)],ink,6)
   if i in (10,11,12):
    for j in range(3):
     a=(j/3+t)%1
     d.arc((310-37*a,537-19*a,382,624+19*a),140,220,cream,4)
   if i in (12,13,14):
    human(544,426,1.08,1 if i==12 else 3)
    if i>12:
     box(431,326,224,58,gold,26);box(407,373,266,21,gold)
     if i==14:box(308,516,107,102,teal,50);line([(330,562),(352,582),(389,541)],white,11)
   cat(103+114*ease if i in (8,9) else (232+16*sin(t*7) if i in (10,11) else 198+13*r),585+7*r,1.05,i==9)
  elif i in (4,5,6,7,16,17):
   human(185,456,1.11,1);human(507,453,1.11,3)
   cat(348,647,1.1)
   if i in (6,7,16,17):heart(347,427+8*r,.98)
  else:
   hero()
   if i==15:med(353,744+9*r)
 if i in (15,16,17):
  for j in range(31):
   x=(j*193+40*sin(j+t))%720
   if abs(x-360)>240:box(x,(j*73+t*89)%923,11,19,[cream,gold,red,teal][j%4],4)
 box(-5,925,730,420,nav,0)
 box(90,104,540,69,nav,35)
 label(360,137,heads[N] if 3<=i<12 else name.upper()+'  •  HISTÓRIA REAL',28,gold)
 for j,s in enumerate(texts[i].split('|')):label(340,986+64*j+(32 if '|' not in texts[i] else 0)+int(14*exp(-u*28)),s,48,cream if j==0 else gold)
 if i==17:label(340,1111,'Fonte • '+sources[N],24,white)
 for j in range(6):box(116+j*78,1151,68,6,gold if j<=i//3 else '#44506b',3)
 return im

R=48000
audio=np.zeros(R*60)
def note(start,midi,vol,duration):
 s=int(start*R);a=audio[s:s+int(duration*R)];z=np.arange(len(a))/R;w=2*pi*440*2**((midi-69)/12)*z
 a+=vol*(np.sin(w)+.25*np.sin(2.002*w)+.08*np.sin(3*w))*np.exp(-4*z/duration)*np.minimum(z*70,1)
rng=np.random.default_rng(783+N)
beat=15/[32,28,30,34][N]
bars=[32,28,30,34][N]
for b in range(bars):
 root=([48,53,48,55,57,53,55,48] if not bird else [50,57,59,55,50,55,57,50])[b%8]
 if b==bars-1:root=50 if bird else 48
 root+=[2,-2,0,3][N]
 third=3 if root-[2,-2,0,3][N]==(59 if bird else 57) else 4
 chord=[0,third,7,12,12+third,19]
 for j in range(8):
  start=(b*4+j*.5)*beat+(.038 if j%2 and not bird else 0)
  if b==bars-1 and j>0:continue
  soft=19<start<29 or 35<start<40
  if j in (0,4,7):
   note(start,root-12+(7 if j==4 else 0),.27,.63)
  if j in ([1,3,5,7] if not bird else [0,3,6]) or b==bars-1:
   for h in chord[:3]:note(start,root+h+12,.056,.38 if b<bars-1 else 1.8)
  melody=([[3,4,5,-1,4,3,2,-1],[2,-1,3,4,3,-1,1,2],[4,3,-1,2,3,4,5,-1],[3,-1,2,-1,0,-1,-1,-1]] if bird else [[2,-1,3,4,-1,3,2,1],[2,-1,1,2,3,-1,-1,4],[5,-1,4,3,2,1,2,-1],[3,-1,-1,2,0,-1,-1,-1]])[(b+N)%4][j]
  if melody>=0 and (not soft or j%4==0):
   m=root+chord[melody]+12
   note(start,m,.15,.46 if bird else .72)
   note(start+.1,m+12,.024,.3)
  s=int(start*R);a=audio[s:s+7200];z=np.arange(len(a))/R
  if j%4==0:a+=.23*np.sin(2*pi*(51*z+1.6*(1-np.exp(-48*z))))*np.exp(-23*z)
  if not soft:
   noise=rng.normal(size=len(a));noise=np.diff(noise,prepend=0)
   a+=noise*(.039 if j%4==2 else .013)*np.exp(-z*(33 if j%4==2 else 78))
for when in ([.15,2,26.8,30.2,32,56.8] if bird else [3.5,12,46.8,50.2]):
 for j in range(2):
  s=int((when+j*.19)*R);z=np.arange(6900)/R
  audio[s:s+6900]+=.082*np.sin(2*pi*((1050 if bird else 600)*z+(3200 if not j else -1800)*z**2))*np.sin(pi*z/z[-1])**2
audio*=.86/max(abs(audio.max()),abs(audio.min()))
audio[-R:]*=np.linspace(1,0,R)

out=av.open(name+"-Final"+chr(46)+chr(109)+chr(112)+chr(52),'w');v=out.add_stream('libx264',rate=30);v.width=720;v.height=1280;v.pix_fmt='yuv420p';v.options={'preset':'veryfast','crf':'18'}
sound=out.add_stream('aac',rate=R);sound.layout='mono'
sheet=Image.new('RGB',(720,6*214))
for i in range(18):sheet.paste(render(i*100+65).resize((120,214)),(i%6*120,i//6*214))
sheet.crop((0,0,720,642)).save(name+"-Final"+chr(46)+chr(106)+chr(112)+chr(103),quality=94)
if len(sys.argv)>2:sys.exit()
for f in range(1800):
 frame=av.VideoFrame.from_ndarray(np.asarray(render(f)),format='rgb24');frame.pts=f
 for p in v.encode(frame):out.mux(p)
 af=av.AudioFrame.from_ndarray(audio[f*1600:f*1600+1600].astype('float32')[None,:],format='flt',layout='mono');af.sample_rate=R;af.pts=f*1600
 for p in sound.encode(af):out.mux(p)
for stream in [v,sound]:
 for p in stream.encode():out.mux(p)
out.close()
print(av.open(name+"-Final"+chr(46)+chr(109)+chr(112)+chr(52)).duration,os.stat(name+"-Final"+chr(46)+chr(109)+chr(112)+chr(52)).st_size)

