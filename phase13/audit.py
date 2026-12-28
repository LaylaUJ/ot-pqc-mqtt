import json,csv,collections,statistics,math
def read(x):return list(csv.DictReader(open(x+'.csv')))
groups=collections.defaultdict(dict)
for l in open('phase13.jsonl'):
 x=json.loads(l)
 if not x['block'] or x['cap']=='calibration':continue
 rows=x['rows'][:100]
 assert len(rows)==100
 t=x['times']
 counts=[sum((z['recv']>z[f]+cut or z['ack']>z[f]+cut) for z in rows) for f,cut in [('start',10),('target',10),('start',50)]]
 counts.append(max(e for _,s,e in t)-min(s for _,s,e in t))
 groups[x['mode'],x['type'],x['id']][str(x['cap'])]=counts
assert len(groups)==160
for r in read('confirmatory'):
 ix=['late','scheduled','over50','ms'].index(r['endpoint'])
 v=[z['predictive'][ix]-z['random'][ix] for (m,a,k),z in groups.items() if (m,a)==(r['mode'],r['alg'])]
 assert len(v)==40 and abs(statistics.mean(v)-float(r['estimate']))<1e-8
 assert float(r['low_adj'])<=float(r['low95'])<=float(r['high95'])<=float(r['high_adj'])
for r in read('summary'):
 for j,field in enumerate(['late','scheduled','over50','ms']):
  v=[z[r['policy']][j] for (m,a,k),z in groups.items() if (m,a)==(r['mode'],r['alg'])]
  assert len(v)==40 and abs(statistics.mean(v)-float(r[field]))<1e-8
print('Raw outcomes reproduced for all policy rows and primary contrasts')
