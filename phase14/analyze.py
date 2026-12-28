import json,hashlib,statistics as st,math,collections,csv,sys
from pathlib import Path
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
for p,h in json.load(open('inputs.json')).items():
 if p.endswith(('.dll','.exe')) and not Path(p).exists():continue
 assert digest(p)==h,p
plan=json.load(open('plan.json'));w=json.load(open('windows.json'))
assert len(w)==64
auth=json.load(open('phase14.jsonl.auth.json'))
assert auth['noCert'] and auth['badCA'] and [x[2] for x in auth['testConnections']]==['ec','ml-dsa-44']*2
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
 l=lag[:100];offered=sum(v[1]//10*8*v[-1] for v in a['phases'])
 return dict(mode=x['mode'],alg=x['type'],wave=x['wave'],block=x['block'],cycle=k,position=x["position"],code=x["code"],group=x["curve"],out_bytes=st.mean(t[0] for t in x["traffic"]),in_bytes=st.mean(t[1] for t in x["traffic"]),bytes=st.mean(sum(t) for t in x["traffic"]),policy=p,late=sum(v>10 for v in l),ms=end-start,avg=area/(end-start),peak=peak,changes=len(trace)-1,p95=sorted(l)[94],over20=sum(v>20 for v in l),over50=sum(v>50 for v in l),first50=2*sum(v>10 for v in l[:50]),full=100*sum(v>10 for v in lag)/len(lag),scheduled=sum(max(y['recv'],y['ack'])-y['target']>10 for y in r[:100]),messages=len(r),planned=offered,sent=x['sent'],received=x['service']['bg'],slip=x['network']['maxSlip'])
assert not set(map(int,w)) & set(json.load(open('provenance.json'))['excluded'])
jobs=json.load(open('jobs.json'));assert jobs[8:]==plan
rs=[];warm=[];groups=collections.defaultdict(dict);total=0
for line in open('phase14.jsonl'):
 if not line.endswith('\n'):continue
 x=json.loads(line);c=x['code'];k=x['id']
 assert [x['size'],c,x['mode'],x['wave'],k,x['block'],x['position']]==jobs[total];total+=1
 assert x['type']==('ml-dsa-44' if c%4>=2 else 'ec')
 assert x['cap']==('predictive' if c>=4 else 2)
 assert x['curve']==['X25519','X25519MLKEM768'][c%2] and x['negotiated']==[x['curve']]*96
 assert len(x['traffic'])==96 and all(min(row)>0 for row in x['traffic'])
 r=parse(x)
 if not x['block']:warm.append(r);continue
 assert w[k]['order'][x['position']-1]==c
 assert c not in groups[k]
 groups[k][c]=r;rs.append(r)
print('Measured',len(rs),'warmups',len(warm),'complete windows',sum(len(g)==8 for g in groups.values()),'activations',len(rs)*96,'hybrid',96*sum(r['code']%2 for r in rs))
print({k:sum(r[k] for r in rs) for k in ['messages','planned','sent','received']},'discrepancies',sum(not r['planned']==r['sent']==r['received'] for r in rs))
if 'progress' in sys.argv:
 print(collections.Counter((r['wave'],r['mode']) for r in rs));sys.exit()
assert len(rs)==512 and len(warm)==8 and len(groups)==64
for m in ['broker','link']:
 for v in [1,2]:
  orders=[a['order'] for a in w.values() if a['source']==m and a['wave']==v]
  pos=collections.Counter(z for o in orders for z in enumerate(o));adj=collections.Counter(z for o in orders for z in zip(o,o[1:]))
  assert len(pos)==64 and set(pos.values())=={2} and len(adj)==56 and set(adj.values())=={2}
def write(name,rows):
 with open(name+'.csv','w',newline='') as f:
  o=csv.DictWriter(f,rows[0]);o.writeheader();o.writerows(rows)
write('trials',rs)
import numpy as np
rng=np.random.default_rng(140805)
metrics='ms late scheduled over50 over20 full p95 avg bytes'.split()
summary=[];out=[];primary=[];detail=[]
for m in ['broker','link']:
 gs=[g for k,g in groups.items() if w[k]['source']==m];assert len(gs)==32
 for c in range(8):
  vs=[g[c] for g in gs];r=vs[0]
  summary.append(dict(mode=m,policy=r['policy'],code=c,client=r['alg'],group=r['group'],n=32,**{k:st.mean(y[k] for y in vs)for k in metrics+['peak','in_bytes','out_bytes','slip']},late_count=sum(y['late']for y in vs)))
 ix=np.hstack([rng.choice(ids,(100000,len(ids))) for v in [1,2] if (ids:=[i for i,g in enumerate(gs) if g[0]['wave']==v])])
 X=np.array([[[g[c][k] for k in metrics]for c in range(8)]for g in gs],dtype=float)
 def compare(pol,name,D):
  row=dict(mode=m,policy=pol,contrast=name,n=len(D))
  for i,g in enumerate(gs):detail.append(dict(mode=m,policy=pol,contrast=name,cycle=g[0]['cycle'],wave=g[0]['wave'],**dict(zip(metrics,D[i]))))
  for j,k in enumerate(metrics):
   main=pol=='2' and name in ['signature','exchange','interaction'] and k in ['ms','late']
   boot=D[:,j][ix if main else ix[:10000]].mean(axis=1)
   lo,hi,l,h=np.quantile(boot,[.025,.975,.05/24,1-.05/24])
   row.update({k:D[:,j].mean(),k+'_lo':lo,k+'_hi':hi})
   if main:primary.append(dict(mode=m,contrast=name,endpoint=k,estimate=D[:,j].mean(),low95=lo,high95=hi,low_adj=l,high_adj=h,decision='higher' if l>0 else 'lower' if h<0 else 'uncertain'))
  out.append(row)
 for c,pol in [(0,'2'),(4,'predictive')]:
  a,b,d,e=[X[:,c+j]for j in range(4)]
  for name,D in [('signature',((d-a)+(e-b))/2),('exchange',((b-a)+(e-d))/2),('interaction',(e-d)-(b-a)),('hybrid_EC',b-a),('hybrid_ML',e-d),('combined_vs_classical',e-a),('ML_X',d-a),('ML_H',e-b)]:compare(pol,name,D)
 for j in range(4):compare('predictive_minus_2','ABCD'[j],X[:,j+4]-X[:,j])
assert len(primary)==12
write('summary',summary);write('contrasts',out);write('primary',primary);write('paired',detail)
for r in primary:print(r['mode'],r['contrast'],r['endpoint'],*[round(float(r[k]),3)for k in ['estimate','low_adj','high_adj']],r['decision'])
