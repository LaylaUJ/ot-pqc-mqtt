"""Figures for the observation window and assigned concurrency budget analyses."""
from pathlib import Path
import csv,json,math
from PIL import Image,ImageFont,ImageDraw
navy='#10364e';blue='#00629b';orange='#ac4614';grid='#c5d3dc'
def start(h):
 global im,d
 im=Image.new('RGB',(1100,h),'white');d=ImageDraw.Draw(im)
def txt(x,y,t,n=34,b=0,c=navy,a='mm'):
 d.text((x,y),str(t),font=ImageFont.truetype('C:/Windows/Fonts/arial'+('bd' if b else '')+'.ttf',n),anchor=a,fill=c)
def line(x,y,X,Y,c=grid,w=2):d.line((x,y,X,Y),fill=c,width=w)
def mark(x,y,k):
 c=[blue,orange][k]
 if k:d.polygon([(x-15,y),(x,y-15),(x+15,y),(x,y+15)],c)
 else:d.ellipse((x-13,y-13,x+13,y+13),c)
def rows(f):return list(csv.DictReader(open(f+'.csv',encoding='utf-8-sig')))
def save(f):im.save(f+'.png',dpi=(336,336))
start(717)
source='sensitivity' if Path('sensitivity.csv').exists() else '../sensitivity'
data={(r['endpoint_over_10ms'],r['contrast']):r for r in rows(source) if r['stress']=='link'}
for i,t in enumerate(('Client signature','Hybrid exchange')):
 mark(150+440*i,36,i);txt(180+440*i,36,t,36,1,[blue,orange][i],'lm')
X=lambda x:350+(x+2)*70
for z in range(-2,9,2):
 x=X(z);line(x,82,x,600,navy if z==0 else grid,4 if z==0 else 2);txt(x,631,z)
for i,(key,label) in enumerate([('composite','Primary'),('subscriber','Subscriber only'),('scheduled_composite','Scheduled release'),('composite_50_to_490ms','50–490 ms'),('composite_60_to_350ms','60–350 ms')]):
 y=130+i*103
 txt(10,y,label,33,1,navy,'lm')
 for k,contrast in enumerate(('signature','exchange')):
  r=data[key,contrast];e,l,h=[float(r[j]) for j in ('estimate_pp','nominal_95_low','nominal_95_high')]
  Y=y-18+36*k;c=[blue,orange][k];line(X(l),Y,X(h),Y,c,6);mark(X(e),Y,k)
  for j in (l,h):line(X(j),Y-10,X(j),Y+10,c,4)
 if i<4:line(0,y+52,1090,y+52)
txt(550,688,'Change in late share (percentage points)',36,1)
save('Sensitivity')
if not Path('trials.csv').exists():quit()
start(805)
# The first network window for ML-DSA in the original design, selected by order.
plan=json.load(open('plan.json'))
key=next(q[-1][0] for q in plan if q[1]=='ml-dsa-44' and q[3]=='link' and q[4]==1)
raw=[json.loads(l) for l in open('phase15.jsonl')]
txt(550,29,'A   Assigned limits in one workload window',36,1)
for i,cap in enumerate(['predictive','random']):
 r=next(x for x in raw if x['id']==key and x['cap']==cap and x['type']=='ml-dsa-44')
 y=112+150*i;clr=[blue,orange][i]
 txt(6,y+20,['Warning','Random'][i],30,1,clr,'lm')
 for n in (1,2,3,4):
  Y=y+62-29*(n-1);line(205,Y,1065,Y);txt(181,Y,n,25)
 for j,(_,k,_,_) in enumerate(r['grid']):
  x=205+21.5*j;Y=y+62-29*(k-1)
  if j:line(x,old,x,Y,clr,5)
  line(x,Y,x+21.5,Y,clr,6);old=Y
for j in (0,200,400,600,800):txt(205+1.075*j,356,j,30)
txt(625,402,'Time since admission began (ms)',33,1)
txt(550,471,'B   Observed occupancy across all rotations',36,1)
a=rows('trials')
for i,k in enumerate(('P','R')):
 v=[r for r in a if r['policy']==k]
 assert len(v)==144
 y=542+77*i
 txt(7,y,['Warning','Random'][i],31,1,[blue,orange][i],'lm')
 x=168
 for j,c in enumerate(('#e4ecf2','#104665','#006da3','#70b1c9','#e7ab7a')):
  w=896*sum(float(r['h'+str(j)]) for r in v)/len(v)
  d.rectangle((x,y-27,x+w,y+27),c)
  if w>83:txt(x+w/2,y,'%d%%'%round(w*100/896),29,1,'white' if j in [1,2]else navy)
  x+=w
for j,c in enumerate(('#e4ecf2','#104665','#006da3','#70b1c9','#e7ab7a')):
 x=236+143*j;d.rectangle((x,690,x+33,723),c);txt(x+62,707,j,32,1)
txt(550,768,'Concurrent activations',33,1)
save('Occupancy')
