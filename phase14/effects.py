from PIL import Image,ImageDraw,ImageFont
import csv
s=[r for r in csv.DictReader(open('summary.csv'))if r['policy']=='2']
im=Image.new('RGB',(1050,850),'white');d=ImageDraw.Draw(im)
def t(x,y,z,n=32,a='lm',col='#18394b',b=False):
 d.text((x,y),z,fill=col,font=ImageFont.truetype('C:/Windows/Fonts/arial'+('bd' if b else '')+'.ttf',n),anchor=a)
for j,(key,desc) in enumerate([('ms','Rotation duration change (ms)'),('late','Late share change (percentage points)')]):
 y0=j*425
 t(20,y0+30,desc,37,b=True)
 z=[float(r[key])-float(s[i//4*4][key]) for i,r in enumerate(s)]
 lo=min(0,min(z))*1.12;hi=max(0,max(z))*1.12
 if hi==lo:hi=1
 def X(v):return 295+540*(v-lo)/(hi-lo)
 for k,l in enumerate(['B   Exchange','C   Signature','D   Both']):
  y=y0+129+100*k;t(10,y,l,32)
  for m,col in [(0,'#00629b'),(1,'#a74720')]:
   value=z[k+1+m*4];yy=y-19+m*38
   d.rectangle((min(X(0),X(value)),yy-11,max(X(0),X(value)),yy+11),fill=col)
   t(1027,yy,format(value,'+.1f' if not j else '+.2f'),32,'rm',col,True)
 d.line((X(0),y0+79,X(0),y0+376),fill='#344450',width=3)
 t(X(0),y0+396,'0',27,'mm')
 d.line((8,y0+423,1042,y0+423),fill='#c2cdd5',width=2)
for y in [0,425]:
 for k,(l,c) in enumerate([('Broker','#00629b'),('Network','#a74720')]):
  x=642+175*k
  d.rectangle((x,y+58,x+24,y+80),fill=c);t(x+32,y+68,l,29,col=c)
im.save('Effects.png',dpi=(320,320))
