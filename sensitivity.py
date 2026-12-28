"""Exploratory timing and subscriber checks. Run from the root of the GitHub repository with Python and NumPy."""
import json,csv,numpy as np
from collections import defaultdict
groups=defaultdict(dict)
for l in open('phase14/phase14.jsonl'):
 x=json.loads(l)
 if not x['block'] or x['cap']!=2:continue
 r=x['rows'][:100]
 t,s,b,u=np.array([[q[k] for k in ('target','start','ack','recv')]for q in r]).T
 e=np.maximum(b,u)
 a=min(y[1] for y in x['times']);z=max(y[2] for y in x['times'])
 groups[x['mode'],x['wave'],x['block']][x['code']]=[np.mean(v>10)*100 for v in (e-s,u-s,e-t,u-t,(e-s)[5:50],(u-s)[5:50],(e-s)[6:36],(u-s)[6:36])]+[a,z]
assert len(groups)==64 and all(len(g)==4 for g in groups.values())
rng=np.random.default_rng(28305)
with open('sensitivity.csv','w',newline='') as out:
 w=csv.writer(out)
 w.writerow(['stress','endpoint_over_10ms','contrast','estimate_pp','nominal_95_low','nominal_95_high','paired_windows'])
 for mode in ['broker','link']:
  g=np.array([[[v[i] for i in range(4)] for k,v in groups.items() if k[:2]==(mode,j)] for j in (1,2)])
  print(mode,g.shape,g[:,:,:,8].max(),g[:,:,:,9].min())
  assert g.shape==(2,16,4,10)
  assert g[:,:,:,8].max()<60 and g[:,:,:,9].min()>350
  ix=np.hstack([rng.integers(i,i+16,(50000,16))for i in (0,16)])
  for i,t in enumerate(['composite','subscriber','scheduled_composite','scheduled_subscriber','composite_50_to_490ms','subscriber_50_to_490ms','composite_60_to_350ms','subscriber_60_to_350ms']):
   for name,c in [('signature',[-.5,-.5,.5,.5]),('exchange',[-.5,.5,-.5,.5])]:
    d=g[:,:,:,i].reshape(32,4)@c
    lo,hi=np.quantile(d[ix].mean(axis=1),[.025,.975])
    w.writerow([mode,t,name,*[round(y,5)for y in (d.mean(),lo,hi)],len(d)])
    if mode=='link':print(t,name,np.round([d.mean(),lo,hi],3))
