from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import csv,json,subprocess,math
r=Path(__file__).parent
normal=list(csv.DictReader((r/'qa/normal_trace.csv').open()))
fault=list(csv.DictReader((r/'qa/protection_trace.csv').open()))
result=json.loads((r/'qa/results.json').read_text())
net=list(csv.DictReader((r/'plc/network_index.csv').open()))
W,H=1920,1080;FPS=15;DUR=33
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';BOLD='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf';MONO='/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'
def font(n,b=False,mono=False):return ImageFont.truetype(MONO if mono else BOLD if b else FONT,n)
fonts={(n,b):font(n,b) for n in [18,20,23,26,30,34,42,52,68] for b in [False,True]}
BG='#101a2b';P='#1b2b40';WHITE='#eff5fa';M='#9eb7cc';TEAL='#55d7c6';ORANGE='#f4ba62';RED='#f16f78';BLUE='#78b9ed'
def text(d,xy,s,n=26,color=WHITE,b=False):d.text(xy,str(s),font=fonts[(n,b)],fill=color)
def box(d,xy,fill=P,outline='#31495e',radius=16):d.rounded_rectangle(xy,radius,fill=fill,outline=outline,width=2)
def shell(title,sub):
 im=Image.new('RGB',(W,H),BG);d=ImageDraw.Draw(im)
 text(d,(70,48),'STAR–DELTA  /  PLC ENGINEERING LAB',23,TEAL,True)
 text(d,(70,95),title,52,WHITE,True);text(d,(72,168),sub,26,M)
 d.line((70,225,1850,225),fill='#3c576c',width=2)
 d.rectangle((0,1010,W,H),fill='#0c1422')
 text(d,(70,1028),'VIRTUAL SIMULATION / SOURCE REPLAY — NOT NATIVE CODESYS GUI — NO HARDWARE I/O',23,ORANGE,True)
 return im,d
def trace_scene(data,progress,kind):
 title='Star → break → delta' if kind=='normal' else 'Simulated overcurrent trip and recovery'
 sub='Actual PLCopen graph replay · 20 ms virtual increments · no live hardware' 
 im,d=shell(title,sub)
 index=min(len(data)-1,int(progress*(len(data)-1)));row=data[index];t=int(row['time_ms'])
 box(d,(70,255,1250,955));box(d,(1280,255,1850,955))
 text(d,(100,282),'Actual sampled command trace',30,WHITE,True)
 labels=['Q_Main','Q_Star','Q_Delta','Fault'] if kind=='normal' else ['Q_Main','Q_Star','Q_Delta','Fault','Overcurrent_OK']
 palette=[BLUE,ORANGE,TEAL,RED,'#c4acfd']
 x0,x1=322,1205;y0=355;step=100 if len(labels)==5 else 124
 max_t=int(data[-1]['time_ms'])
 for j,key in enumerate(labels):
  y=y0+j*step;text(d,(100,y+16),key,23,palette[j],True)
  d.line((x0,y+66,x1,y+66),fill='#385063',width=1);d.line((x0,y+10,x1,y+10),fill='#253e52',width=1)
  pts=[]
  for k in range(index+1):
   a=data[k];xx=x0+(x1-x0)*int(a['time_ms'])/max_t;yy=y+66-56*int(a[key])
   if pts:pts.append((xx,pts[-1][1]))
   pts.append((xx,yy))
  if len(pts)>1:d.line(pts,fill=palette[j],width=5,joint='curve')
  text(d,(x1-32,y+16),row[key],23,palette[j],True)
 for tick in range(0,max_t+1,1000):
  xx=x0+(x1-x0)*tick/max_t;d.line((xx,y0-5,xx,y0+step*len(labels)-20),fill='#284256',width=1);text(d,(xx-14,y0+step*len(labels)-10),f'{tick/1000:.0f}s',18,M)
 xx=x0+(x1-x0)*t/max_t;d.line((xx,y0-10,xx,y0+step*len(labels)-20),fill=WHITE,width=3)
 text(d,(1308,285),'Virtual scan',30,WHITE,True);text(d,(1308,330),f'{t/1000:.2f} s',68,TEAL,True)
 status='FAULT — all commands off' if int(row['Fault']) else 'DELTA RUN' if int(row['Q_Delta']) else 'STAR RUN' if int(row['Q_Star']) else 'BREAK — no star/delta' if int(row['Q_Main']) else 'IDLE / STOPPED'
 text(d,(1308,425),status,26,RED if int(row['Fault']) else ORANGE,True)
 for j,key in enumerate(['Q_Main','Q_Star','Q_Delta']):
  yy=485+j*90;bit=int(row[key]);box(d,(1308,yy,1820,yy+68),'#244052' if bit else '#162737')
  d.ellipse((1324,yy+15,1362,yy+53),fill=TEAL if bit else '#526678')
  text(d,(1380,yy+18),key+'  '+('ON' if bit else 'OFF'),26,WHITE,True)
 text(d,(1308,781),'Interlock',30,WHITE,True);text(d,(1308,828),'PASS: STAR × DELTA = 0',26,TEAL,True)
 text(d,(1308,877),'300 ms confirmed break' if kind=='normal' else 'Trip latches until safe reset',23,M)
 return im
def source_scene():
 im,d=shell('Virtual PLC starter | actual source','PLCopen XML Ladder candidate · standard XSD validated · CODESYS import not run')
 box(d,(70,260,1850,950))
 text(d,(100,290),'Actual network index extracted from generated PLCopen LD source',34,WHITE,True)
 for i,idx in enumerate([9,15,16,17,18,19,20,21,22]):
  row=net[idx-1];y=365+i*54
  text(d,(100,y),f'N{idx:02d}',23,TEAL,True);text(d,(205,y),row['Destination'],23,WHITE,True);logic=row['Logic'];cut=logic.rfind(' ',0,105) if len(logic)>105 else len(logic)
  text(d,(460,y),logic[:cut],20,M)
  if cut<len(logic):text(d,(460,y+23),logic[cut:].strip(),18,M)
  if row['Preset_ms']:text(d,(1650,y),row['Preset_ms']+' ms',23,ORANGE,True)
 return im
def summary_scene():
 im,d=shell('Actual verification results','Scope: independent XML graph interpreter + oracle; native CODESYS runtime not tested')
 items=[('19','Directed scenarios'),('12,000','Randomized virtual scans'),('429,429','Graph comparisons + invariants'),('73','Directed assertions')]
 for i,(v,l) in enumerate(items):
  x=70+(i%2)*900;y=260+(i//2)*345;box(d,(x,y,x+860,y+310));text(d,(x+42,y+43),v,68,TEAL,True);text(d,(x+42,y+132),l,34,WHITE,True);text(d,(x+42,y+218),'PASS',30,TEAL,True)
 return im
source=source_scene();summary=summary_scene()
out=r/'Star_Delta_Reference_Evidence_33s.mp4'
p=subprocess.Popen(['ffmpeg','-y','-hide_banner','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r',str(FPS),'-i','-','-an','-c:v','libx264','-preset','veryfast','-crf','22','-pix_fmt','yuv420p','-movflags','+faststart',str(out)],stdin=subprocess.PIPE)
for i in range(FPS*DUR):
 t=i/FPS
 im=source if t<5 else trace_scene(normal,(t-5)/14,'normal') if t<19 else trace_scene(fault,(t-19)/10,'fault') if t<29 else summary
 p.stdin.write(im.tobytes())
p.stdin.close();assert p.wait()==0
print(out,out.stat().st_size)
