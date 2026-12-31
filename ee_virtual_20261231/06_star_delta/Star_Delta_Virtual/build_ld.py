"""Original virtual-only ladder generator. No I/O addresses, no real motor wiring."""
from lxml import etree as E
from pathlib import Path
import json, csv
ROOT=Path(__file__).parent
# Series contact lists form OR-parallel paths. ! means normally-closed logic.
networks=[
 ('Simulated main feedback','FB_Main',[['Q_Main','!Sim_FailMain'],['Sim_WeldMain']]),
 ('Simulated star feedback','FB_Star',[['Q_Star','!Sim_FailStar'],['Sim_WeldStar']]),
 ('Simulated delta feedback','FB_Delta',[['Q_Delta','!Sim_FailDelta'],['Sim_WeldDelta']]),
 ('All commands and feedback off','AllOff',[['!Q_Main','!Q_Star','!Q_Delta','!FB_Main','!FB_Star','!FB_Delta']]),
 ('Main feedback discrepancy','FaultMain',[['Q_Main','!FB_Main'],['!Q_Main','FB_Main']]),
 ('Star feedback discrepancy','FaultStar',[['Q_Star','!FB_Star'],['!Q_Star','FB_Star']]),
 ('Delta feedback discrepancy','FaultDelta',[['Q_Delta','!FB_Delta'],['!Q_Delta','FB_Delta']]),
 ('Conflicting contactor feedback or command','Conflict',[['FB_Star','FB_Delta'],['Q_Star','Q_Delta']]),
 ('Trip sources','Trip',[['!EStop_OK'],['!Overload_OK'],['!Overcurrent_OK'],['!PhasePresence_OK'],['!PhaseSequence_OK'],['FaultMain'],['FaultStar'],['FaultDelta'],['Conflict']]),
 ('Reset allowed only stopped and healthy','ResetAllowed',[['Reset_PB','!Start_PB','!Stop_PB','EStop_OK','Overload_OK','Overcurrent_OK','PhasePresence_OK','PhaseSequence_OK','!Trip','AllOff','!RunLatch']]),
 ('Fault latch reset only on permitted reset','Fault',[['Trip'],['Fault','!ResetAllowed']]),
 ('Run permissive','Permit',[['EStop_OK','Overload_OK','Overcurrent_OK','PhasePresence_OK','PhaseSequence_OK','!Fault','!Stop_PB','!Reset_PB','!Conflict']]),
 ('Accept fresh start only after release','StartAccepted',[['Permit','StartArmed','Start_PB','AllOff','!RunLatch']]),
 ('Run seal-in, stop and trip dominant','RunLatch',[['Permit','RunLatch'],['Permit','StartAccepted']]),
 ('Arm next start only idle and released','StartArmed',[['Permit','!Start_PB','!RunLatch','AllOff']]),
 ('Star timing while confirmed main and star','T_Star',[['RunLatch','Permit','FB_Main','FB_Star','!FB_Delta']],3000),
 ('Latch transfer after star timing','TransferLatch',[['RunLatch','Permit','TransferLatch'],['RunLatch','Permit','T_Star.Q']]),
 ('Break-before-make timing only with star and delta feedback open','T_Dead',[['RunLatch','Permit','TransferLatch','FB_Main','!FB_Star','!FB_Delta']],300),
 ('Latch delta permission after deadtime','DeltaLatch',[['RunLatch','Permit','DeltaLatch'],['RunLatch','Permit','T_Dead.Q']]),
 ('Main command','Q_Main',[['RunLatch','Permit','!Fault']]),
 ('Star command cross-interlocked','Q_Star',[['Q_Main','Permit','!TransferLatch','!DeltaLatch','!Q_Delta','!FB_Delta']]),
 ('Delta command cross-interlocked','Q_Delta',[['Q_Main','Permit','TransferLatch','DeltaLatch','!Q_Star','!FB_Star']]),
 ('Ready indicator','Ready',[['Permit','StartArmed','AllOff','!RunLatch']]),
 ('Starting star indicator','StarActive',[['Q_Main','Q_Star','!Q_Delta']]),
 ('Transition indicator','DeadActive',[['Q_Main','TransferLatch','!Q_Star','!Q_Delta']]),
 ('Delta running indicator','DeltaActive',[['Q_Main','Q_Delta','!Q_Star']]),
 ('Stopped indicator','Stopped',[['!Q_Main','!Q_Star','!Q_Delta']])
]
inputs=['Start_PB','Stop_PB','Reset_PB','EStop_OK','Overload_OK','Overcurrent_OK','PhasePresence_OK','PhaseSequence_OK','Sim_WeldMain','Sim_WeldStar','Sim_WeldDelta','Sim_FailMain','Sim_FailStar','Sim_FailDelta']
timers={'T_Star','T_Dead'}
names=inputs+[r[1] for r in networks]
assert len(names)==len(set(names))
defaults={n:n in ['EStop_OK','Overload_OK','Overcurrent_OK','PhasePresence_OK','PhaseSequence_OK'] for n in names if n not in timers}
XHTML='http://www.w3.org/1999/xhtml'
def gen(ns,native):
 q=lambda n:f'{{{ns}}}{n}'
 def sub(p,n,text=None,**a):
  e=E.SubElement(p,q(n),**{k:str(v) for k,v in a.items()})
  if text is not None:e.text=str(text)
  return e
 def html(p,text):
  h=E.SubElement(p,f'{{{XHTML}}}xhtml',nsmap={None:XHTML});h.text=text;return h
 def add_native(p,name,tag,text):
  ad=sub(p,'addData');data=sub(ad,'data',name='http://www.3s-software.com/plcopenxml/'+name,handleUnknown='implementation')
  e=E.SubElement(data,tag,nsmap={None:''});e.text=text
 root=E.Element(q('project'),nsmap={None:ns})
 sub(root,'fileHeader',companyName='Educational project',productName='PLCopen LD import candidate',productVersion='1.0',creationDateTime='2026-12-31T00:00:00Z')
 ch=sub(root,'contentHeader',name='Star_Delta_Starter_Virtual')
 coords=sub(ch,'coordinateInfo')
 for s in ['fbd','ld','sfc']:sub(sub(coords,s),'scaling',x=1,y=1)
 types=sub(root,'types');sub(types,'dataTypes');pou=sub(sub(types,'pous'),'pou',name='PLC_PRG',pouType='program')
 local=sub(sub(pou,'interface'),'localVars')
 declaration=['PROGRAM PLC_PRG','VAR']
 for n in names:
  v=sub(local,'variable',name=n);typ=sub(v,'type')
  if n in timers:sub(typ,'derived',name='TON');declaration.append(f'    {n} : TON;')
  else:
   sub(typ,'BOOL');val=str(defaults[n]).upper();sub(sub(v,'initialValue'),'simpleValue',value=val);declaration.append(f'    {n} : BOOL := {val};')
 declaration.append('END_VAR')
 def plain(p):
  ad=sub(p,'addData');data=sub(ad,'data',name='http://www.3s-software.com/plcopenxml/interfaceasplaintext',handleUnknown='implementation')
  obj=sub(data,'InterfaceAsPlainText');html(obj,'\n'.join(declaration))
 if native:plain(local)
 ld=sub(sub(pou,'body'),'LD')
 if native:ld.append(E.Comment('ObjectVersion: LD1'))
 ident=0; order=0
 def node(kind,x,y,**attrs):
  nonlocal ident
  e=sub(ld,kind,localId=ident,**attrs);ident+=1
  sub(e,'position',x=0 if native else x,y=0 if native else y);return e
 def incoming(e,refs):
  c=sub(e,'connectionPointIn')
  for ref in refs:sub(c,'connection',refLocalId=ref)
  return c
 left=node('leftPowerRail',0,0);rail=int(left.get('localId'));sub(left,'connectionPointOut',formalParameter='none')
 endpoints=[]
 for j,r in enumerate(networks,1):
  title,target,paths,*preset=r;y=j*200
  comment=node('comment',5,y-30,height=0 if native else 20,width=0 if native else 780)
  html(sub(comment,'content'),f'{j:02d} | {title}')
  if native:
   vendor=node('vendorElement',0,0);html(sub(vendor,'alternativeText'),'')
   add_native(vendor,'fbdelementtype','ElementType','networktitle')
  ends=[]
  for b,path in enumerate(paths):
   src=rail
   for c,token in enumerate(path):
    v=token.lstrip('!');e=node('contact',50+c*110,y+b*42,negated=str(token.startswith('!')).lower(),storage='none',edge='none')
    incoming(e,[src]);sub(e,'connectionPointOut');sub(e,'variable',v);src=int(e.get('localId'))
   ends.append(src)
  x=50+max(len(p) for p in paths)*110
  if preset:
   inp=node('inVariable',x-110,y+56);sub(inp,'connectionPointOut');sub(inp,'expression','T#'+str(preset[0])+'ms')
   e=node('block',x,y,typeName='TON',instanceName=target)
   ins=sub(e,'inputVariables');incoming(sub(ins,'variable',formalParameter='IN'),ends);incoming(sub(ins,'variable',formalParameter='PT'),[int(inp.get('localId'))])
   sub(e,'inOutVariables');outs=sub(e,'outputVariables')
   sub(sub(outs,'variable',formalParameter='Q'),'connectionPointOut');sub(sub(outs,'variable',formalParameter='ET'),'connectionPointOut')
   if native:
    ad=sub(e,'addData')
    for n,tag,txt in [('fbdcalltype','CallType','functionblock'),('inputparamtypes','InputParamTypes','BOOL TIME'),('outputparamtypes','OutputParamTypes','')]:
     d=sub(ad,'data',name='http://www.3s-software.com/plcopenxml/'+n,handleUnknown='implementation');E.SubElement(d,tag,nsmap={None:''}).text=txt
  else:
   e=node('coil',x,y,negated='false',storage='none');incoming(e,ends);sub(e,'connectionPointOut');sub(e,'variable',target);endpoints.append(int(e.get('localId')))
  if not native:
   order+=1;e.set('executionOrderId',str(order))
 right=node('rightPowerRail',1100,(len(networks)+1)*200)
 if native:sub(right,'connectionPointIn')
 else:
  for end in endpoints:incoming(right,[end])
 if native:plain(pou)
 sub(sub(root,'instances'),'configurations')
 return E.tostring(root,pretty_print=True,encoding='UTF-8',xml_declaration=True)
if __name__=='__main__':
 plc=ROOT/'plc';plc.mkdir(exist_ok=True)
 (plc/'Star_Delta_PLCopen_v201.xml').write_bytes(gen('http://www.plcopen.org/xml/tc6_0201',False))
 (plc/'Star_Delta_CODESYS_Import_Candidate.xml').write_bytes(gen('http://www.plcopen.org/xml/tc6_0200',True))
 (plc/'networks.json').write_text(json.dumps(networks,indent=2))
 with (plc/'network_index.csv').open('w') as f:
  w=csv.writer(f);w.writerow(['Network','Description','Destination','Logic','Preset_ms'])
  for i,(title,target,paths,*preset) in enumerate(networks,1):w.writerow([i,title,target,' OR '.join(' AND '.join(p) for p in paths),preset[0] if preset else ''])
 schema=E.XMLSchema(E.parse(str(ROOT/'schema/tc6_xml_v201.xsd')))
 doc=E.parse(str(plc/'Star_Delta_PLCopen_v201.xml'))
 schema.assertValid(doc);print('PLCopen official TC6 v2.01 XSD PASS')
 for p in plc.glob('*.xml'):
  root=E.parse(str(p));ns={'p':root.getroot().nsmap[None]};ids=root.xpath('//p:LD/*/@localId',namespaces=ns);refs=root.xpath('//p:LD//p:connection/@refLocalId',namespaces=ns)
  assert len(ids)==len(set(ids)) and set(refs)<=set(ids)
  print(p.name,'unique IDs',len(ids),'resolved connections',len(refs),'contacts',len(root.xpath('//p:LD/p:contact',namespaces=ns)),'coils',len(root.xpath('//p:LD/p:coil',namespaces=ns)),'TON',len(root.xpath('//p:LD/p:block[@typeName="TON"]',namespaces=ns)))
