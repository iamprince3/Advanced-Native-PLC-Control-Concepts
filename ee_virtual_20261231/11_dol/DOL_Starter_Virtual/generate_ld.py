from pathlib import Path
from lxml import etree as E
import csv,json
ROOT=Path(__file__).resolve().parent
N='http://www.plcopen.org/xml/tc6_0201';H='http://www.w3.org/1999/xhtml'
def sub(p,t,**a):return E.SubElement(p,'{'+N+'}'+t,{k:str(v) for k,v in a.items()})
def txt(p,t,v):e=sub(p,t);e.text=str(v);return e
def html(p,v):e=E.SubElement(p,'{'+H+'}xhtml',nsmap={None:H});e.text=v;return e
def vendor(p,kind,tag,v=None):
 a=sub(sub(p,'addData'),'data',name='http://www.3s-software.com/plcopenxml/'+kind,handleUnknown='implementation');e=E.SubElement(a,tag);e.set('xmlns','');e.text=v;return e
# Each contact is an actual IEC Boolean operand; '-' means NC logical test.
# Explicit DNF branches use physical LD connections (no ST expressions in coils).
inputs=[('xStartCmd',False,'Momentary virtual START'),('xStopCmd',False,'Momentary virtual STOP, TRUE request'),('xResetCmd',False,'Momentary RESET, rising edge'),('xAckCmd',False,'Momentary ACK, rising edge'),('xPowerOK',False,'Virtual power permissive, default inhibited'),('xEStopOK',True,'Virtual emergency-stop permissive; TRUE healthy'),('xThermalOK',True,'Virtual overload permissive; TRUE healthy'),('xSimNoPickup',False,'Inject contactor fails to pick/drop feedback'),('xSimWeld',False,'Inject contact feedback stuck closed')]
# names, description and branches. Timer outputs are BOOL coils; no execution EN gating.
net=[]
def rung(title,out,branches,description):net.append(dict(kind='coil',title=title,out=out,branches=branches,description=description))
def timer(title,inst,out,contacts,ms,description):net.append(dict(kind='TON',title=title,instance=inst,out=out,branches=[contacts],ms=ms,description=description))
rung('Start request edge','xStartEdge',[['xStartCmd','-xPrevStart']],'Rising edge; first scan cannot start because armed is FALSE.')
rung('Acknowledge edge','xAckEdge',[['xAckCmd','-xPrevAck']],'Momentary rising ACK.')
rung('Reset edge','xResetEdge',[['xResetCmd','-xPrevReset']],'Momentary rising RESET.')
rung('All permissives','xPermit',[['xPowerOK','xEStopOK','xThermalOK']],'All three virtual permissives must remain healthy.')
timer('Virtual contactor pickup','tSimPickup','xPickupModelQ',['xCmd','xPowerOK','-xSimNoPickup'],100,'Model closes feedback after 100 ms; xCmd is previous scan at this network.')
rung('Virtual auxiliary feedback','xFeedback',[['xPickupModelQ'],['xSimWeld']],'Weld injection holds feedback closed even when command is FALSE; training only.')
timer('Pickup supervision','tPickupFault','xPickupTimeout',['xCmd','-xFeedback'],500,'Command present, no feedback for 500 ms.')
timer('Dropout supervision','tDropFault','xWeldTimeout',['-xCmd','xFeedback'],300,'Command absent, feedback remains closed for 300 ms.')
rung('Live fault demand','xFaultDemand',[['-xEStopOK'],['-xThermalOK'],['xPickupTimeout'],['xWeldTimeout']],'Any live fault overrides reset/start.')
rung('New fault cause','xNewFault',[['-xEStopOK','-xTripEStop'],['-xThermalOK','-xTripThermal'],['xPickupTimeout','-xTripPickup'],['xWeldTimeout','-xTripWeld']],'A newly latched cause invalidates previous ACK.')
rung('Reset accepted','xResetAccepted',[['xResetEdge','xFaultLatch','xAckLatch','xPermit','-xFaultDemand','-xFeedback','-xStartCmd','-xStopCmd','-xCmd']],'Prior ACK, all healthy, command and feedback open, start/stop released.')
rung('Emergency stop trip memory','xTripEStop',[['xTripEStop','-xResetAccepted'],['-xEStopOK','-xResetAccepted']],'Latch cause until deliberate accepted reset.')
rung('Thermal trip memory','xTripThermal',[['xTripThermal','-xResetAccepted'],['-xThermalOK','-xResetAccepted']],'Latch thermal cause until accepted reset.')
rung('Pickup failure trip memory','xTripPickup',[['xTripPickup','-xResetAccepted'],['xPickupTimeout','-xResetAccepted']],'Latch pickup timeout.')
rung('Weld feedback trip memory','xTripWeld',[['xTripWeld','-xResetAccepted'],['xWeldTimeout','-xResetAccepted']],'Latch dropout timeout.')
rung('Fault seal-in','xFaultLatch',[['xFaultLatch','-xResetAccepted'],['xFaultDemand','-xResetAccepted']],'Fault memory; live fault prevents reset.')
rung('Alarm acknowledgement memory','xAckLatch',[['xAckLatch','xFaultLatch','-xResetAccepted','-xNewFault'],['xAckEdge','xFaultLatch','-xResetAccepted','-xNewFault']],'ACK does not clear fault; any new cause invalidates acknowledgement.')
rung('Qualified start pulse','xStartPulse',[['xStartEdge','xStartArmed','xPermit','-xFaultLatch','-xStopCmd','-xResetCmd','-xFeedback']],'Requires prior released-start healthy scan; no restart from held Start or closed feedback.')
rung('Run seal-in','xRunLatch',[['xRunLatch','xPermit','-xFaultLatch','-xStopCmd','-xResetCmd'],['xStartPulse','xPermit','-xFaultLatch','-xStopCmd','-xResetCmd']],'Parallel seal-in branches; STOP, permissive loss, fault and RESET dominate.')
rung('Virtual contactor command','xCmd',[['xRunLatch','xPermit','-xFaultLatch','-xStopCmd','-xResetCmd']],'Single ordinary BOOL coil, not physical I/O.')
rung('Start rearm','xStartArmed',[['xPermit','-xStopCmd','-xResetCmd','-xFaultLatch','-xStartCmd']],'Rearm only with released Start in a healthy scan; non-retentive cold reset.')
rung('Ready indicator','xReady',[['xStartArmed','xPermit','-xFaultLatch','-xFeedback','-xCmd','-xStopCmd','-xResetCmd']],'Ready only on open feedback and no active command.')
rung('Running indicator','xRunning',[['xCmd','xFeedback']],'Actual logical feedback confirmation, not command alone.')
rung('Awaiting feedback indicator','xAwaitFeedback',[['xCmd','-xFeedback']],'Command on, feedback pending.')
rung('Unacknowledged alarm indicator','xAlarmUnacked',[['xFaultLatch','-xAckLatch']],'Acknowledgement silences alert only.')
rung('Remember Start','xPrevStart',[['xStartCmd']],'Update edge memory after decision networks.')
rung('Remember Reset','xPrevReset',[['xResetCmd']],'Update edge memory after decision networks.')
rung('Remember Ack','xPrevAck',[['xAckCmd']],'Update edge memory after decision networks.')
variables=[(n,'BOOL',str(v).upper(),d,'HMI input') for n,v,d in inputs]
variables += [(q['out'],'BOOL','FALSE',q['description'],'PLC output/state') for q in net]
variables += [(q['instance'],'TON',None,q['description'],'Standard FB instance') for q in net if q['kind']=='TON']
assert len({v[0] for v in variables})==len(variables)
decl='PROGRAM PRG_DOL\nVAR\n'+''.join(f'    {n} : {t}'+(f' := {init}' if init else '')+';\n' for n,t,init,d,owner in variables)+'END_VAR\n'
root=E.Element('{'+N+'}project',nsmap={None:N});date='2026-12-31T00:00:00'
sub(root,'fileHeader',companyName='',productName='CODESYS',productVersion='V3.5.22.50 target import candidate',creationDateTime=date)
h=sub(root,'contentHeader',name='DOL_Starter_Virtual.project',modificationDateTime=date);coord=sub(h,'coordinateInfo')
for k in ['fbd','ld','sfc']:sub(sub(coord,k),'scaling',x=1,y=1)
# Standalone program object; explicit user task binding under Control Win virtual only.
types=sub(root,'types');sub(types,'dataTypes');pous=sub(types,'pous');p=sub(pous,'pou',name='PRG_DOL',pouType='program');face=sub(p,'interface');local=sub(face,'localVars')
for n,t,init,d,owner in variables:
 v=sub(local,'variable',name=n);typ=sub(v,'type');sub(typ,'BOOL') if t=='BOOL' else sub(typ,'derived',name=t)
 if init:sub(sub(v,'initialValue'),'simpleValue',value=init)
 html(sub(v,'documentation'),d)
# CODESYS plain text DECLARATION extension (the implementation remains pure LD).
html(vendor(local,'interfaceasplaintext','InterfaceAsPlainText'),decl)
ld=sub(sub(p,'body'),'LD');ld.append(E.Comment('ObjectVersion: LD1'))
rail=sub(ld,'leftPowerRail',localId=0);sub(rail,'position',x=0,y=0);sub(rail,'connectionPointOut',formalParameter='none')
nextid=1;ty=0;register=[]
def nid():
 global nextid
 v=nextid;nextid+=1;return v
def pos(e,x,y):sub(e,'position',x=x,y=y)
def connection(e,refs):
 cp=sub(e,'connectionPointIn')
 for ref in refs:
  if isinstance(ref,tuple):sub(cp,'connection',refLocalId=ref[0],formalParameter=ref[1])
  else:sub(cp,'connection',refLocalId=ref)
 return cp
for idx,q in enumerate(net,1):
 c=sub(ld,'comment',localId=nid(),height=22,width=660);pos(c,0,ty);html(sub(c,'content'),q['description'])
 v=sub(ld,'vendorElement',localId=nid());pos(v,0,ty+24);html(sub(v,'alternativeText'),q['title']);vendor(v,'fbdelementtype','ElementType','networktitle')
 refs=[];maxlen=max(len(a) for a in q['branches'])
 for bn,branch in enumerate(q['branches']):
  prev=0;ry=ty+60+bn*54
  for j,name in enumerate(branch):
   n=nid();e=sub(ld,'contact',localId=n,negated=str(name.startswith('-')).lower(),storage='none',edge='none',height=24,width=86);pos(e,55+j*104,ry);connection(e,[prev]);sub(e,'connectionPointOut');txt(e,'variable',name.lstrip('-'));prev=n
  refs.append(prev)
 ry=ty+60
 if q['kind']=='TON':
  # Standard TON called every scan via IN, not an EN-gated call.
  px=55+maxlen*104;iv=sub(ld,'inVariable',localId=nid(),width=85,height=24);pos(iv,px-100,ry+50);sub(iv,'connectionPointOut');txt(iv,'expression',f'T#{q["ms"]}ms')
  b=sub(ld,'block',localId=nid(),typeName='TON',instanceName=q['instance'],width=110,height=85);pos(b,px,ry)
  ivs=sub(b,'inputVariables');connection(sub(ivs,'variable',formalParameter='IN'),refs);connection(sub(ivs,'variable',formalParameter='PT'),[iv.get('localId')]);sub(b,'inOutVariables');ovs=sub(b,'outputVariables');sub(sub(ovs,'variable',formalParameter='Q'),'connectionPointOut');sub(sub(ovs,'variable',formalParameter='ET'),'connectionPointOut');refs=[(b.get('localId'),'Q')];px+=140
 else:px=55+maxlen*104+40
 coil=sub(ld,'coil',localId=nid(),negated='false',storage='none',height=24,width=100);pos(coil,px,ry);connection(coil,refs);sub(coil,'connectionPointOut');txt(coil,'variable',q['out'])
 register.append({'network':idx,'title':q['title'],'output':q['out'],'type':q['kind'],'description':q['description'],'branches':q['branches'],'timer_ms':q.get('ms')})
 ty+=110+(len(q['branches'])-1)*54+(55 if q['kind']=='TON' else 0)
rail=sub(ld,'rightPowerRail',localId=2147483646);pos(rail,1200,0);sub(rail,'connectionPointIn')
html(vendor(p,'interfaceasplaintext','InterfaceAsPlainText'),decl);sub(sub(root,'instances'),'configurations')
xml=ROOT/'DOL_Starter_Ladder.plcopen.xml';xml.write_bytes(E.tostring(root,xml_declaration=True,encoding='utf-8',pretty_print=True));(ROOT/'PRG_DOL_Declaration.txt').write_text(decl)
with (ROOT/'Variable_Register.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['Symbol','IEC type','Initial value','Access','Meaning','Native binding']);w.writerows((n,t,init or '',owner,d,'PRG_DOL.'+n)for n,t,init,d,owner in variables)
with (ROOT/'Network_Register.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['Network','Title','Output','Type','Branches (OR of AND chains; - means NC logical test)','Timer_ms','Purpose']);w.writerows((q['network'],q['title'],q['output'],q['type'],' OR '.join(' AND '.join(z)for z in q['branches']),q['timer_ms'] or '',q['description'])for q in register)
(ROOT/'network_model.json').write_text(json.dumps({'scope':'Native LD source generator specification; independently execute actual XML for QA','networks':register,'variables':variables},indent=2))
print('Generated',len(register),'LD networks;',len(variables),'variables;',sum(q['kind']=='TON' for q in net),'TONs')
