from math import pi
import hashlib
import av,numpy as np
from fractions import Fraction
R=48000
def read(path):
 with av.open(path) as c:
  res=av.AudioResampler(format='flt',layout='mono',rate=R)
  return np.concatenate([x.to_ndarray().flatten() for fr in c.decode(audio=0) for x in res.resample(fr)]+[x.to_ndarray().flatten() for x in res.resample(None)])
path='Masha-Supertonic-M1.mp4'
voice=read(path)[:60*R]
N=1;bird=1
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
   note(start,m,.075,.46 if bird else .72)
   note(start+.1,m+12,.024,.3)
  s=int(start*R);a=audio[s:s+7200];z=np.arange(len(a))/R
  if j%4==0:a+=.23*np.sin(2*pi*(51*z+1.6*(1-np.exp(-48*z))))*np.exp(-23*z)
  if not soft:
   noise=rng.normal(size=len(a));noise=np.diff(noise,prepend=0)
   a+=noise*(.039 if j%4==2 else .013)*np.exp(-z*(33 if j%4==2 else 78))
env=np.sqrt(np.mean(voice.reshape(-1,480)**2,axis=1))
gate=np.convolve((env>.016).astype(float),np.ones(32),'same').clip(0,1)
gate=np.convolve(np.pad(gate,(15,15),'edge'),np.hanning(31)/15,'valid')
t=np.arange(len(voice))/R
bed=audio/np.std(audio)*np.std(voice)*10**((-14-7*np.repeat(gate,480))/20)*np.minimum(1,t/.24)*np.minimum(1,(60-t)/1.65)
audio=(voice+bed)*min(1,.86/max(abs(voice+bed)))
name='Masha-GatoDrama-M1-Trilha.mp4'
with av.open(path) as c,av.open(name,'w',options={'movflags':'+faststart'}) as o:
 v=o.add_stream_from_template(c.streams.video[0])
 h=o.add_stream('aac',rate=R);h.layout='mono';h.bit_rate=144000
 j=0
 for pkt in c.demux(video=0):
  if pkt.dts is None:continue
  while j<len(audio) and j/R<=float(pkt.dts*pkt.time_base)+.15:
   af=av.AudioFrame.from_ndarray(audio[j:j+1024].astype('float32')[None,:],format='flt',layout='mono');af.sample_rate=R;af.pts=j;af.time_base=Fraction(1,R)
   for q in h.encode(af):o.mux(q)
   j+=1024
  pkt.stream=v;o.mux(pkt)
 for q in h.encode():o.mux(q)
with av.open(name) as c:print(c.duration,c.streams.video[0].frames,j,np.std(read(name)))
def check(p):
 with av.open(p) as c:return hashlib.sha256(b''.join(bytes(pkt) for pkt in c.demux(video=0))).hexdigest()
y=read(name)[:len(voice)]
print(check(path)==check(name),np.corrcoef(y,voice)[0,1],20*np.log10(np.std(bed)/np.std(voice)),max(abs(y)),len(y))
