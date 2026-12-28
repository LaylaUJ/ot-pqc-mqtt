"""Paired analysis of the controlled cap-budget study. Requires assertions and NumPy."""
import json, hashlib, collections, csv, sys
from pathlib import Path
import numpy as np
if not __debug__: raise SystemExit('Enable assertions')
def load(p):
    return json.loads(Path(p).read_text())
def save(name,rows):
    with open(name+'.csv','w',newline='') as f:
        w=csv.DictWriter(f,list(rows[0]));w.writeheader();w.writerows(rows)
for p,h in load('inputs.json').items():
    if p.endswith(('.dll','.exe')) and not Path(p).exists():continue
    assert hashlib.sha256(Path(p).read_bytes()).hexdigest()==h,p
w=load('windows.json')
assert len(w)==72 and len(set(load('excluded.json')))==288
assert not set(map(int,w)).intersection(load('excluded.json'))
auth=load('phase15.jsonl.auth.json')
assert auth['noCert'] and auth['badCA'] and [x[-1] for x in auth['testConnections']]==['ec','ml-dsa-44']
def trial(x):
    cap=x['cap']; k=x['id']; t=x['t']; a=w[k]
    assert x['size']==96 and x['broker']=='Mosquitto 2.1.4'
    assert (x['mode'],x['wave'])==(a['source'],a['wave'])
    assert len(x['plan']['phases'])==len(a['phases'])
    for z,(u,n,*vals) in zip(x['plan']['phases'],a['phases']):
        assert abs(z['from']-t-u)<.001 and abs(z['to']-z['from']-n)<.001
        assert [z[l] for l in ('mbps','oneway','connectCost','pubCost','burst')]==vals
    assert x['sent']==sum(b[1]//10*b[-1]*8 for b in a['phases'])
    r=x['rows'];assert 100<=len(r)<=500
    assert all(abs(y['target']-t-10*i)<.001 and min(y['recv'],y['ack'])>=y['start'] for i,y in enumerate(r))
    target,start,recv,ack=np.array([[q[j] for j in ('target','start','recv','ack')] for q in r[:100]]).T
    end=np.maximum(recv,ack); lag=end-start
    name={'predictive':'P','random':'R',0:'Z',2:'W'}[cap]
    out=dict(mode=x['mode'],alg=x['type'],wave=x['wave'],cycle=k,position=x['position'],policy=name,
             late=int(sum(lag>10)),subscriber=int(sum(recv-start>10)),scheduled=int(sum(end-target>10)),
             over50=int(sum(lag>50)),messages=len(r),sent=x['sent'],received=x['service']['bg'],slip=x['network']['maxSlip'])
    times=x['times']; assert len(times)==x['verified']==(96 if cap else 0)
    if cap:
        assert sorted(i for i,s,e in times)==list(range(96)) and all(e>s for i,s,e in times)
        b=min(s for i,s,e in times);f=max(e for i,s,e in times)
        last=b;hist=np.zeros(5);occ=peak=0
        for v,d in sorted([(s,1) for i,s,e in times]+[(e,-1)for i,s,e in times]):
            hist[occ]+=v-last;last=v;occ+=d;peak=max(peak,occ)
            assert 0<=occ<=4
        hist/=f-b
        avg=float(hist@np.arange(5))
        assert not occ and abs(avg*(f-b)-sum(e-s for i,s,e in times))<.001
        if name=='W':return out
        grid=x['grid'];o=grid[0][0]
        assert grid[0][1]==4 and collections.Counter(q[1] for q in grid)=={1:22,2:12,3:4,4:2}
        assert all(abs(d-o-i*20)<1e-6 and u>=d for i,(d,l,u,m) in enumerate(grid))
        if name=='R':assert x['randomSeed11']==a['seeds'][x['type']]
        final=max(s for _,s,e in times)
        # A decision after the last launch is only a bookkeeping record.
        delays=[u-d for d,l,u,m in grid if u<=final]
        out.update(ms=f-b,avg=avg,peak=peak,last_launch=final-o,dispatch_max=max(delays),slots_used=len(delays),
                   final_cap_delay=max(0,final-o-800),**{'h'+str(j):v for j,v in enumerate(hist)})
    else:
        out.update(ms='',avg='',peak='',last_launch='',dispatch_max='',slots_used='',final_cap_delay='',**{'h'+str(j):'' for j in range(5)})
    return out
jobs=load('plan.json');seed=150103;expected=[]
for wave in (1,2):
    order=[j for j in jobs if j[4]==wave]
    for i in range(len(order)-1,0,-1):
        seed=seed*16807%2147483647;j=seed%(i+1)
        order[i],order[j]=order[j],order[i]
    for _,alg,_,mode,_,ids in order:
        orders=[w[k]['orders'][alg]for k in ids]
        assert len(set(orders))==6 and all(orders.count(s)==3 for s in orders)
        expected.append((ids[0],alg,'W',0))
        for k,s in zip(ids,orders):
            expected.extend((k,alg,u,j+1)for j,u in enumerate(s))
rows=[]
for n,line in enumerate(open('phase15.jsonl')):
    x=json.loads(line);a=trial(x)
    assert (a['cycle'],a['alg'],a['policy'],a['position'])==expected[n]
    if a['policy']!='W':rows.append(a)
if '--check' in sys.argv:
    print('Verified records',n+1,'of',len(expected));sys.exit()
assert n+1==len(expected)==440 and len(rows)==432
save('trials',rows)
by=collections.defaultdict(dict)
for a in rows:by[a['mode'],a['alg'],a['wave'],a['cycle']][a['policy']]=a
pairs=[]
for (m,s,v,k),q in by.items():
    p,r,z=[q[t] for t in 'PRZ']
    gap=abs(p['avg']-r['avg']);tv=sum(abs(p['h'+str(i)]-r['h'+str(i)])for i in range(5))/2
    b=dict(mode=m,alg=s,wave=v,cycle=k,peak_equal=int(p['peak']==r['peak']),gap=gap,tv=tv,
           strict=int(p['peak']==r['peak'] and gap<=.05 and tv<=.05))
    for key in ('late','ms','subscriber','scheduled','over50','avg'):
        b[key]=p[key]-r[key]
    for name,y in [('P',p),('R',r)]:
        b[name+'_minus_Z']=y['late']-z['late']
    pairs.append(b)
assert len(pairs)==144
save('pairs',pairs)
rng=np.random.default_rng(150104);primary=[];summary=[];matching=[]
def mean(g,key):return float(np.mean([a[key]for a in g])) if g else ''
for mode in ('broker','link'):
    for alg in ('ec','ml-dsa-44'):
        g=[a for a in pairs if a['mode']==mode and a['alg']==alg]
        h=[a for a in g if a['strict']]
        assert len(g)==36 and sum(a['wave']==1 for a in g)==18
        ix=np.hstack([rng.choice([i for i,a in enumerate(g)if a['wave']==v],(100000,18)) for v in (1,2)])
        for key in ('late','ms'):
            val=np.array([a[key]for a in g])
            lo,hi=np.quantile(val[ix].mean(axis=1),[.05/16,1-.05/16])
            primary.append(dict(mode=mode,alg=alg,endpoint=key,n=len(g),estimate=val.mean(),lo_adj=lo,hi_adj=hi))
        matching.append(dict(mode=mode,alg=alg,n=len(g),strict=len(h),mean_abs_gap=mean(g,'gap'),mean_tv=mean(g,'tv'),
            same_peak=sum(a['peak_equal']for a in g),strict_late=mean(h,'late'),strict_ms=mean(h,'ms'),
            **{key:mean(g,key) for key in ('subscriber','scheduled','over50','P_minus_Z','R_minus_Z')}))
        for u in 'PRZ':
            q=[a for a in rows if (a['mode'],a['alg'],a['policy'])==(mode,alg,u)]
            summary.append(dict(mode=mode,alg=alg,policy=u,n=len(q),
                 **{key:mean(q,key) if q[0][key]!='' else '' for key in ('late','subscriber','scheduled','over50','ms','avg','peak','slots_used','final_cap_delay')}))
save('primary',primary);save('summary',summary);save('matching',matching)
print('Scored trials',len(rows),'strict pairs',sum(a['strict']for a in pairs),'background count discrepancies',sum(a['sent']!=a['received'] for a in rows))
