from pathlib import Path
import csv,json,subprocess,math,hashlib
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parent
inputs=[('xStartCmd','START','momentary'),('xStopCmd','STOP','momentary'),('xAckCmd','ACKNOWLEDGE','momentary'),('xResetCmd','RESET','momentary'),('xPowerOK','Virtual supply available','toggle'),('xEStopOK','Virtual E-stop healthy','toggle'),('xThermalOK','Virtual thermal healthy','toggle'),('xSimNoPickup','Inject no pickup','toggle'),('xSimWeld','Inject closed-feedback fault','toggle')]
outputs=[('xPermit','Permissives OK'),('xReady','Ready; Start released'),('xCmd','Contactor command (virtual)'),('xFeedback','Auxiliary feedback (virtual)'),('xRunning','Running confirmed'),('xAwaitFeedback','Awaiting pickup'),('xFaultLatch','Fault latched'),('xAlarmUnacked','Unacknowledged alarm'),('xAckLatch','Acknowledged'),('xTripEStop','E-stop cause'),('xTripThermal','Thermal cause'),('xTripPickup','Pickup timeout cause'),('xTripWeld','Weld/dropout timeout cause')]
items=[]
for i,(n,label,mode) in enumerate(inputs):items.append(dict(symbol='PRG_DOL.'+n,label=label,iec_type='BOOL',widget='button' if mode=='momentary' else 'toggle',access='write virtual input only',behavior='press TRUE; release FALSE' if mode=='momentary' else 'toggle virtual fixture value',x=40+(i%3)*300,y=94+(i//3)*82,w=276,h=56))
for i,(n,label) in enumerate(outputs):items.append(dict(symbol='PRG_DOL.'+n,label=label,iec_type='BOOL',widget='status lamp + label',access='read only',behavior='Display current PLC state; never force',x=40+(i%3)*300,y=360+(i//3)*56,w=276,h=45))
for i,(n,label) in enumerate([('tSimPickup','Model pickup ET'),('tPickupFault','Pickup watchdog ET'),('tDropFault','Dropout watchdog ET')]):items.append(dict(symbol='PRG_DOL.'+n+'.ET',label=label,iec_type='TIME',widget='time text',access='read only',behavior='Standard TON elapsed time',x=40+i*300,y=650,w=276,h=42))
plan={'title':'DOL Starter — Virtual Training Panel','status':'Native CODESYS visualization binding design only; not actual GUI or imported HMI.','target':'CODESYS V3.5.22.50 Control Win V3 x64 virtual runtime','canvas':[960,760],'controls':items,'banner':'VIRTUAL ONLY — no physical I/O mapped','colors':{'ready':'#15744C','command':'#1177AF','fault':'#B8393F','alarm':'#D98D17','off':'#7C8794'},'security':'Only nine explicitly virtual fixture tags writable; all process and timer state read-only. Do not force output or wire hardware.'};(ROOT/'HMI_Binding_Plan.json').write_text(json.dumps(plan,indent=2))
with (ROOT/'HMI_Tag_Register.csv').open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(items[0]));w.writeheader();w.writerows(items)
# All frames below are a visualization of previously executed test data, no mock data.
with (ROOT/'Directed_Test_Trace.csv').open() as f:data=list(csv.DictReader(f))
scenes=[('Cold boot held Start; release and fresh edge; normal pickup','01  ANTI-RESTART + SEAL-IN',['xStartCmd','xStartArmed','xCmd','xFeedback','xRunning']),('Thermal trip, ACK not reset, unsafe reset denied, healthy restart','02  THERMAL TRIP + RESET',['xThermalOK','xAckCmd','xResetCmd','xFaultLatch','xCmd']),('Failed pickup timer exactly 500ms after first supervised scan','03  NO-PICKUP WATCHDOG',['xSimNoPickup','xCmd','xFeedback','xPickupTimeout','xTripPickup']),('Dropout weld timeout 300ms; reset barred until feedback opens','04  CLOSED-FEEDBACK FAULT',['xStopCmd','xFeedback','xWeldTimeout','xTripWeld','xResetAccepted'])]
colors={'bg':'#EAF0F5','navy':'#14263C','ink':'#182F49','muted':'#527086','accent':'#168B93','good':'#167347','fault':'#B5273A','amber':'#C18220','grid':'#CBD8E2'}
FONT='/usr/share/fonts/truetype/artifacts/jost/Jost_700Bold.ttf';REG='/usr/share/fonts/truetype/artifacts/jost/Jost_400Regular.ttf';MONO='/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'
F=lambda n:ImageFont.truetype(FONT,n);R=lambda n:ImageFont.truetype(REG,n);M=lambda n:ImageFont.truetype(MONO,n)
W,H=1920,1080;fps=25;dur=32;filename='DOL_Starter_Virtual_Verification_32s.mp4';proc=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(fps),'-i','-','-an','-c:v','libx264','-preset','veryfast','-threads','2','-crf','20','-pix_fmt','yuv420p','-movflags','+faststart',filename],stdin=subprocess.PIPE)
for k,(case,title,channels) in enumerate(scenes):
 r=[q for q in data if q['case']==case];assert r;times=[int(q['scan_ms']) for q in r];max_t=max(times) or 20
 # Static actual full trace plot; cursor advances across exact scan samples.
 base=Image.new('RGB',(W,H),colors['bg']);d=ImageDraw.Draw(base)
 d.rectangle((0,0,W,160),fill=colors['navy']);d.text((50,20),'DOL STARTER  /  TEST TRACE',font=F(58),fill='white');d.text((52,89),'VIRTUAL SIMULATION / REFERENCE MODEL - NOT NATIVE CODESYS GUI',font=F(27),fill='#A9DFDC');d.text((1760,82),f'{k+1}/4',font=M(32),fill='white')
 d.text((52,181),title,font=F(44),fill=colors['ink']);d.text((54,238),'Actual PLCopen LD graph interpretation • 20 ms scan • playback slowed for readability',font=R(29),fill=colors['muted'])
 d.rounded_rectangle((50,302,1230,943),radius=22,fill='white');d.text((80,322),'RECORDED DIGITAL TRACE',font=F(34),fill=colors['ink']);x0,x1=370,1185;ytop=407
 for j,ch in enumerate(channels):
  y=ytop+j*100;d.text((78,y-10),ch,font=M(25),fill=colors['ink']);d.line((x0,y-23,x1,y-23),fill=colors['grid'],width=2);d.line((x0,y+28,x1,y+28),fill=colors['grid'],width=2)
  col=colors['fault'] if 'Trip' in ch or 'Fault' in ch or 'Timeout' in ch else colors['accent'];pts=[]
  for q,t in zip(r,times):
   x=x0+(x1-x0)*t/max_t;yy=y-23 if q[ch]=='1' else y+28
   if pts:pts.append((x,pts[-1][1]))
   pts.append((x,yy))
  d.line(pts,fill=col,width=5)
 for frac in [0,.25,.5,.75,1]:
  x=x0+(x1-x0)*frac;d.line((x,ytop-48,x,ytop+450),fill='#E2E9EE',width=1);d.text((x,904),f'{round(max_t*frac)}',font=M(20),fill=colors['muted'],anchor='mm')
 d.text((785,930),'source scan time (ms)',font=R(24),fill=colors['muted'],anchor='mm')
 d.rounded_rectangle((1260,302,1870,943),radius=22,fill='white');d.text((1293,323),'LIVE TRACE SAMPLE',font=F(34),fill=colors['ink']);d.text((1295,372),'Source-executed values at cursor',font=R(25),fill=colors['muted']);
 d.text((52,982),'12/12 directed tests  |  24,908 XML/reference scan comparisons  |  No physical I/O',font=R(28),fill=colors['ink']);d.text((52,1028),'PLCopen TC6 2.01 schema passed; native CODESYS import/build/run still pending.',font=R(25),fill=colors['muted'])
 for fi in range(8*fps):
  idx=min(len(r)-1,int(fi/(8*fps-1)*(len(r)-1)));q=r[idx];im=base.copy();d=ImageDraw.Draw(im);xx=x0+(x1-x0)*int(q['scan_ms'])/max_t;d.line((xx,ytop-48,xx,ytop+450),fill=colors['amber'],width=4)
  d.rounded_rectangle((1294,420,1835,486),10,fill='#E1F1F1');d.text((1317,431),f"t = {int(q['scan_ms']):04d} ms",font=M(32),fill=colors['ink']);
  for j,ch in enumerate(['xCmd','xFeedback','xFaultLatch','xAckLatch','xReady','xRunning']):
   y=518+j*60;val=q[ch]=='1';cc=colors['fault'] if val and ch=='xFaultLatch' else colors['good'] if val else '#8393A1';d.ellipse((1300,y,1332,y+32),fill=cc);d.text((1349,y-4),ch,font=M(24),fill=colors['ink']);d.text((1815,y-4),'TRUE' if val else 'FALSE',font=M(24),fill=cc,anchor='ra')
  if fi==100:im.resize((960,540)).save(f'video_frame_{k+1}.png')
  proc.stdin.write(im.tobytes())
proc.stdin.close();assert proc.wait()==0
probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration:stream=codec_name,width,height,avg_frame_rate,nb_frames','-of','json',filename]));assert float(probe['format']['duration'])==32 and int(probe['streams'][0]['nb_frames'])==800;subprocess.run(['ffmpeg','-v','error','-xerror','-threads','2','-i',filename,'-f','null','-'],check=True)
(ROOT/'Video_QA.json').write_text(json.dumps({'scope':'Actual recorded LD XML execution trace visualized. Not native CODESYS GUI/screen capture. Time axis actual source simulation scan time; playback intentionally slowed for readability. Silent, no invented audio.','ffprobe':probe,'full_decode':'PASS','sha256':hashlib.sha256(Path(filename).read_bytes()).hexdigest(),'size_bytes':Path(filename).stat().st_size},indent=2));print('Video',Path(filename).stat().st_size,hashlib.sha256(Path(filename).read_bytes()).hexdigest())
