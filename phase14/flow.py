from PIL import Image,ImageDraw,ImageFont
from html import escape
W,H=1020,1315
im=Image.new('RGB',(W,H),'white');d=ImageDraw.Draw(im)
sv=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><rect width="100%" height="100%" fill="white"/>']
ink='#10364e';blue='#00629b';teal='#00665f';rust='#90411f'
def rect(x,y,w,h,fill,line,r=12):
 d.rounded_rectangle((x,y,x+w,y+h),r,fill,line,4)
 sv.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{line}" stroke-width="4"/>')
def txt(x,y,t,size=32,col=ink,b=False):
 f=ImageFont.truetype('C:/Windows/Fonts/arial'+('bd' if b else '')+'.ttf',size)
 d.text((x,y),t,fill=col,font=f,anchor='mm')
 sv.append(f'<text x="{x}" y="{y+size*.34}" text-anchor="middle" font-family="Arial" font-size="{size}" fill="{col}" font-weight="{700 if b else 400}">{escape(t)}</text>')
def poly(points,fc,lc):
 d.polygon(points,fill=fc);d.line(points+[points[0]],fill=lc,width=4)
 sv.append('<polygon points="'+' '.join(f'{x},{y}'for x,y in points)+f'" fill="{fc}" stroke="{lc}" stroke-width="4"/>')
def arrow(pts,co=blue):
 d.line(pts,fill=co,width=5)
 sv.append('<polyline points="'+' '.join(f'{x},{y}'for x,y in pts)+f'" fill="none" stroke="{co}" stroke-width="5"/>')
 x,y=pts[-1];a,b=pts[-2];u=(x-a)/max(abs(x-a),abs(y-b));v=(y-b)/max(abs(x-a),abs(y-b))
 poly([(x,y),(x-17*u+9*v,y-17*v-9*u),(x-17*u-9*v,y-17*v+9*u)],co,co)
def box(x,y,w,t,s,color=blue,fill='#eef5fa'):
 rect(x,y,w,106,fill,color);txt(x+w//2,y+31,t,33,color,True);txt(x+w//2,y+75,s,30)
box(112,7,796,'Choose one severe workload','32 broker or 32 network windows')
arrow([(510,113),(510,151)])
box(112,153,796,'Assign a balanced sequence','4 cryptographic profiles × 2 admission rules')
arrow([(510,259),(510,298)])
box(112,300,796,'Initialize 96 clients and replay load','Keep the telemetry stream connected at 100 Hz')
arrow([(510,406),(510,448),(253,448),(253,487)])
arrow([(510,448),(747,448),(747,487)],teal)
box(18,489,470,'Fixed admission','Allow up to 2 activations')
box(512,489,470,'Predictive admission','Update cap from 1 to 4',teal,'#eaf6f2')
arrow([(253,595),(253,632),(510,632),(510,670)])
arrow([(747,595),(747,632),(510,632)],teal)
box(112,672,796,'Replace credentials as slots open','Verify TLS group, client identity and CONNACK')
arrow([(510,778),(510,808)])
poly([(510,811),(810,901),(510,991),(210,901)],'#fdf1e7',rust)
txt(510,883,'All 96 clients',34,rust,True);txt(510,923,'rotated?',34,rust,True)
arrow([(810,901),(995,901),(995,427),(510,427)],rust)
txt(889,872,'No',30,rust,True)
arrow([(510,992),(510,1045)])
txt(563,1018,'Yes',30,blue,True)
box(112,1047,796,'Record delays, duration and bytes','Repeat for all eight trials in the window')
arrow([(510,1153),(510,1195)])
box(112,1197,796,'Compare within the same window','Estimate main effects and their interaction',teal,'#eaf6f2')
sv.append('</svg>')
im.save('Flowchart.png',dpi=(300,300))
open('Flowchart.svg','w').write('\n'.join(sv))
im.resize((408,526)).save('small.png')

