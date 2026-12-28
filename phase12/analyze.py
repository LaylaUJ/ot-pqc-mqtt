import json,hashlib,statistics as st,math,collections,csv,sys
from pathlib import Path
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
for p,h in json.load(open('inputs.json')).items():
 if p.endswith(('.dll','.exe')) and not Path(p).exists():continue
 assert digest(p)==h,p
plan=json.load(open('plan.json'));w=json.load(open('windows.json'))
assert len(w)==48
auth=json.load(open('phase12.jsonl.auth.json'))
assert auth['noCert'] and auth['badCA'] and [x[-1] for x in auth['testConnections']]==['ec','ml-dsa-44']
def parse(x):
 ts=x['times'];t=x['t'];r=x['rows'];k=x['id'];a=w[k];p=str(x['cap'])
 assert x['broker']=='Mosquitto 2.1.4' and x['verified']==x['size']==96
 assert sorted(i for i,s,e in ts)==list(range(96)) and all(e>s for i,s,e in ts)
 assert 100<=len(r)<=320
 assert (a['source'],a['wave'])==(x['mode'],x['wave'])
 assert len(x['plan']['phases'])==len(a['phases'])
 for z,(u,n,*vals) in zip(x['plan']['phases'],a['phases']):
  assert abs(z['from']-t-u)<.001 and abs(z['to']-z['from']-n)<.001
  assert [z[l] for l in ('mbps','oneway','connectCost','pubCost','burst')]==vals
 assert all(abs(y['target']-t-10*i)<.001 and min(y['recv'],y['ack'])>=y['start'] for i,y in enumerate(r))
 lag=[max(y['recv'],y['ack'])-y['start'] for y in r]
 assert all(abs(lag[i]-v)<1e-4 for _,i,v in x['feedback'])
 start=min(s for i,s,e in ts);end=max(e for i,s,e in ts)
 assert end<r[-1]['start']-t
 trace=x['trace'];occ=peak=0;area=0;last=start
 for u,d in sorted([(s,1) for i,s,e in ts]+[(e,-1) for i,s,e in ts]):
  area+=occ*(u-last);last=u;occ+=d;peak=max(peak,occ)
  if d>0:assert occ<=next(z[1] for z in reversed(trace) if z[0]<=u)
 assert occ==0 and abs(area-sum(e-s for i,s,e in ts))<.01 and peak<=(2 if p=='2' else 4)
 if p in ('1','2'):assert peak==int(p)
 if p=='random':
  assert peak<=2
  for u,lim,err,left in trace:
   actual=sum(max(0,min(e,u)-s) for i,s,e in ts)-x['target']*(u-trace[0][0])+trace[0][2]
   assert abs(err-actual)<.02
   seed=x['randomSeed11']*pow(16807,97-left,2147483647)%2147483647
   raw=2 if seed/2147483647<x['target']-1 else 1
   band=1 if left<=12 else 12
   assert lim==(1 if err>band else 2 if err< -band else raw)
 l=lag[:100];offered=sum(v[1]//10*8*v[-1] for v in a['phases'])
 return dict(mode=x['mode'],alg=x['type'],wave=x['wave'],block=x['block'],cycle=k,position=x["position"],target=x["target"],seed=x["randomSeed11"],policy=p,late=sum(v>10 for v in l),ms=end-start,avg=area/(end-start),peak=peak,changes=len(trace)-1,p95=sorted(l)[94],over20=sum(v>20 for v in l),over50=sum(v>50 for v in l),first50=2*sum(v>10 for v in l[:50]),full=100*sum(v>10 for v in lag)/len(lag),scheduled=sum(max(y['recv'],y['ack'])-y['target']>10 for y in r[:100]),messages=len(r),planned=offered,sent=x['sent'],received=x['service']['bg'],slip=x['network']['maxSlip'])
allruns=[parse(json.loads(l)) for l in open('phase12.jsonl') if l.endswith('\n')]
import base64
old=json.load(open('source.json'))
for k,a in w.items():
 assert base64.b64decode(a['payload'])==base64.b64decode(old[k]['payload'])[180*24:]
 assert not any(a['phases']==v['phases'] for v in old.values())
groups=collections.defaultdict(list)
rs=[];cal=[]
for r in allruns:
 if not r['block']:continue
 k=r['cycle'];a=w[k];alg=r['alg'];seq=a['orders'][alg];pos=r['position']-1
 g=groups[r['mode'],alg,k]
 assert pos==len(g) and r['policy']==dict(C='calibration',P='predictive',R='random')[('C'+seq)[pos]]
 r.update(sequence=seq,period=pos,order=('cal' if not pos else seq[2*((pos-1)//2):2*((pos-1)//2)+2]))
 if r['policy']=='random':
  assert abs(r['target']-min(2,max(1,g[0]['avg'])))<1e-6
  assert r['seed']==a['seeds'][alg][(pos-1)//2]
 g.append(r)
 (cal if pos==0 else rs).append(r)
metrics='late ms avg p95 over20 over50 first50 full scheduled'.split()
pairs=[]
for (m,a,k),g in groups.items():
 for i in [1,3]:
  if len(g)<i+2:continue
  p,b=sorted(g[i:i+2],key=lambda r:r['policy'])
  assert p['policy']=='predictive' and b['policy']=='random'
  pairs.append(dict(mode=m,alg=a,cycle=k,wave=p['wave'],sequence=p['sequence'],order=p['order'],calibration=g[0]['avg'],pavg=p['avg'],ravg=b['avg'],gap=abs(p['avg']-b['avg']),slip=max(p['slip'],b['slip']),**{j:p[j]-b[j] for j in metrics}))
print('scored',len(rs),'cal',len(cal),'warmup',len(allruns)-len(rs)-len(cal),'activations',len(rs)*96)
print({k:sum(x[k] for x in rs) for k in ['messages','planned','sent','received']},'discrepancies',sum(not x['planned']==x['sent']==x['received'] for x in rs))
if pairs:print('pairs',len(pairs),'matched',sum(x['gap']<=.15 for x in pairs),'strict',sum(x['gap']<=.05 for x in pairs),'gap',round(st.mean(x['gap'] for x in pairs),4),'max',round(max(x['gap'] for x in pairs),4))
if 'progress' in sys.argv:
 for m,a in sorted({(r['mode'],r['alg']) for r in pairs}):
  l=[r for r in pairs if (r['mode'],r['alg'])==(m,a)]
  print(m,a,len(l),[round(st.mean(r[k] for r in l),3) for k in ['late','ms','avg']])
 sys.exit()
assert (len(rs),len(cal),len(allruns),len(groups),len(pairs))==(384,96,488,96,192)
for size,a,caps,m,wave,keys in plan:
 assert collections.Counter(w[k]['orders'][a] for k in keys)=={'PRRP':6,'RPPR':6}
 for i,k in enumerate(keys,1):
  g=groups[m,a,k]
  assert len(g)==5 and all((r['wave'],r['block'])==(wave,i) for r in g)
def write(name,rows):
 with open(name+'.csv','w',newline='') as f:
  o=csv.DictWriter(f,rows[0]);o.writeheader();o.writerows(rows)
write('trials',rs);write('calibration',cal);write('pairs',pairs)
import numpy as np
rng=np.random.default_rng(120760)
sums=[];out=[];windows=[]
for m in ['broker','link']:
 for a in ['ec','ml-dsa-44']:
  for p in ['predictive','random']:
   v=[r for r in rs if (r['mode'],r['alg'],r['policy'])==(m,a,p)]
   assert len(v)==48
   sums.append(dict(mode=m,alg=a,policy=p,n=len(v),**{k:st.mean(r[k] for r in v) for k in metrics+['slip','peak','changes']},late_count=sum(r['late'] for r in v)))
  data=[]
  for k in w:
   v={r['order']:r for r in pairs if (r['mode'],r['alg'],r['cycle'])==(m,a,k)}
   if not v:continue
   p,b=v['PR'],v['RP']
   row=dict(mode=m,alg=a,cycle=k,wave=p['wave'],sequence=p['sequence'],maxgap=max(p['gap'],b['gap']),slip=max(p['slip'],b['slip']),**{k:(p[k]+b[k])/2 for k in metrics})
   windows.append(row);data.append((row,p,b))
  assert len(data)==24
  for sub in ['all','PR','RP','order_difference','first_pair','matched','strict','mean_match','slip5','wave1','wave2','PRRP','RPPR']:
   z=[]
   for r,p,b in data:
    if sub in ['matched','strict'] and r['maxgap']>(.15 if sub=='matched' else .05):continue
    if sub=='mean_match' and abs(r['avg'])>.05:continue
    if sub=='slip5' and r['slip']>5:continue
    if sub.startswith('wave') and sub!='wave'+str(r['wave']):continue
    if sub in ('PRRP','RPPR') and sub!=r['sequence']:continue
    vals=[p[k]-b[k] if sub=='order_difference' else (p if r['sequence']=='PRRP' else b)[k] if sub=='first_pair' else {'PR':p,'RP':b}.get(sub,r)[k] for k in metrics]
    z.append(((r['wave'],r['sequence']),vals))
   if not z:continue
   x=np.array([t[1] for t in z]);ix=np.hstack([rng.choice(ids,(10000,len(ids))) for u in sorted(set(t[0] for t in z)) if (ids:=[i for i,t in enumerate(z) if t[0]==u])])
   lo,hi=np.quantile(x[ix].mean(axis=1),[.025,.975],axis=0)
   row=dict(mode=m,alg=a,subset=sub,n=len(x),joint=int(max(hi[:2])<0),abs_gap=np.abs(x[:,2]).mean())
   for j,k in enumerate(metrics):row.update({k:x[:,j].mean(),k+'_lo':lo[j],k+'_hi':hi[j]})
   out.append(row)
   if sub in ['all','matched','order_difference']:print(m,a,sub,len(z),*[round(float(row[k+e]),2) for k in ['late','ms'] for e in ['','_lo','_hi']])
write('summary',sums);write('contrasts',out);write('windows',windows)
