import random,json,base64,zipfile,struct,hashlib
from pathlib import Path
r=random.Random(140803)
old=set(map(int,json.load(open('../phase8/windows.json'))))|set(map(int,json.load(open('../phase13/windows.json'))))
assert len(old)==224
ids=iter(r.sample(sorted(set(range(2205))-old),64))
w={};jobs=[]
for wave in (1,2):
 modes=['broker','link'];r.shuffle(modes)
 for mode in modes:
  codes=list(range(8));r.shuffle(codes)
  seq=[[codes[(i+j)%8] for j in (0,1,7,2,6,3,5,4)] for i in range(8)]*2;r.shuffle(seq)
  for i in range(16):
   k=str(next(ids));w[k]=dict(source=mode,wave=wave,column=r.randrange(5400),order=seq[i])
   for j,code in enumerate(seq[i]):
    jobs.append([96,code,mode,wave,k,i+1,j+1])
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
