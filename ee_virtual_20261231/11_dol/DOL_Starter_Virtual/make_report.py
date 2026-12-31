from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor,white
from reportlab.pdfbase.pdfmetrics import stringWidth
from pathlib import Path
import json,csv
W,H=A4;C=canvas.Canvas('DOL_Starter_Virtual_Report.pdf',pagesize=A4);navy=HexColor('#172D46');teal=HexColor('#096C75');ink=HexColor('#24394F');muted=HexColor('#526A7B');light=HexColor('#E6EDF3');red=HexColor('#AD3341');gold=HexColor('#B47F25')
C.setTitle('DOL Starter - Virtual CODESYS Training Project')
def t(x,y,text,size=10,font='Helvetica',color=ink):C.setFillColor(color);C.setFont(font,size);C.drawString(x,y,text)
def linewrap(x,y,text,width=500,size=10,leading=14,color=ink):
 for para in text.split('\n'):
  words=para.split();row=''
  for word in words:
   if stringWidth(row+' '+word,'Helvetica',size)>width and row:t(x,y,row,size,color=color);y-=leading;row=word
   else:row=(row+' '+word).strip()
  if row:t(x,y,row,size,color=color);y-=leading
 return y

def header(n,title,subtitle):
 C.setFillColor(navy);C.rect(0,H-104,W,104,fill=1,stroke=0);t(40,H-31,'DOL STARTER  /  VIRTUAL ENGINEERING',10,'Helvetica-Bold',HexColor('#C1DADD'));t(40,H-62,title,23,'Helvetica-Bold',white);t(40,H-84,subtitle,10,color=white);C.setStrokeColor(light);C.line(40,45,W-40,45);t(40,29,'SIMULATION ONLY  |  No physical I/O or real protection certification',8,color=muted);t(W-66,29,f'{n}/4',8,color=muted)
def section(y,title):t(40,y,title,13,'Helvetica-Bold',teal);return y-18
def box(x,y,w,h,title,sub):
 C.setFillColor(light);C.setStrokeColor(HexColor('#B7CBD9'));C.roundRect(x,y,w,h,6,fill=1,stroke=1);C.setFillColor(navy);C.setFont('Helvetica-Bold',11);C.drawCentredString(x+w/2,y+h-18,title);C.setFillColor(muted);C.setFont('Helvetica',9);C.drawCentredString(x+w/2,y+11,sub)
def arrow(x1,y,x2):C.setStrokeColor(teal);C.setLineWidth(1.8);C.line(x1,y,x2,y);C.line(x2,y,x2-7,y+4);C.line(x2,y,x2-7,y-4)
header(1,'Direct-on-line starter','CODESYS V3.5.22.50 target  |  Native ladder source  |  20 ms virtual scan')
y=section(H-132,'Objective and system boundary');y=linewrap(40,y,'Model a direct-on-line starter as a virtual control exercise: Start/Stop seal-in, permissives, thermal and emergency-stop trips, fault memory, acknowledgement, fresh-start interlock, and feedback supervision. The virtual energy path is abstract; no voltage level, mains connections, terminal numbers or equipment wiring are provided. All values are simulated logic only.',515);y-=15
y=section(y,'Virtual control and power concepts');box(42,y-58,148,54,'HMI fixtures','Virtual inputs only');box(225,y-58,148,54,'PLC Ladder','PRG_DOL');box(407,y-58,148,54,'Model command','xCmd');arrow(190,y-31,225);arrow(373,y-31,407)
box(42,y-150,148,54,'Virtual supply','No actual energy');box(225,y-150,148,54,'Contactor model','Abstract switch');box(407,y-150,148,54,'Motor state','Running indication');arrow(190,y-123,225);arrow(373,y-123,407);C.setStrokeColor(teal);C.line(481,y-58,481,y-81);C.line(481,y-81,299,y-81);C.line(299,y-81,299,y-96);t(305,y-78,'logical actuation',8,color=teal);t(42,y-171,'Feedback returns to ladder supervision: xFeedback is independent of xCmd.',10,color=muted)
y-=207;y=section(y,'Verified cloud evidence');cards=[('28','LD networks'),('3','Standard TON blocks'),('12 / 12','Directed cases'),('24,908','Exact XML/reference scans')]
for i,(n,l) in enumerate(cards):
 x=40+(i%2)*259;yy=y-47-(i//2)*58;C.setFillColor(light);C.roundRect(x,yy,247,48,5,fill=1,stroke=0);t(x+10,yy+18,n,22,'Helvetica-Bold',navy);t(x+112,yy+18,l,9,color=muted)
y-=128;linewrap(40,y,'Official PLCopen TC6 2.01 schema validation: PASS. Native CODESYS import, build, GUI tests, hardware, physical protection and real motor operation are not verified.',515,size=10,color=red);C.showPage()
header(2,'Ladder control design','28 native LD networks; actual series and parallel connections, not ST logic')
y=section(H-132,'Seal-in and priority (conceptual ladder excerpt)');t(40,y,'Actual XML rung 19: two parallel branches, common logical permissive tests.',10,color=muted);y-=60
# Draw clear two parallel paths with equivalent common contacts after join (diagram not physical wiring).
C.setStrokeColor(navy);C.setLineWidth(1.7);C.line(45,y+32,45,y-65);C.line(45,y,85,y);C.line(85,y,85,y-55);C.line(85,y,100,y);C.line(85,y-55,100,y-55)
def contact(x,yy,label,nc=False):
 C.setStrokeColor(navy);C.line(x,yy,x+10,yy);C.line(x+10,yy-9,x+10,yy+9);C.line(x+25,yy-9,x+25,yy+9);C.line(x+25,yy,x+40,yy)
 if nc:C.line(x+8,yy-10,x+27,yy+10)
 C.setFont('Helvetica',8);C.setFillColor(ink);C.drawCentredString(x+18,yy+18,label)
contact(100,y,'RunLatch');contact(100,y-55,'StartPulse');C.line(140,y,162,y);C.line(140,y-55,162,y-55);C.line(162,y-55,162,y);C.line(162,y,174,y)
for x,label,nc in [(174,'Permit',0),(248,'Fault',1),(322,'Stop',1),(396,'Reset',1)]:contact(x,y,label,nc);C.line(x+40,y,x+74,y)
C.setStrokeColor(navy);C.circle(488,y,12,stroke=1,fill=0);C.line(470,y,476,y);C.line(500,y,540,y);C.line(540,y+32,540,y-65);t(464,y+24,'RunLatch',8)
y-=110;y=section(y,'Scan-order groups');data=[('01-04','Rising edges and all virtual permissives'),('05-08','Pickup model, auxiliary feedback and two watchdogs'),('09-17','Fault demand, new cause, reset acceptance, latched trip and ACK'),('18-21','Qualified start, seal-in, virtual output and rearm'),('22-28','Ready, running, waiting, alarm and edge-memory update')]
for i,(n,v) in enumerate(data):C.setFillColor(light if i%2==0 else white);C.rect(40,y-19,515,25,fill=1,stroke=0);t(50,y-8,n,10,'Helvetica-Bold',teal);t(113,y-8,v,10);y-=25
y-=15;y=section(y,'Timeout and stop priority');y=linewrap(40,y,'Model feedback pickup: TON 100 ms. No-pickup watchdog: command and missing feedback for TON 500 ms. Dropout watchdog: command off but feedback closed for TON 300 ms. In the reference model each timer starts at ET=0 on its first TRUE scan. Feedback is simulated before the final output rung; watchdog arm begins on the next scan after command change. Actual native timer timing must be checked.',515);y-=8
linewrap(40,y,'A fault cannot be cleared by ACK alone. Reset requires a separate rising edge after ACK, healthy permissives, no live fault, feedback open, command off, and Start/Stop released. Any new cause invalidates prior ACK. Held Start after loss of power cannot restart.',515,color=red);C.showPage()
header(3,'HMI binding plan','Design layout specification only - no native HMI screenshot')
y=section(H-132,'Virtual operator panel');C.setFillColor(navy);C.roundRect(40,y-270,515,250,7,fill=1,stroke=0);t(55,y-43,'DOL STARTER  |  VIRTUAL TRAINING',13,'Helvetica-Bold',white);t(55,y-59,'Writable fixture inputs only; never force a PLC output',9,color=HexColor('#C3DCE3'))
for i,(label,col) in enumerate([('START','#147444'),('STOP','#AD3341'),('ACK','#B47F25'),('RESET','#096C75')]):
 x=55+i*123;C.setFillColor(HexColor(col));C.roundRect(x,y-113,112,34,5,fill=1,stroke=0);C.setFillColor(white);C.setFont('Helvetica-Bold',10);C.drawCentredString(x+56,y-100,label)
for i,l in enumerate(['Power OK','E-stop healthy','Thermal healthy','Inject pickup fail','Inject weld']):
 x=55+(i%3)*164;yy=y-145-(i//3)*29;C.setFillColor(HexColor('#C8DCE4'));C.circle(x+6,yy+4,5,fill=1,stroke=0);t(x+18,yy,l,9,color=white)
for i,l in enumerate(['READY','COMMAND','FEEDBACK','RUNNING','FAULT','ACK']):
 x=55+(i%3)*164;yy=y-211-(i//3)*25;C.setStrokeColor(HexColor('#C8DCE4'));C.circle(x+6,yy+4,5,fill=0,stroke=1);t(x+18,yy,l,9,color=white)
y-=298;y=section(y,'Binding examples (full CSV/JSON provided)');heads=['Control / display','Native binding','Access'];xs=[45,207,438];C.setFillColor(teal);C.rect(40,y-15,515,20,fill=1,stroke=0)
for x,h in zip(xs,heads):t(x,y-8,h,9,'Helvetica-Bold',white)
y-=22;rows=[('Start / Stop','PRG_DOL.xStartCmd / xStopCmd','Momentary'),('Ack / Reset','PRG_DOL.xAckCmd / xResetCmd','Momentary'),('Power / E-stop / thermal','PRG_DOL.xPowerOK / xEStopOK / xThermalOK','Toggle'),('Pickup / weld injection','PRG_DOL.xSimNoPickup / xSimWeld','Toggle'),('Command / Feedback','PRG_DOL.xCmd / xFeedback','Read only'),('Fault / unacked','PRG_DOL.xFaultLatch / xAlarmUnacked','Read only'),('Elapsed watchdog','PRG_DOL.tPickupFault.ET','Read only')]
for i,row in enumerate(rows):C.setFillColor(light if i%2==0 else white);C.rect(40,y-14,515,21,fill=1,stroke=0);t(xs[0],y-7,row[0],8.4);t(xs[1],y-7,row[1],7.9);t(xs[2],y-7,row[2],8);y-=21
y-=15;linewrap(40,y,'The panel is a design plan. Import and configure Visualization Manager in the isolated simulator later; there is no physical output binding or native GUI claim.',515,color=red);C.showPage()
header(4,'Validation and native handoff','Actual XML interpretation vs separate reference model; no native GUI/RUN claim')
y=section(H-132,'Directed verification matrix (actual logged results)');qa=json.loads(Path('QA_Results.json').read_text());C.setFillColor(teal);C.rect(40,y-15,515,20,fill=1,stroke=0);t(47,y-8,'Scenario',9,'Helvetica-Bold',white);t(456,y-8,'Result',9,'Helvetica-Bold',white);t(507,y-8,'Scans',9,'Helvetica-Bold',white);y-=22
for i,q in enumerate(qa['directed_cases']):
 C.setFillColor(light if i%2==0 else white);C.rect(40,y-15,515,21,fill=1,stroke=0);t(47,y-8,q['name'],8.4);t(459,y-8,q['status'],9,'Helvetica-Bold',teal);t(511,y-8,str(q['scans']),9);y-=21
y-=10;y=linewrap(40,y,'Official PLCopen XSD PASS; 512 exhaustive cold input states and 100 seeded stochastic episodes. Actual LD/reference scan matches: 24,908; assertions: 25,510. Source model uses 20 ms logical scans. No actual CODESYS native runtime timing verified.',515);y-=10;y=section(y,'Native virtual import checklist');y=linewrap(40,y,'1. New isolated Control Win V3 x64 Standard Project. No hardware or physical I/O mapping.\n2. Import PLCopen XML into Application: PRG_DOL. Confirm genuine LD, Standard TON library, cyclic 20 ms task, no default conflicting task program.\n3. Build, then run only virtual simulation. Repeat directed cases and record genuine native watch/trace results before claiming native execution.',515);y-=8;y=section(y,'References (official)');y=linewrap(40,y,'PLCopen XML Exchange: plcopen.org/standards/xml-echange/\nCODESYS Import PLCopenXML, LD programming and Standard TON documentation: content.helpme-codesys.com. Direct links and XSD SHA-256 are in README.',515,size=9);C.showPage();C.save()
