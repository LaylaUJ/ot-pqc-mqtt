import json,collections,csv,statistics,math
def read(f):return list(csv.DictReader(open(f+'.csv')))
g=collections.defaultdict(dict)
for l in open('phase14.jsonl'):
 x=json.loads(l)
 if x['block']==0:continue
 t=x['times'];rows=x['rows'][:100]
 assert len(t)==96 and len(rows)==100
 y=[max(e for _,s,e in t)-min(s for _,s,e in t)]
 for start,cut in [('start',10),('target',10),('start',50),('start',20)]:y.append(sum((z['recv']>z[start]+cut or z['ack']>z[start]+cut) for z in rows))
 y.append(sum(u+d for u,d in x['traffic'])/96)
 g[x['mode'],x['id']][x['code']]=y
assert len(g)==64 and all(len(z)==8 for z in g.values())
for r in read('summary'):
 v=[d[int(r['code'])] for (m,k),d in g.items() if m==r['mode']]
 for j,f in enumerate(['ms','late','scheduled','over50','over20','bytes']):
  assert abs(statistics.mean(y[j] for y in v)-float(r[f]))<1e-6
for r in read('primary'):
 j=0 if r['endpoint']=='ms' else 1
 v=[]
 for (m,k),d in g.items():
  if m!=r['mode']:continue
  a,b,c,e=[d[u][j] for u in range(4)]
  v.append(dict(signature=(e+c-a-b)/2,exchange=(e+b-c-a)/2,interaction=e+a-b-c)[r['contrast']])
 assert len(v)==32 and abs(statistics.mean(v)-float(r['estimate']))<1e-6
 assert float(r['low_adj'])<=float(r['low95'])<=float(r['high95'])<=float(r['high_adj'])
print('Independent raw log audit reproduced 16 policy rows and 12 factorial estimates')
