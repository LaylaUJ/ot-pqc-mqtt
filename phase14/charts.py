from PIL import Image,ImageFont,ImageDraw
import csv,json
from collections import defaultdict
navy='#10364e';blue='#00629b';orange='#ac4614';grid='#c5d3dc'
def start(h):
 global im,d
 im=Image.new('RGB',(1100,h),'white');d=ImageDraw.Draw(im)
def txt(x,y,t,n=34,b=0,c=navy,a='mm'):
 d.text((x,y),str(t),font=ImageFont.truetype('C:/Windows/Fonts/arial'+('bd' if b else '')+'.ttf',n),anchor=a,fill=c)
def line(x,y,X,Y,c=grid,w=2):d.line((x,y,X,Y),fill=c,width=w)
def mark(x,y,k):
 c=[blue,orange][k]
 if k:d.polygon([(x-16,y),(x,y-16),(x+16,y),(x,y+16)],c)
 else:d.ellipse((x-13,y-13,x+13,y+13),c)
def rows(f):return list(csv.DictReader(open(f+'.csv',encoding='utf-8-sig')))
def save(f,h,r):
 im.save(f+'.png',dpi=(336,336))
 with open(f+'.csv','w',newline='') as fh:
  w=csv.writer(fh);w.writerow(h);w.writerows(r)
start(660)
r=[]
for i,t in enumerate(('Crossover','Held-out validation')):
 mark(190+360*i,32,i);txt(220+360*i,32,t,36,1,[blue,orange][i],'lm')
X=lambda x:350+(x+4.5)*105
for z in range(-4,3):
 x=X(z);line(x,80,x,540,navy if z==0 else grid,4 if z==0 else 2);txt(x,572,z)
for i,(m,a) in enumerate([(m,a) for m in ['broker','link'] for a in ['ec','ml-dsa-44']]):
 y=138+i*112
 txt(6,y,('Broker' if m=='broker' else 'Network')+' / '+('ECDSA' if a=='ec' else 'ML-DSA'),32,1,navy,'lm')
 for k,(f,keys) in enumerate([('../phase12/contrasts','late late_lo late_hi'),('../phase13/confirmatory','estimate low95 high95')]):
  v=next(u for u in rows(f) if u['mode']==m and u['alg']==a and u.get('subset','all')=='all' and u.get('endpoint','late')=='late')
  e,l,h=[float(v[j]) for j in keys.split()];r.append([m,a,['crossover','validation'][k],e,l,h])
  Y=y-19+38*k;c=[blue,orange][k];line(X(l),Y,X(h),Y,c,6);mark(X(e),Y,k)
  for j in (l,h):line(X(j),Y-10,X(j),Y+10,c,4)
 if i<3:line(0,y+56,1090,y+56)
txt(550,632,'Predictive minus randomized late share (percentage points)',34,1)
save('Validation',['stress','signature','study','difference_pp','lo95','hi95'],r)
start(710);r=[]
for i,t in enumerate(('Broker stress','Network stress')):
 mark(265+395*i,32,i);txt(296+395*i,32,t,36,1,[blue,orange][i],'lm')
X=lambda x:145+(x-80)*8.4
Y=lambda y:570-(y-1)*80
for z in range(1,8):
 line(145,Y(z),1069,Y(z));txt(103,Y(z),z)
for z in range(80,191,20):
 line(X(z),90,X(z),570);txt(X(z),611,z)
txt(585,677,'Additional rotation time (ms)',38,1)
v=Image.new('RGB',(520,60),'white');ImageDraw.Draw(v).text((260,30),'Reduction in late share (pp)',font=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',36),anchor='mm',fill=navy);im.paste(v.rotate(90,expand=True),(0,70))
for u in rows('contrasts'):
 if u['policy']!='predictive_minus_2':continue
 k=int(u['mode']=='link');j=u['contrast'];a=float(u['ms']);b=-float(u['late']);x=X(a);y=Y(b);r.append([u['mode'],j,a,b]);mark(x,y,k)
 dx,dy={'A':(33,-14),'B':(8,40),'C':(-36,8),'D':(-30,-24)}[j] if not k else (34,-18)
 txt(x+dx,y+dy,j,38,1,[blue,orange][k])
save('Tradeoff',['stress','profile','extra_ms','reduction_pp'],r)
g=defaultdict(list)
for l in open('phase14.jsonl'):
 u=json.loads(l)
 if u['block'] and str(u['cap'])=='2':
  g[u['mode'],u['code']].extend(max(q['recv'],q['ack'])-q['start'] for q in u['rows'][:100])
print([(k,len(v))for k,v in g.items()])
start(745);r=[];ts=[5,10,20,30,40,50]
txt(650,30,'Post-publication threshold (ms)',36,1)
for j,t in enumerate(ts):txt(282+j*147,89,t,36,1)
for i,((m,z),v) in enumerate(sorted(g.items())):
 assert len(v)==3200
 y=161+i*74+(19 if i>=4 else 0)
 if i%4==0:txt(67,y+111,'Broker' if i==0 else 'Network',32,1)
 txt(172,y,'ABCD'[z],37,1)
 vals=[sum(a>t for a in v) for t in ts];r.append([m,'ABCD'[z],*vals]);print(r[-1])
 for j,n in enumerate(vals):
  x=282+j*147;f=(n/3200)**.55;col=tuple(int(a+(b-a)*f)for a,b in zip((241,247,250),(1,71,117)))
  d.rectangle((x-71,y-35,x+71,y+35),col);txt(x,y,n,37,1,'white' if f>.56 else navy)
assert len(r)==8
save('Thresholds',['stress','profile']+['above_%d_ms'%i for i in ts],r)
