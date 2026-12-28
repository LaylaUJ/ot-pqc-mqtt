import json,hashlib,statistics as st,math,collections,csv,sys
from pathlib import Path
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
for p,h in json.load(open('inputs.json')).items():
 if p.endswith(('.dll','.exe')) and not Path(p).exists():continue
 assert digest(p)==h,p
plan=json.load(open('plan.json'));w=json.load(open('windows.json'))
assert len(w)==80
auth=json.load(open('phase13.jsonl.auth.json'))
assert auth['noCert'] and auth['badCA'] and [x[-1] for x in auth['testConnections']]==['ec','ml-dsa-44']
def parse(x):
 ts=x['times'];t=x['t'];r=x['rows'];k=x['id'];a=w[k];p=str(x['cap'])
 assert x['broker']=='Mosquitto 2.1.4' and x['verified']==x['size']==96
 assert sorted(i for i,s,e in ts)==list(range(96)) and all(e>s for i,s,e in ts)
 assert 100<=len(r)<=500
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
assert not set(map(int,w)) & set(json.load(open('provenance.json'))['excluded'])
codes=dict(P='predictive',T='reactive',R='random',C='calibration',**{'1':'1','2':'2'})
groups=collections.defaultdict(dict);rs=[];cal=[];warm=[]
for line in open('phase13.jsonl'):
 if not line.endswith('\n'):continue
 r=parse(json.loads(line))
 if not r['block']:warm.append(r);continue
 k=r['cycle'];a=r['alg'];m=r['mode'];g=groups[m,a,k];seq=w[k]['orders'][a]
 i=r['position']-1
 assert i==len(g) and r['policy']==codes[('C'+seq)[i]]
 if r['policy']=='random':
  assert abs(r['target']-min(2,max(1,g['calibration']['avg'])))<1e-6 and r['seed']==w[k]['seeds'][a]
 r.update(period=i,sequence=seq)
 g[r['policy']]=r
 (rs if i else cal).append(r)
print('scored',len(rs),'calibrations',len(cal),'warm-ups',len(warm),'complete blocks',sum(len(g)==6 for g in groups.values()),'activations',96*len(rs))
print({k:sum(r[k] for r in rs) for k in ['messages','planned','sent','received']},'unequal',sum(not r['planned']==r['sent']==r['received'] for r in rs))
if 'progress' in sys.argv:
 print(collections.Counter((r['wave'],r['mode'],r['alg']) for r in rs))
 sys.exit()
assert len(rs)==800 and len(warm)==8 and len(cal)==160
for size,a,caps,m,wave,keys in plan:
 counts=collections.Counter();adj=collections.Counter()
 for i,k in enumerate(keys,1):
  g=groups[m,a,k]
  assert set(g)==set(codes.values()) and all((v['wave'],v['block'])==(wave,i) for v in g.values())
  seq=w[k]['orders'][a];counts.update(enumerate(seq));adj.update(zip(seq,seq[1:]))
 assert len(counts)==25 and set(counts.values())=={4}
 assert len(adj)==20 and set(adj.values())=={4}
def write(name,rows):
 with open(name+'.csv','w',newline='') as f:
  o=csv.DictWriter(f,rows[0]);o.writeheader();o.writerows(rows)
write('trials',rs);write('calibration',cal)
import numpy as np
metrics='late scheduled over50 ms avg over20 p95 full first50'.split()
rng=np.random.default_rng(130517);aux=np.random.default_rng(111398)
summary=[];pairs=[];contrasts=[];primary=[]
for m in ['broker','link']:
 for a in ['ec','ml-dsa-44']:
  gs=[g for (u,v,k),g in groups.items() if (u,v)==(m,a)]
  assert len(gs)==40
  for pol in ['predictive','random','reactive','1','2']:
   vs=[g[pol] for g in gs]
   summary.append(dict(mode=m,alg=a,policy=pol,n=len(vs),**{k:st.mean(r[k] for r in vs) for k in metrics+['peak','changes','slip','period']},**{k+'_count':sum(r[k] for r in vs) for k in ['late','scheduled','over50']}))
   if pol=='predictive':continue
   ds=[]
   for g in gs:
    p,b=g['predictive'],g[pol]
    d=dict(mode=m,alg=a,comparator=pol,wave=p['wave'],cycle=p['cycle'],sequence=p['sequence'],Pfirst=int(p['period']<b['period']),gap=abs(p['avg']-b['avg']),slip=max(p['slip'],b['slip']),**{k:p[k]-b[k] for k in metrics})
    ds.append(d);pairs.append(d)
   subs={'all':ds}
   if pol=='random':
    for tag,test in [('matched',lambda d:d['gap']<=.15),('strict',lambda d:d['gap']<=.05),('Pfirst',lambda d:d['Pfirst']),('Rfirst',lambda d:not d['Pfirst']),('slip5',lambda d:d['slip']<=5),('wave1',lambda d:d['wave']==1),('wave2',lambda d:d['wave']==2)]:
     subs[tag]=[d for d in ds if test(d)]
   for tag,z in subs.items():
    if not z:continue
    main=tag=='all' and pol=='random'
    gen,draws=(rng,100000) if main else (aux,10000)
    ix=np.hstack([gen.choice(ids,(draws,len(ids))) for wave in [1,2] if (ids:=[i for i,d in enumerate(z) if d['wave']==wave])])
    row=dict(mode=m,alg=a,comparator=pol,subset=tag,n=len(z),mean_gap=st.mean(d['gap'] for d in z),max_gap=max(d['gap'] for d in z))
    for k in metrics:
     x=np.array([d[k] for d in z],dtype=float)
     boot=x[ix].mean(axis=1)
     lo,hi,l,h=np.quantile(boot,[.025,.975,.05/32,1-.05/32])
     row.update({k:x.mean(),k+'_lo':lo,k+'_hi':hi})
     if main and k in metrics[:4]:
      primary.append(dict(mode=m,alg=a,endpoint=k,n=len(z),estimate=x.mean(),low95=lo,high95=hi,low_adj=l,high_adj=h,decision='lower' if h<0 else 'higher' if l>0 else 'uncertain'))
    contrasts.append(row)
assert len(primary)==16
write('summary',summary);write('pairs',pairs);write('contrasts',contrasts);write('confirmatory',primary)
for d in primary:print(d['mode'],d['alg'],d['endpoint'],*[round(float(d[k]),3) for k in ['estimate','low_adj','high_adj']],d['decision'])
