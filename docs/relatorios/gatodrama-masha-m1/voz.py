import imageio_ffmpeg as ii, subprocess as sp
ff=ii.get_ffmpeg_exe()
lines=open('falas.txt',encoding='utf8').read().splitlines()
assert len(lines)==18
import numpy as np,onnxruntime as ort,json,unicodedata,wave,time
def read(n):return json.load(open('s3/'+n+'.json'))
a=read('onnx/tts')
idx=read('onnx/unicode_indexer')
sr=a['ae']['sample_rate']
k=a['ttl']['chunk_compress_factor']
chunk=k*a['ae']['base_chunk_size']
def model(n):return ort.InferenceSession('s3/onnx/'+n+'.onnx',providers=['CPUExecutionProvider'])
dp,enc,vec,voc=map(model,['duration_predictor','text_encoder','vector_estimator','vocoder'])
for v in ['M1']:
 start=time.time()
 style=read('voice_styles/'+v)
 def st(n):return np.array(style[n]['data'],np.float32).reshape(style[n]['dims'])
 np.random.seed(75)
 parts=[]

 track=np.zeros(sr*60,np.float32)
 for j,phrase in enumerate(lines):
  speed=1.04
  t='<pt>'+unicodedata.normalize('NFKD',phrase)+'</pt>'
  args=dict(text_ids=np.array([[idx[ord(x)] for x in t]],np.int64),text_mask=np.ones((1,1,len(t)),np.float32))
  d=dp.run(None,dict(**args,style_dp=st('style_dp')))[0].item()/speed
  if d>3.085: print("Verifique possível corte na fala",j+1,d)
  d=min(d,3.085)
  emb=enc.run(None,dict(**args,style_ttl=st('style_ttl')))[0]
  n=int(np.ceil(sr*d/chunk))
  x=np.random.randn(1,k*a['ttl']['latent_dim'],n).astype('f')
  for i in range(8):
   x=vec.run(None,dict(noisy_latent=x,latent_mask=np.ones((1,1,n),'f'),text_emb=emb,style_ttl=st('style_ttl'),text_mask=args['text_mask'],current_step=np.array([i],'f'),total_step=np.array([8],'f')))[0]
  y=voc.run(None,{'latent':x})[0].flatten()[:int(sr*d)]

  assert np.isfinite(y).all() and y.std()>.001
  y*=min(.88/max(abs(y)),.11/y.std())
  pos=j*sr*10//3+int(sr*min(.31,(3.33-d)*.42))
  track[pos:pos+len(y)]=y
  print(v,j,round(d,2))
 name='Masha-Supertonic-'+v+'.mp4'
 sp.run([ff,'-y','-loglevel','error','-i','Masha-Final.mp4','-f','f32le','-ar',str(sr),'-ac','1','-i','pipe:0','-map','0:v','-map','1:a','-c:v','copy','-af','loudnorm=I=-16:TP=-1.5:LRA=8','-ar','48000','-c:a','aac','-b:a','160k','-movflags','+faststart',name],input=track.tobytes(),check=True)
