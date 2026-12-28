"""Independent cross-check of recorded occupancy distributions, endpoints and paired contrasts."""
import json,csv,math,statistics,collections
from pathlib import Path
if not __debug__:raise SystemExit('Enable Python assertions')
def csvrows(name):
    with open(name+'.csv',newline='') as f:return list(csv.DictReader(f))
def check(x,y):
    assert math.isclose(float(x),float(y),rel_tol=1e-8,abs_tol=1e-8),(x,y)
g={}
for line in open('phase15.jsonl'):
    x=json.loads(line)
    if not x['block']:continue
    k=(x['mode'],x['type'],x['id'])
    c={'random':'R','predictive':'P',0:'Z'}[x['cap']]
    t=x['times'];r=x['rows'][:100]
    assert len(r)==100
    val=dict(late=sum(max(a['recv'],a['ack'])>a['start']+10 for a in r),
             scheduled=sum(max(a['recv'],a['ack'])>a['target']+10 for a in r),
             subscriber=sum(a['recv']>a['start']+10 for a in r),
             over50=sum(max(a['recv'],a['ack'])>a['start']+50 for a in r))
    if t:
        limits=collections.Counter(round(z[1])for z in x['grid'])
        assert limits=={1:22,2:12,3:4,4:2}
        bounds=sorted(set(v for row in t for v in row[1:]))
        elapsed=bounds[-1]-bounds[0]
        h=[0.0]*5
        for lo,hi in zip(bounds,bounds[1:]):
            n=sum(s<=lo<e for _,s,e in t)
            h[n]+=(hi-lo)/elapsed
        check(sum(h),1)
        val.update(ms=elapsed,avg=sum(e-s for _,s,e in t)/elapsed,peak=max(i for i,v in enumerate(h)if v),**{'h'+str(j):a for j,a in enumerate(h)})
    else:assert c=='Z'
    assert c not in g.setdefault(k,{})
    g[k][c]=val
assert len(g)==144 and all(len(a)==3 for a in g.values())
tr=csvrows('trials')
assert len(tr)==432
for row in tr:
    raw=g[row['mode'],row['alg'],row['cycle']][row['policy']]
    for name,val in raw.items():check(row[name],val)
totals=collections.Counter()
for (m,alg,k),q in g.items():
    p,u=q['P'],q['R']
    diff=sum(abs(p['h'+str(i)]-u['h'+str(i)])for i in range(5))
    if p['peak']==u['peak'] and abs(p['avg']-u['avg'])<=.05 and diff<=.10:
        totals[m,alg]+=1
for row in csvrows('matching'):
    assert totals[row['mode'],row['alg']]==int(row['strict'])
for row in csvrows('primary'):
    d=[q['P'][row['endpoint']]-q['R'][row['endpoint']] for (m,alg,k),q in g.items() if m==row['mode'] and alg==row['alg']]
    assert len(d)==36
    check(statistics.mean(d),row['estimate'])
print('Independent audit verified 432 scored trials, 144 triples, strict matching and 8 primary point estimates.')
