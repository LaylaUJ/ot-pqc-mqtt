import random,json,base64
r=random.Random(120081)
w=json.load(open('source.json'));ids=sorted(w);r.shuffle(ids)
jobs=[]
for mode in ['broker','link']:
 for wave in [1,2]:
  keys=ids[:12];del ids[:12]
  for k in keys:
   a=w[k];u=10*r.randint(4,11);ps=[]
   while u<840:
    n=min(920-u,10*r.randint(5,15))
    heavy=r.random()<.55
    if mode=='broker':
     z=[r.choice([14,18,24,32]),round(r.uniform(.4,1.8),2),round(r.uniform(3,6.5),2),round(r.uniform(.25,.41) if heavy else r.uniform(.16,.28),3),r.randint(3,5)]
    else:
     z=[r.choice([2.5,3,4] if heavy else [4,5,6]),round(r.uniform(3,9),2),round(r.uniform(.5,2.5),2),round(r.uniform(.05,.15),3),r.randint(2,4)]
    ps.append([u,n,*z]);u+=n+10*r.choice([1,1,2,3,5,7,9])
   a.update(source=mode,wave=wave,phases=ps,column=a['column']+180,payload=base64.b64encode(base64.b64decode(a['payload'])[180*24:]).decode(),orders={},seeds={})
  for alg in ['ec','ml-dsa-44']:
   o=['PRRP','RPPR']*6;r.shuffle(o)
   for k,s in zip(keys,o):
    w[k]['orders'][alg]=s;w[k]['seeds'][alg]=[r.randrange(1,2147483647) for _ in range(2)]
   jobs.append([96,alg,['predictive','random'],mode,wave,keys])
json.dump(w,open('windows.json','w'));json.dump(jobs,open('plan.json','w'))
