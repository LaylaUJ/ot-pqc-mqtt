import random,json,base64,zipfile,struct,hashlib
from pathlib import Path
r=random.Random(150101);algos=['ec','ml-dsa-44']
old=set(json.load(open('excluded.json')))
assert len(old)==288
ids=iter(r.sample(sorted(set(range(2205))-old),72))
w={};jobs=[]
for mode in ('broker','link'):
 for wave in [1,2]:
  keys=[]
  for i in range(18):
   k=str(next(ids));keys.append(k)
   w[k]=dict(source=mode,wave=wave,column=r.randrange(5400),orders={},seeds={})
  for alg in algos:
   from itertools import permutations
   seq=[''.join(s) for s in permutations('PRZ')]*3;r.shuffle(seq)
   for k,s in zip(keys,seq):
    w[k]['orders'][alg]=s;w[k]['seeds'][alg]=r.randrange(1,2147483647)
   jobs.append([96,alg,['predictive','random',0],mode,wave,keys])
with zipfile.ZipFile('../phase8/hydraulic.zip') as z:
 for channel in range(1,7):
  with z.open('PS%d.txt'%channel) as h:
   for i,line in enumerate(h):
    if str(i) in w:
     a=w[str(i)];c=a['column'];a.setdefault('signals',[]).append([float(x) for x in line.split()[c:c+500]])
for a in w.values():
 a['payload']=base64.b64encode(b''.join(struct.pack('>6f',*xs) for xs in zip(*a.pop('signals')))).decode()
 assert len(a['payload'])==16000
json.dump(w,open('source.json','w'));json.dump(jobs,open('plan.json','w'))
json.dump(dict(excluded=sorted(old),archive_sha256=hashlib.sha256(Path('../phase8/hydraulic.zip').read_bytes()).hexdigest()),open('provenance.json','w'))
