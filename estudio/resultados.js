// Resultados de um canal por vez, só com números devolvidos pelo YouTube.
{
const COR='#614788',GRADE='#e5dfd1',NS='http://www.w3.org/2000/svg';
const num=(x,c=0)=>x==null?'–':x.toLocaleString('pt-BR',{minimumFractionDigits:c,maximumFractionDigits:c});
const dia=s=>s.slice(8,10)+'/'+s.slice(5,7);
const dica=el(document.body,'div');dica.id='dica';dica.hidden=true;
function s(pai,tag,at,texto){const e=document.createElementNS(NS,tag);for(const k in at)e.setAttribute(k,at[k]);if(texto!=null)e.textContent=texto;pai.append(e);return e}
function tabela(pai,cab,linhas){const t=el(el(pai,'div','','tabela'),'table'),h=el(el(t,'thead'),'tr');for(const c of cab)el(h,'th',c);const b=el(t,'tbody');for(const l of linhas){const tr=el(b,'tr');for(const c of l){const td=el(tr,'td');c instanceof Node?td.append(c):td.textContent=c}}return t}
function dados(pai,cab,linhas){const d=el(pai,'details','','dados');el(d,'summary','Ver tabela');tabela(d,cab,linhas)}
function escala(max){const p=10**Math.floor(Math.log10(max||1)),passo=[.2,.5,1,2,5].map(k=>k*p).find(k=>max/k<=4)||p;const t=[];for(let v=0;v<max+passo*.999;v+=passo)t.push(+v.toFixed(6));return t}
function base(pai,rotulo,marcas,casas){
 const W=Math.max(300,Math.round(pai.clientWidth||900)),H=230,m={e:48,d:14,t:26,b:26};
 const g=s(pai,'svg',{viewBox:`0 0 ${W} ${H}`,role:'img',tabindex:0,'aria-label':rotulo}),topo=marcas.at(-1);
 const y=v=>H-m.b-(H-m.t-m.b)*v/topo;
 for(const v of marcas){s(g,'line',{x1:m.e,x2:W-m.d,y1:y(v),y2:y(v),stroke:GRADE});s(g,'text',{x:m.e-8,y:y(v)+4,'text-anchor':'end'},num(v,casas))}
 return{g,W,H,m,y}}
// Mouse, toque e setas do teclado escolhem o ponto mais próximo.
function leitura(c,n,x,texto,marcar){
 let i=n-1;
 const mostrar=k=>{i=Math.max(0,Math.min(n-1,k));marcar(i);dica.textContent=texto(i);dica.hidden=false;const r=c.g.getBoundingClientRect(),px=r.left+x(i)*r.width/c.W;
  dica.style.left=Math.max(8,Math.min(px+12,innerWidth-dica.offsetWidth-8))+'px';dica.style.top=Math.max(8,r.top)+'px'};
 const sair=()=>{dica.hidden=true;marcar(-1)};
 c.g.onpointermove=e=>{const r=c.g.getBoundingClientRect(),p=(e.clientX-r.left)*c.W/r.width;let m=0;for(let k=1;k<n;k++)if(Math.abs(x(k)-p)<Math.abs(x(m)-p))m=k;mostrar(m)};
 c.g.onpointerleave=sair;c.g.onblur=sair;c.g.onkeydown=e=>{const d={ArrowLeft:-1,ArrowRight:1}[e.key];if(d){e.preventDefault();mostrar(i+d)}else if(e.key==='Escape')sair()}}
function porDia(pai,c){
 const t0=Date.parse(c.inicio),n=Math.round((Date.parse(c.fim)-t0)/864e5)+1,porData=Object.fromEntries(c.dias.map(d=>[d.day,d]));
 const datas=[...Array(n)].map((_,k)=>new Date(t0+k*864e5).toISOString().slice(0,10)),v=d=>porData[d]?.engagedViews;
 const max=Math.max(1,...c.dias.map(d=>d.engagedViews)),marcas=max<4?[...Array(max+1).keys()]:escala(max),b=base(pai,'Visualizações engajadas por dia',marcas,0);
 const passo=(b.W-b.m.e-b.m.d)/n,larg=Math.max(2,Math.min(24,passo-2)),x=k=>b.m.e+passo*(k+.5),barras=datas.map((d,k)=>{
  const q=v(d);if(!q)return null;const y=b.y(q),h=b.y(0)-y,r=Math.min(4,h,larg/2),a=x(k)-larg/2;
  return s(b.g,'path',{fill:COR,d:`M${a},${y+h}V${y+r}Q${a},${y} ${a+r},${y}H${a+larg-r}Q${a+larg},${y} ${a+larg},${y+r}V${y+h}Z`})});
 const cada=Math.ceil(n/(b.W/75));datas.forEach((d,k)=>{if((n-1-k)%cada===0)s(b.g,'text',{x:x(k),y:b.H-6,'text-anchor':'middle'},dia(d))});
 leitura(b,n,x,k=>dia(datas[k])+'\n'+(porData[datas[k]]?num(v(datas[k]))+' engajadas\n'+num(porData[datas[k]].views)+' visualizações':'sem dados'),k=>barras.forEach((e,j)=>e?.setAttribute('opacity',k<0||k===j?1:.45)));
 dados(pai,['Dia','Engajadas','Visualizações','Inscritos ganhos'],c.dias.map(d=>[dia(d.day),num(d.engagedViews),num(d.views),num(d.subscribersGained)]).reverse())}
function retencao(pai,v){
 const pts=v.retencao,seg=p=>p[0]*v.duracao_s,b=base(pai,'Retenção de '+v.titulo,escala(Math.max(1,...pts.map(p=>p[1]))),1);
 const X=t=>b.m.e+(b.W-b.m.e-b.m.d)*t/v.duracao_s,passo=[1,2,5,10,15,30,60,120,300].find(p=>v.duracao_s/p<=b.W/70)||600;
 for(let t=0;t<=v.duracao_s;t+=passo)s(b.g,'text',{x:X(t),y:b.H-6,'text-anchor':'middle'},t+' s');
 const marcas=[[3,'3 s'],[v.like_s,'like'],[v.fim_s,'convite final']].filter(m=>m[0]!=null&&m[0]<=v.duracao_s);
 for(const [t,nome] of marcas){s(b.g,'line',{x1:X(t),x2:X(t),y1:b.m.t-6,y2:b.y(0),stroke:'#615576','stroke-width':1.5,'stroke-dasharray':'6 4'});s(b.g,'text',{x:Math.min(X(t),b.W-40),y:b.m.t-12,'text-anchor':'middle'},nome)}
 s(b.g,'polyline',{points:pts.map(p=>X(seg(p))+','+b.y(p[1])).join(' '),fill:'none',stroke:COR,'stroke-width':2,'stroke-linejoin':'round','stroke-linecap':'round'});
 const ponto=s(b.g,'circle',{r:5,fill:COR,stroke:'#fff','stroke-width':2,visibility:'hidden'});
 leitura(b,pts.length,k=>X(seg(pts[k])),k=>num(seg(pts[k]),1)+' s\n'+num(pts[k][1],2)+' de retenção',k=>{if(k<0)return ponto.setAttribute('visibility','hidden');ponto.setAttribute('cx',X(seg(pts[k])));ponto.setAttribute('cy',b.y(pts[k][1]));ponto.setAttribute('visibility','visible')});
 dados(pai,['Momento','Retenção'],pts.map(p=>[num(seg(p),1)+' s',num(p[1],2)]))}

const caixa=$('#resultados'),corpo=$('#resultados div');let lang='pt';
async function abrir(r){
 r=r||await api('/canais/'+lang);corpo.replaceChildren();
 const abas=el(corpo,'div','','row abas');abas.style.marginTop='16px';
 for(const [l,n] of [['pt','GatoDrama'],['en','KittyDrama']]){const b=el(abas,'button',n);b.setAttribute('aria-pressed',l===lang);b.onclick=run(async()=>{lang=l;await abrir()})}
 if(!r.conectado){el(corpo,'p',r.canal+' ainda não está conectado. Siga a configuração em docs/integracao-youtube.md e execute: python -m estudio youtube conectar '+lang+' CAMINHO_DO_JSON');return}
 const acoes=el(corpo,'div','','row');acoes.style.marginTop='12px';
 const at=el(acoes,'button','Atualizar métricas');at.onclick=run(async()=>{at.disabled=true;at.textContent='Atualizando…';try{await abrir(await api('/canais/'+lang+'/coletar',{}))}catch(e){await abrir();throw e}});
 const c=r.coleta;if(!c){el(corpo,'p','Ainda não há métricas. Clique em Atualizar métricas.');return}
 const cp=el(acoes,'button','Copiar relatório para o ChatGPT');cp.onclick=run(async()=>{await navigator.clipboard.writeText(await api('/canais/'+lang+'/relatorio'));cp.textContent='Copiado! Cole no ChatGPT'});
 el(corpo,'p','Fonte: YouTube Analytics. De '+dia(c.inicio)+' a '+dia(c.fim)+', coletado em '+new Date(c.em*1000).toLocaleString('pt-BR',{dateStyle:'short',timeStyle:'short'})+'. Os últimos 2 a 3 dias ainda podem mudar.','fonte');
 const k=el(corpo,'div','','kpis');for(const t of c.totais){const d=el(k,'div');el(d,'span',t.nome);el(d,'b',num(t.agora));el(d,'span','período anterior: '+num(t.antes))}
 el(corpo,'h3','Visualizações engajadas por dia');if(c.dias.length)porDia(el(corpo,'div'),c);else el(corpo,'p','Sem dados por dia neste período.');
 el(corpo,'h3','De onde vieram');tabela(corpo,['Origem','Engajadas','Visualizações'],c.trafego.map(t=>[t.origem,num(t.engajadas),num(t.views)]));
 el(corpo,'h3','Vídeos, do mais novo ao mais antigo');
 const ret=document.createElement('div');
 tabela(corpo,['Vídeo','Publicado','Engajadas','% média assistida','Aos 3 s','Mais saídas','Likes','Inscritos','Retenção'],c.videos.filter(v=>v.privacidade==='public').map(v=>{const m=v.metricas||{};let b='–';
  if(v.retencao.length){b=document.createElement('button');b.textContent='Ver';b.ariaLabel='Ver retenção de '+v.titulo;b.onclick=()=>{ret.replaceChildren();el(ret,'h3','Retenção: '+v.titulo);el(ret,'p','1,0 = o trecho foi assistido tantas vezes quanto o vídeo foi visto. Repetições podem passar de 1.'+(v.episodio?'':' Este vídeo não está ligado a um episódio do estúdio, por isso o momento do like não aparece.'),'fonte');const g=el(ret,'div');retencao(g,v);ret.scrollIntoView({behavior:'smooth',block:'center'})}}
  return[v.titulo,dia(v.publicado),num(m.engagedViews),num(m.averageViewPercentage,1),v.aos_3s,v.saida,num(m.likes),num(m.subscribersGained),b]}));
 corpo.append(ret)}
caixa.ontoggle=()=>{if(caixa.open&&!corpo.children.length)run(()=>abrir())()};
}
