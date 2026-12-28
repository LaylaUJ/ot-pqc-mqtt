import random,json
r=random.Random(140804)
w=json.load(open('source.json'))
for a in w.values():
   mode=a['source'];u=10*r.randint(4,11);ps=[]
   while u<840:
    n=min(920-u,10*r.randint(5,15))
    heavy=r.random()<.55
    if mode=='broker':
     z=[r.choice([14,18,24,32]),round(r.uniform(.4,1.8),2),round(r.uniform(3,6.5),2),round(r.uniform(.25,.41) if heavy else r.uniform(.16,.28),3),r.randint(3,5)]
    else:
     z=[r.choice([2.5,3,4] if heavy else [4,5,6]),round(r.uniform(3,9),2),round(r.uniform(.5,2.5),2),round(r.uniform(.05,.15),3),r.randint(2,4)]
    ps.append([u,n,*z]);u+=n+10*r.choice([1,1,2,3,5,7,9])
   a['phases']=ps
json.dump(w,open('windows.json','w'))
