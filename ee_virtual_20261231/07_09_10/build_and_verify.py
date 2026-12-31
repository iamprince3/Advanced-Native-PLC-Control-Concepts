#!/usr/bin/env python3
"""Build three educational PLCopen LD source candidates; run independent Boolean scan tests."""
from pathlib import Path
import csv, json, random, hashlib, shutil, zipfile, html
from lxml import etree as ET

ROOT=Path(__file__).resolve().parent
SCHEMA=ROOT/'schema/tc6_xml_v201.xsd'
if not SCHEMA.exists():
    SCHEMA.parent.mkdir(exist_ok=True)
    shutil.copyfile(ROOT.parent/'STAR_DELTA_LD_20261231/schema/tc6_xml_v201.xsd', SCHEMA)
schema=ET.XMLSchema(ET.parse(str(SCHEMA)))
NS='http://www.plcopen.org/xml/tc6_0201'
XHTML='http://www.w3.org/1999/xhtml'
def add(e,n,txt=None,**attrs):
    d=ET.SubElement(e,f'{{{NS}}}{n}',{k:str(v) for k,v in attrs.items()})
    if txt is not None:d.text=txt
    return d

def R(title,dest,*paths): return (title,dest,[p.split() for p in paths])
def common():
    return [
      R('Healthy reset acceptance','Reset_OK','Reset_PB !Trip !Start_PB !Stop_PB !Run'),
      R('Fault lockout latch','Fault','Trip','Fault !Reset_OK'),
      R('Run permissive; stop and reset dominant','Permit','!Fault !Stop_PB !Reset_PB !Trip'),
      R('Start accepted only after release while idle','Start_Accepted','Start_PB Start_Armed Permit !Run'),
      R('Run seal in','Run','Permit Run','Permit Start_Accepted'),
      R('Arm next start only when stopped and released','Start_Armed','Permit !Start_PB !Run'),
    ]

load_inputs={
 'Start_PB':False,'Stop_PB':False,'Reset_PB':False,'Sim_DataValid':True,
 'Sim_EStop_OK':True,'Demand_High':False,'Demand_Low':True,'Restore_PB':False,
}
load=[
 R('Trip on invalid data, unsafe permissive or contradictory demand bands','Trip','!Sim_DataValid','!Sim_EStop_OK','Demand_High Demand_Low'),
 *common(),
 R('Restore button rising edge','Restore_Edge','Restore_PB !Prev_Restore'),
 R('Remember restore button','Prev_Restore','Restore_PB'),
 R('Snapshot first priority shed state','Old_Shed1','Shed1'),
 R('Snapshot lowest priority shed state','Old_Shed2','Shed2'),
 R('Permit a fresh restoration only when demand low','Can_Restore','Run Demand_Low !Demand_High Restore_Edge !Start_Accepted'),
 R('Restore priority 1 before priority 2','Restore_1','Can_Restore Old_Shed1'),
 R('Permit second restoration only when priority 1 was already restored','Restore_2','Can_Restore !Old_Shed1 Old_Shed2'),
 R('Shed priority 1 after priority 2 under persistent peak; default shed','Shed1','!Run','Run Demand_High Old_Shed2','Run Old_Shed1 !Restore_1'),
 R('Shed lowest priority first; default shed','Shed2','!Run','Run Demand_High','Run Old_Shed2 !Restore_2'),
 R('Critical virtual load service','Q_Critical','Run'),
 R('Priority 1 virtual service','Q_Load1','Run !Shed1'),
 R('Priority 2 service requires priority 1','Q_Load2','Run !Shed1 !Shed2'),
 R('Peak alarm','Peak_Alarm','Run Demand_High'),
 R('At least one optional load shed','Shed_Alarm','Run Shed1','Run Shed2'),
 R('Ready indicator','Ready','Permit !Run Start_Armed'),
]
sub_inputs={'Sim_DataValid':True,'Sim_Bus_OK':True}
sub=[]
for k in ('A','B'):
    sub_inputs.update({f'{i}_{k}':False for i in ('Close_PB','Open_PB','Reset_PB','Sim_OC','Sim_EF','Sim_Weld','Sim_FailClose')})
    n=lambda s:f'{s}_{k}'
    def rr(title,dest,*paths):
        return R(f'Feeder {k}: '+title,n(dest),*paths)
    sub += [
      rr('Virtual feedback from prior output and injected faults','FB_Closed',f'{n("Q_Close")} !{n("Sim_FailClose")}',n('Sim_Weld')),
      rr('Detect disagreement between command and modeled feedback','Mismatch',f'{n("Q_Close")} !{n("FB_Closed")}',f'!{n("Q_Close")} {n("FB_Closed")}'),
      rr('Latched isolation demand sources','Trip','!Sim_DataValid','!Sim_Bus_OK',n('Sim_OC'),n('Sim_EF'),n('Mismatch')),
      rr('Accept reset only with healthy open feeder and released close command','Reset_OK',f'{n("Reset_PB")} !{n("Trip")} !{n("Close_PB")} !{n("Open_PB")} !{n("Q_Close")} !{n("FB_Closed")}'),
      rr('Fault lockout or retained fault','Lockout',n('Trip'),f'{n("Lockout")} !{n("Reset_OK")}'),
      rr('Permit excludes trip, open and reset','Permit',f'!{n("Trip")} !{n("Lockout")} !{n("Open_PB")} !{n("Reset_PB")}'),
      rr('Fresh manual close grant','Close_Accepted',f'{n("Permit")} {n("Armed")} {n("Close_PB")} !{n("Q_Close")} !{n("FB_Closed")}'),
      rr('Virtual close command seal in; fault/open dominant','Q_Close',f'{n("Permit")} {n("Q_Close")}',f'{n("Permit")} {n("Close_Accepted")}'),
      rr('Arm only when open, confirmed and close button released','Armed',f'{n("Permit")} !{n("Close_PB")} !{n("Q_Close")} !{n("FB_Closed")}'),
      rr('Isolation confirmed by off command and off feedback','Isolated',f'!{n("Q_Close")} !{n("FB_Closed")}'),
      rr('Open command but modeled feedback indicates closed','Isolation_Unconfirmed',f'!{n("Q_Close")} {n("FB_Closed")}'),
      rr('Closed status requires command and feedback','Closed_Confirmed',f'{n("Q_Close")} {n("FB_Closed")}'),
    ]
sub += [R('Global alarm aggregation','Station_Alarm','Lockout_A','Lockout_B','Isolation_Unconfirmed_A','Isolation_Unconfirmed_B')]

micro_inputs={
 'Start_PB':False,'Stop_PB':False,'Reset_PB':False,'Sim_DataValid':True,
 'Sim_EStop_OK':True,'Sim_PV_Available':False,'Sim_Grid_Available':False,
 'Sim_Battery_Available':False,'Sim_SOC_OK':False,'Demand_Critical':True,'Demand_Optional':False
}
micro=[
 R('Trip on invalid telemetry or unsafe simulated permissive','Trip','!Sim_DataValid','!Sim_EStop_OK'),
 *common(),
 R('PV allocation of one normalized virtual energy unit','Q_PV','Run Demand_Critical Sim_PV_Available'),
 R('Support requested for critical deficit or optional demand','Need_Support','Run Demand_Critical !Q_PV','Run Demand_Critical Demand_Optional'),
 R('Grid virtual support allocation preferred when available','Q_Grid','Need_Support Sim_Grid_Available'),
 R('Battery allocation only when grid unavailable and battery SOC valid','Q_Battery','Need_Support !Sim_Grid_Available Sim_Battery_Available Sim_SOC_OK'),
 R('One virtual support unit present','Support','Q_Grid','Q_Battery'),
 R('Critical served by either PV or selected support','Critical_Served','Q_PV','Support'),
 R('Optional served only when both one-unit allocations available','Optional_Served','Q_PV Support Demand_Optional'),
 R('Critical unmet demand','Critical_Unmet','Run Demand_Critical !Critical_Served'),
 R('Optional denied if requested but not served','Optional_Unmet','Run Demand_Optional !Optional_Served'),
 R('Balance check: zero, one or two units in equals units out','Balance_OK','!Q_PV !Support !Critical_Served !Optional_Served','Q_PV !Support Critical_Served !Optional_Served','!Q_PV Support Critical_Served !Optional_Served','Q_PV Support Critical_Served Optional_Served'),
 R('Alarm if demand unmet','Demand_Alarm','Critical_Unmet','Optional_Unmet'),
 R('Ready status','Ready','Permit !Run Start_Armed'),
]
projects={
 '07_Load_Shedding':{
 'title':'Automated Load Shedding and Peak Demand','inputs':load_inputs,'rungs':load,'initial':{'Shed1':True,'Shed2':True},
 'outputs':['Q_Critical','Q_Load1','Q_Load2','Shed1','Shed2','Peak_Alarm','Shed_Alarm','Fault','Ready'],
 'process':['Simulated demand bands','Priority decision / latch','Critical + priority 1 + priority 2'],
 'overview':'Non-essential virtual loads are admitted only by a fresh restore request when the low-demand band is true. The lower priority load is shed first; sustained high demand then sheds priority 1. Critical load is available while the model is in its enabled, healthy state.',
 'semantics':'Demand_High and Demand_Low are abstract, mutually exclusive upstream measurement bands; both false is a dead band. No physical current, power or relay setpoint. A high-demand scan drops priority 2, a second persistent-high scan drops priority 1. Low demand never automatically reconnects loads; each released/repressed Restore_PB restores the next load in priority order.',
 'cases':'startup with optional loads shed; ordered manual recovery; staged peak shedding; no re-energization on demand recovery without fresh restore; trip/reset/held-start inhibit; contradictory demand data fails safe.'
 },
 '09_Feeder_Isolation':{
 'title':'Substation Fault Detection and Feeder Isolation','inputs':sub_inputs,'rungs':sub,'initial':{},
 'outputs':[f'{s}_{k}' for k in ('A','B') for s in ('Q_Close','FB_Closed','Lockout','Isolated','Isolation_Unconfirmed','Closed_Confirmed')]+['Station_Alarm'],
 'process':['Simulated feeder A and B fault bits','Independent lockout / manual reset','Virtual isolation and feedback status'],
 'overview':'Two independent logical feeder objects. Earth-fault and overcurrent inputs are fictional Boolean conditions, not real overcurrent settings. A local fault removes only its own virtual close command; healthy other feeder can stay enabled. Shared bus/telemetry failure stops both.',
 'semantics':'Simulated feedback is sampled from the previous scan command and injected Sim_Weld/Sim_FailClose. On a trip, command opens immediately; modeled feedback may be one scan behind. Isolation is never asserted while feedback is closed. Reset must be healthy/open and close released; no automatic reclosure on fault clear or bus recovery.',
 'cases':'both independent manual closes; feeder A earth fault and B remains closed; fault clears without restart; reset then fresh close; welded feedback refuses isolation/reset; loss of shared bus opens both.'
 },
 '10_Microgrid_EMS':{
 'title':'SCADA-Style Smart Microgrid Energy Management','inputs':micro_inputs,'rungs':micro,'initial':{},
 'outputs':['Q_PV','Q_Grid','Q_Battery','Critical_Served','Optional_Served','Critical_Unmet','Optional_Unmet','Balance_OK','Demand_Alarm','Fault','Ready'],
 'process':['Simulated PV, grid, battery and demand','Virtual dispatch / SOC permission','Critical then optional / balance'],
 'overview':'A normalized-energy educational dispatch model, not physical source paralleling. PV may provide one virtual energy unit; either grid OR battery can provide a second support unit. Critical demand takes priority; optional demand requires two available units.',
 'semantics':'Source bits are virtual allocations, not relay commands. Grid has priority over battery for support; battery needs availability and a Boolean SOC permissive. A critical request enables allocation; optional alone is denied. Source totals equal served totals for every scan; no real kW, SOC percentage or grid synchronization is used.',
 'cases':'PV only critical; PV + grid optional; grid loss switches virtual support to eligible battery; all sources unavailable; bad telemetry fail state; held-start release required; exhaustive source/availability/demand combinations.'
 }
}

def defaults(p):
    d=dict(p['inputs'])
    for _,dst,paths in p['rungs']:
        if dst in p['inputs']:raise ValueError('rung writes input '+dst)
        d.setdefault(dst,False)
    d.update(p['initial'])
    assert all((t.lstrip('!') in d) for _,_,paths in p['rungs'] for path in paths for t in path)
    assert len([x[1] for x in p['rungs']])==len(set(x[1] for x in p['rungs']))
    return d

def generate_xml(name,p,ns=NS,codesys=False):
    def mk(parent,tag,txt=None,**attrs):
        el=ET.SubElement(parent,f'{{{ns}}}{tag}',{k:str(v) for k,v in attrs.items()})
        if txt is not None:el.text=txt
        return el
    root=ET.Element(f'{{{ns}}}project',nsmap={None:ns})
    mk(root,'fileHeader',companyName='Educational virtual simulation',productName='PLCopen LD source candidate',productVersion='1.0',creationDateTime='2026-12-31T00:00:00Z')
    ch=mk(root,'contentHeader',name=name);c=mk(ch,'coordinateInfo')
    for typ in ('fbd','ld','sfc'):mk(mk(c,typ),'scaling',x=1,y=1)
    types=mk(root,'types');mk(types,'dataTypes');pou=mk(mk(types,'pous'),'pou',name='PLC_PRG',pouType='program')
    var=mk(mk(pou,'interface'),'localVars')
    for tag,val in defaults(p).items():
        v=mk(var,'variable',name=tag);mk(mk(v,'type'),'BOOL');mk(mk(v,'initialValue'),'simpleValue',value='TRUE' if val else 'FALSE')
    ld=mk(mk(pou,'body'),'LD')
    rail=mk(ld,'leftPowerRail',localId=0);mk(rail,'position',x=0,y=0);mk(rail,'connectionPointOut',formalParameter='none')
    counter=1;ends=[];y=150
    for order,(title,dest,paths) in enumerate(p['rungs'],1):
        com=mk(ld,'comment',localId=counter,height=24,width=1000);counter+=1
        mk(com,'position',x=8,y=y-31);ct=mk(com,'content');ET.SubElement(ct,f'{{{XHTML}}}xhtml',nsmap={None:XHTML}).text=f'{order:02d} | {title}'
        branchend=[]
        for i,path in enumerate(paths):
            prev=0
            for j,tag in enumerate(path):
                nid=counter;counter+=1
                cn=mk(ld,'contact',localId=nid,negated='true' if tag.startswith('!') else 'false',storage='none',edge='none')
                mk(cn,'position',x=40+j*135,y=y+i*48)
                mk(mk(cn,'connectionPointIn'),'connection',refLocalId=prev);mk(cn,'connectionPointOut');mk(cn,'variable',tag.lstrip('!'));prev=nid
            branchend.append(prev)
        nid=counter;counter+=1;coil=mk(ld,'coil',localId=nid,negated='false',storage='none',executionOrderId=order)
        mk(coil,'position',x=40+max(map(len,paths))*135,y=y);ci=mk(coil,'connectionPointIn')
        for prev in branchend:mk(ci,'connection',refLocalId=prev)
        mk(coil,'connectionPointOut');mk(coil,'variable',dest);ends.append(nid);y+=max(150,len(paths)*48+70)
    rr=mk(ld,'rightPowerRail',localId=counter);mk(rr,'position',x=1150,y=0)
    for end in ends:mk(mk(rr,'connectionPointIn'),'connection',refLocalId=end)
    if codesys:
        data=mk(mk(pou,'addData'),'data',name='http://www.3s-software.com/plcopenxml/interfaceasplaintext',handleUnknown='implementation')
        item=mk(data,'InterfaceAsPlainText')
        xh=ET.SubElement(item,f'{{{XHTML}}}xhtml',nsmap={None:XHTML})
        xh.text='PROGRAM PLC_PRG\nVAR\n'+''.join(f'    {tag} : BOOL := {"TRUE" if val else "FALSE"};\n' for tag,val in defaults(p).items())+'END_VAR'
    mk(mk(root,'instances'),'configurations')
    return ET.ElementTree(root)

def write_csv(path,header,rows):
    with path.open('w',newline='',encoding='utf-8') as f:
       w=csv.writer(f);w.writerow(header);w.writerows(rows)

def get_graph(path):
    tree=ET.parse(str(path));ns=tree.getroot().nsmap[None]
    ld=tree.find(f'.//{{{ns}}}LD');elements={int(e.get('localId')):e for e in ld if e.get('localId') is not None}
    coils=sorted((e for e in ld if ET.QName(e).localname=='coil'),key=lambda n:int(n.get('executionOrderId')))
    vars={v.get('name'):v.find(f'{{{ns}}}initialValue/{{{ns}}}simpleValue').get('value')=='TRUE' for v in tree.findall(f'.//{{{ns}}}localVars/{{{ns}}}variable')}
    assert len(elements)==len(set(elements));assert all(e.find(f'{{{ns}}}variable').text in vars for e in ld if ET.QName(e).localname in ('contact','coil'))
    def scan(state,inputs):
      state.update(inputs)
      def links(e):return [int(c.get('refLocalId')) for c in e.findall(f'{{{ns}}}connectionPointIn/{{{ns}}}connection')]
      def val(n):
          e=elements[n]; typ=ET.QName(e).localname
          if typ=='leftPowerRail':return True
          assert typ=='contact'
          power=any(val(k) for k in links(e))
          bit=state[e.find(f'{{{ns}}}variable').text]
          return power and (not bit if e.get('negated')=='true' else bit)
      for coil in coils:state[coil.find(f'{{{ns}}}variable').text]=any(val(n) for n in links(coil))
      return state
    return vars,scan,len(coils)

# Independent direct state models. These do not read network definitions or XML.
def ref_common(s,i,trip):
    fault=trip or (s.get('Fault',False) and not(i['Reset_PB'] and not trip and not i['Start_PB'] and not i['Stop_PB'] and not s.get('Run',False)))
    permit=not(fault or i['Stop_PB'] or i['Reset_PB'] or trip)
    accepted=permit and i['Start_PB'] and s.get('Start_Armed',False) and not s.get('Run',False)
    run=permit and (s.get('Run',False) or accepted)
    arm=permit and not i['Start_PB'] and not run
    s.update(Fault=fault,Run=run,Start_Armed=arm,Ready=arm and permit and not run)
    return run,accepted

def ref_load(s,i):
    trip=not i['Sim_DataValid'] or not i['Sim_EStop_OK'] or (i['Demand_High'] and i['Demand_Low'])
    run,accepted=ref_common(s,i,trip)
    edge=i['Restore_PB'] and not s.get('Prev_Restore',False)
    s['Prev_Restore']=i['Restore_PB']
    a,b=s.get('Shed1',True),s.get('Shed2',True)
    if not run:a2,b2=True,True
    elif i['Demand_High']:a2,b2=a or b,True
    elif i['Demand_Low'] and edge and not accepted:
       a2,b2=(False,b) if a else (a,False)
    else:a2,b2=a,b
    s.update(Shed1=a2,Shed2=b2,Q_Critical=run,Q_Load1=run and not a2,Q_Load2=run and not a2 and not b2,Peak_Alarm=run and i['Demand_High'],Shed_Alarm=run and (a2 or b2))
    return s

def ref_sub(s,i):
    for k in ('A','B'):
      get=lambda name:s.get(f'{name}_{k}',False)
      inp=lambda name:i[f'{name}_{k}']
      q0=get('Q_Close'); feedback=(q0 and not inp('Sim_FailClose')) or inp('Sim_Weld')
      trip=not(i['Sim_DataValid'] and i['Sim_Bus_OK']) or inp('Sim_OC') or inp('Sim_EF') or q0!=feedback
      reset=inp('Reset_PB') and not trip and not(inp('Close_PB') or inp('Open_PB') or q0 or feedback)
      lockout=trip or (get('Lockout') and not reset)
      permit=not(trip or lockout or inp('Open_PB') or inp('Reset_PB'))
      q=permit and (q0 or (get('Armed') and inp('Close_PB') and not q0 and not feedback))
      arm=permit and not(inp('Close_PB') or q or feedback)
      fields={'Q_Close':q,'FB_Closed':feedback,'Lockout':lockout,'Armed':arm,'Isolated':not(q or feedback),'Isolation_Unconfirmed':not q and feedback,'Closed_Confirmed':q and feedback}
      s.update({f'{key}_{k}':v for key,v in fields.items()})
    s['Station_Alarm']=any(s[f'{x}_{k}'] for x in ('Lockout','Isolation_Unconfirmed') for k in ('A','B'))
    return s

def ref_micro(s,i):
    run,_=ref_common(s,i,not(i['Sim_DataValid'] and i['Sim_EStop_OK']))
    pv=grid=batt=False;critical=optional=False
    if run and i['Demand_Critical']:
        # allocate normalized tokens in priority order, not electrical calculations
        tokens=[]
        if i['Sim_PV_Available']:tokens.append('PV')
        if len(tokens)<(2 if i['Demand_Optional'] else 1):
            if i['Sim_Grid_Available']:tokens.append('grid')
            elif i['Sim_Battery_Available'] and i['Sim_SOC_OK']:tokens.append('battery')
        pv='PV' in tokens;grid='grid' in tokens;batt='battery' in tokens
        critical=len(tokens)>=1;optional=i['Demand_Optional'] and len(tokens)>=2
    cu=run and i['Demand_Critical'] and not critical
    ou=run and i['Demand_Optional'] and not optional
    s.update(Q_PV=pv,Q_Grid=grid,Q_Battery=batt,Critical_Served=critical,Optional_Served=optional,Critical_Unmet=cu,Optional_Unmet=ou,Balance_OK=sum((pv,grid,batt))==sum((critical,optional)),Demand_Alarm=cu or ou)
    return s

def make_scenarios(name):
    # Each test is a full virtual input update per simulated scan, maintained if not explicitly changed.
    if name.startswith('07'):
      return [
      ('start and ordered manual restore',[
       ({},{}),({'Start_PB':True},{'Q_Critical':True,'Q_Load1':False,'Q_Load2':False}),({'Start_PB':False,'Restore_PB':True},{'Q_Load1':True,'Q_Load2':False}),({'Restore_PB':False},{}),({'Restore_PB':True},{'Q_Load1':True,'Q_Load2':True})]),
      ('staged peak and no auto restore',[
       ({},{}),({'Start_PB':True},{}),({'Start_PB':False,'Restore_PB':True},{}),({'Restore_PB':False},{}),({'Restore_PB':True},{}),({'Restore_PB':False,'Demand_High':True,'Demand_Low':False},{'Q_Load1':True,'Q_Load2':False}),({}, {'Q_Load1':False,'Q_Load2':False,'Q_Critical':True}),({'Demand_High':False,'Demand_Low':True},{'Q_Load1':False,'Q_Load2':False})]),
      ('trip reset and held start',[
       ({},{}),({'Start_PB':True},{'Q_Critical':True}),({'Sim_EStop_OK':False},{'Fault':True,'Q_Critical':False}),({'Sim_EStop_OK':True,'Reset_PB':True},{'Fault':True}),({'Start_PB':False},{'Fault':False,'Q_Critical':False}),({'Reset_PB':False},{}),({'Start_PB':True},{'Q_Critical':True})]),
      ('contradictory measurement fails safe',[({},{}),({'Start_PB':True},{}),({'Demand_High':True,'Demand_Low':True},{'Fault':True,'Q_Critical':False})]),
      ('stop dominates restore',[({},{}),({'Start_PB':True},{}),({'Start_PB':False,'Stop_PB':True,'Restore_PB':True},{'Q_Critical':False,'Q_Load1':False,'Q_Load2':False})])]
    if name.startswith('09'):
      return [
      ('selective feeder A earth fault',[
       ({},{}),({'Close_PB_A':True,'Close_PB_B':True},{'Q_Close_A':True,'Q_Close_B':True}),({'Close_PB_A':False,'Close_PB_B':False},{'Closed_Confirmed_A':True,'Closed_Confirmed_B':True}),({'Sim_EF_A':True},{'Q_Close_A':False,'Q_Close_B':True,'Lockout_A':True,'Isolation_Unconfirmed_A':True}),({}, {'Isolated_A':True,'Closed_Confirmed_B':True}),({'Sim_EF_A':False},{'Lockout_A':True,'Q_Close_A':False})]),
      ('manual reset and fresh close',[
       ({},{}),({'Sim_OC_A':True},{'Lockout_A':True}),({'Sim_OC_A':False,'Close_PB_A':True,'Reset_PB_A':True},{'Lockout_A':True}),({'Close_PB_A':False},{'Lockout_A':False}),({'Reset_PB_A':False},{}),({'Close_PB_A':True},{'Q_Close_A':True})]),
      ('welded feeder isolation remains unconfirmed',[({},{}),({'Sim_Weld_A':True},{'Lockout_A':True,'Isolation_Unconfirmed_A':True,'Isolated_A':False}),({'Reset_PB_A':True},{'Lockout_A':True})]),
      ('failure to close trips',[({},{}),({'Close_PB_B':True},{'Q_Close_B':True}),({'Sim_FailClose_B':True},{'Lockout_B':True,'Q_Close_B':False})]),
      ('bus loss and manual recovery only',[({},{}),({'Close_PB_A':True,'Close_PB_B':True},{}),({'Sim_Bus_OK':False},{'Q_Close_A':False,'Q_Close_B':False}),({'Sim_Bus_OK':True},{'Lockout_A':True,'Lockout_B':True,'Q_Close_A':False,'Q_Close_B':False})])]
    return [
      ('PV-only critical service',[({'Sim_PV_Available':True},{}),({'Start_PB':True},{'Q_PV':True,'Critical_Served':True,'Optional_Served':False,'Balance_OK':True})]),
      ('PV plus grid then battery fallback',[({'Sim_PV_Available':True,'Sim_Grid_Available':True,'Demand_Optional':True,'Sim_Battery_Available':True,'Sim_SOC_OK':True},{}),({'Start_PB':True},{'Q_PV':True,'Q_Grid':True,'Q_Battery':False,'Optional_Served':True}),({'Start_PB':False,'Sim_Grid_Available':False},{'Q_Battery':True,'Q_Grid':False,'Optional_Served':True}),({'Sim_SOC_OK':False},{'Q_Battery':False,'Critical_Served':True,'Optional_Unmet':True,'Balance_OK':True})]),
      ('critical deficit with no source',[({},{}),({'Start_PB':True},{'Critical_Unmet':True,'Balance_OK':True})]),
      ('invalid telemetry trips and blocks held start',[({'Sim_Grid_Available':True},{}),({'Start_PB':True},{'Q_Grid':True}),({'Sim_DataValid':False},{'Q_Grid':False,'Fault':True}),({'Sim_DataValid':True,'Reset_PB':True},{'Fault':True,'Q_Grid':False})]),
      ('optional alone denied',[({'Demand_Critical':False,'Demand_Optional':True,'Sim_PV_Available':True,'Sim_Grid_Available':True},{}),({'Start_PB':True},{'Q_PV':False,'Q_Grid':False,'Critical_Served':False,'Optional_Unmet':True,'Balance_OK':True})])]
    
def verify(name,p,path,alt):
    base,scan,count=get_graph(path);base2,scan2,count2=get_graph(alt)
    assert base==base2 and count==count2==len(p['rungs'])
    ref=ref_load if name.startswith('07') else ref_sub if name.startswith('09') else ref_micro
    logs=[];checks=0;directed=0;equiv=0
    def step(test,index,actual,altstate,reference,inp,expected=None,record=True):
      nonlocal checks,equiv
      scan(actual,inp);scan2(altstate,inp);ref(reference,inp)
      assert actual==altstate,(name,test,index,'0200 and 0201 differ')
      equiv+=len(actual)
      # all observable values expected from independent imperative state model
      for tag in p['outputs']:
        checks+=1
        assert actual[tag]==reference[tag],(name,test,index,tag,actual[tag],reference[tag],inp)
      if expected:
        for tag,val in expected.items():
          checks+=1
          assert actual[tag]==val,(name,test,index,tag,val,actual[tag],inp)
      if name.startswith('07'):
        assert not actual['Q_Load2'] or actual['Q_Load1']
        assert actual['Q_Critical'] or not(actual['Q_Load1'] or actual['Q_Load2'])
        if actual['Fault']:assert not (actual['Q_Critical'] or actual['Q_Load1'] or actual['Q_Load2'])
      elif name.startswith('09'):
        for k in ('A','B'):
          assert not actual[f'Lockout_{k}'] or not actual[f'Q_Close_{k}']
          assert not actual[f'Isolated_{k}'] or not actual[f'FB_Closed_{k}']
      else:
        assert not(actual['Q_Grid'] and actual['Q_Battery'])
        assert sum(actual[x] for x in ('Q_PV','Q_Grid','Q_Battery'))==sum(actual[x] for x in ('Critical_Served','Optional_Served'))
        assert actual['Balance_OK']
        assert not actual['Optional_Served'] or actual['Critical_Served']
      checks+=1 # one invariant group per scan
      if record:logs.append([test,index,json.dumps(inp,sort_keys=True),json.dumps({x:int(actual[x]) for x in p['outputs']},sort_keys=True),'PASS'])
    for test,sequence in make_scenarios(name):
      actual=base.copy();altstate=base.copy();reference=base.copy();inp=p['inputs'].copy()
      for idx,(changes,expect) in enumerate(sequence):
        inp.update(changes);step(test,idx,actual,altstate,reference,inp,expect);directed+=1
    rng=random.Random(20261231+count);actual=base.copy();altstate=base.copy();reference=base.copy();inp=p['inputs'].copy()
    for idx in range(3000):
      # Frequent normal operation plus intermittent source/permissive and command injection.
      for tag in inp:
        if rng.random()<0.14:inp[tag]=not inp[tag]
      step('seeded_sequence',idx,actual,altstate,reference,inp,record=True)
    exhaustive=0
    if name.startswith('10'):
      import itertools
      flags=['Sim_PV_Available','Sim_Grid_Available','Sim_Battery_Available','Sim_SOC_OK','Demand_Critical','Demand_Optional']
      for combo in itertools.product((False,True),repeat=len(flags)):
        actual=base.copy();altstate=base.copy();reference=base.copy();inp=p['inputs'].copy();inp.update(dict(zip(flags,combo)))
        step('all_64_source_demand_combinations',0,actual,altstate,reference,inp,record=False)
        inp['Start_PB']=True;step('all_64_source_demand_combinations',1,actual,altstate,reference,inp,record=True);exhaustive+=1
    return dict(networks=count,directed_scenarios=len(make_scenarios(name)),directed_scans=directed,random_scans=3000,exhaustive_combinations=exhaustive,reference_assertions=checks,candidate_variable_equivalences=equiv,xml_schema='PASS - PLCopen 2.01 XSD',native_codesys='NOT RUN',result='PASS'),logs

def draw_svg(path,p):
    names=p['process'];colors=['#124762','#126e78','#1f7351']
    blocks='';arrow=''
    for i,(name,color) in enumerate(zip(names,colors)):
      x=25+315*i
      from textwrap import wrap
      lines=wrap(name,26)
      blocks+=f'<rect x="{x}" y="64" width="270" height="122" rx="13" fill="{color}"/>'
      for j,line in enumerate(lines):
          blocks+=f'<text x="{x+135}" y="{125-(len(lines)-1)*12+j*24}" text-anchor="middle" font-family="Arial,sans-serif" font-size="18" fill="#ffffff">{html.escape(line)}</text>'
      if i<2:arrow+=f'<path d="M{x+273} 125 H{x+310}" stroke="#526171" stroke-width="4" marker-end="url(#ar)"/>'
    path.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="930" height="242" viewBox="0 0 930 242"><defs><marker id="ar" markerWidth="12" markerHeight="12" refX="7" refY="3" orient="auto"><path d="M0 0 L7 3 L0 6 Z" fill="#526171"/></marker></defs><rect width="930" height="242" fill="#f5f8fb"/><text x="25" y="34" font-family="Arial" font-size="18" font-weight="bold" fill="#142a40">EDUCATIONAL SIMULATION ONLY · LOGICAL FLOW</text>{blocks}{arrow}<text x="25" y="220" font-family="Arial" font-size="14" fill="#526171">No physical wiring, electrical relay settings, hardware validation or mains switching.</text></svg>')
def hmi_svg(path,p,inputs,outputs):
    # Static HMI layout schematic shows bindings, not claimed native UI screenshots.
    def col(tags,x,kind):
      ret=''
      for k,t in enumerate(tags):
        y=94+40*k
        ret+=f'<rect x="{x}" y="{y}" width="420" height="33" rx="4" fill="#eaf1f7" stroke="#aac2d5"/><text x="{x+9}" y="{y+20}" font-family="Arial" font-size="13" fill="#16324a">{html.escape("PLC_PRG."+t)}</text><text x="{x+350}" y="{y+20}" font-family="Arial" font-size="12" fill="#536478">{kind}</text>'
      return ret
    h=145+40*max(len(inputs),len(outputs))
    path.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="930" height="{h}"><rect width="930" height="{h}" fill="#fafcff"/><text x="24" y="30" font-family="Arial" font-size="23" font-weight="bold" fill="#143851">{html.escape(p["title"])}</text><text x="24" y="53" font-family="Arial" font-size="14" fill="#b44e28">HMI WIDGET PLAN · NOT A NATIVE CODESYS SCREENSHOT</text><text x="24" y="80" font-family="Arial" font-weight="bold" font-size="15">SIMULATION INPUTS</text><text x="474" y="80" font-family="Arial" font-weight="bold" font-size="15">READ-ONLY STATUS / ALARMS</text>{col(inputs,24,"R/W")}{col(outputs,474,"R/O")}</svg>')
def report(path,name,p,stats):
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_LEFT
    from reportlab.lib.pagesizes import A4
    styles=getSampleStyleSheet();styles.add(ParagraphStyle(name='Kicker',fontName='Helvetica-Bold',fontSize=10,textColor=colors.HexColor('#126e78'),spaceAfter=10));styles.add(ParagraphStyle(name='SmallBody',parent=styles['BodyText'],fontSize=10.2,leading=15,spaceAfter=7));styles['Title'].fontSize=22;styles['Title'].leading=27;styles['Title'].alignment=TA_LEFT;styles['Title'].textColor=colors.HexColor('#17354c');styles['Heading2'].spaceBefore=9;styles['Heading2'].textColor=colors.HexColor('#17354c')
    flow=[Paragraph('ELECTRICAL ENGINEERING / VIRTUAL PLC PROJECT '+name[:2],styles['Kicker']),Paragraph(p['title'],styles['Title']),Paragraph('CODESYS 3.5.22.50 target • PLCopen LD source candidate • 31 December 2026',styles['SmallBody'])]
    flow += [Paragraph('Control concept',styles['Heading2']),Paragraph(html.escape(p['overview']),styles['SmallBody']),Paragraph('Model and scan semantics',styles['Heading2']),Paragraph(html.escape(p['semantics']),styles['SmallBody']),Paragraph('Verification evidence',styles['Heading2'])]
    table=[['Measure','Observed']]
    for key in ('networks','directed_scenarios','directed_scans','random_scans','exhaustive_combinations','reference_assertions','candidate_variable_equivalences','result'):table.append([key.replace('_',' ').title(),str(stats[key])])
    t=Table(table,colWidths=[215,275]);t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#124762')),('TEXTCOLOR',(0,0),(-1,0),colors.white),('FONTNAME',(0,0),(-1,0),'Helvetica-Bold'),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.HexColor('#edf4f7'),colors.white]),('FONTSIZE',(0,0),(-1,-1),9),('BOTTOMPADDING',(0,0),(-1,-1),6),('TOPPADDING',(0,0),(-1,-1),6)]));flow += [t,Spacer(1,10),Paragraph(html.escape(p['cases']),styles['SmallBody']),Paragraph('Limitations',styles['Heading2']),Paragraph('Official PLCopen 2.01 XSD validation and independent Boolean scan evaluation passed. The 2.00 variant uses a CODESYS-compatible declaration convention but native import, build, online runtime, HMI and physical equipment are <b>NOT RUN</b>. Do not connect any project to real electrical equipment; this is not a certified protection or switching design.',styles['SmallBody'])]
    SimpleDocTemplate(str(path),pagesize=A4,leftMargin=47,rightMargin=47,topMargin=40,bottomMargin=40,title=p['title']).build(flow)

summary={}
for name,p in projects.items():
    folder=ROOT/name;folder.mkdir(exist_ok=True)
    std=folder/'PLCopen_LD_v201.xml';alt=folder/'CODESYS_LD_Import_Candidate.xml'
    generate_xml(name,p).write(str(std),pretty_print=True,xml_declaration=True,encoding='UTF-8')
    schema.assertValid(ET.parse(str(std)))
    generate_xml(name,p,'http://www.plcopen.org/xml/tc6_0200',True).write(str(alt),pretty_print=True,xml_declaration=True,encoding='UTF-8')
    stats,logs=verify(name,p,std,alt);summary[name]=stats
    (folder/'Verification_Result.json').write_text(json.dumps(stats,indent=2)+'\n')
    write_csv(folder/'Actual_Reference_Test_Log.csv',['case','scan','simulated_inputs','observed_output_bits','result'],logs)
    write_csv(folder/'Network_Index.csv',['network','description','coil','logic'],[[i,t,d,' OR '.join(' AND '.join(q) for q in paths)] for i,(t,d,paths) in enumerate(p['rungs'],1)])
    allvars=defaults(p)
    write_csv(folder/'Tags_and_HMI.csv',['tag','type','default','role','access','binding','widget'],[[tag,'BOOL',str(val).upper(),'Simulation input' if tag in p['inputs'] else ('Status or alarm' if tag in p['outputs'] else 'Internal state'),'R/W simulation only' if tag in p['inputs'] else 'Read only',f'PLC_PRG.{tag}','Momentary pushbutton' if tag.endswith('_PB') or '_PB_' in tag else 'Toggle switch' if tag in p['inputs'] else 'Status lamp' if tag in p['outputs'] else 'None'] for tag,val in allvars.items()])
    write_csv(folder/'HMI_Widget_Plan.csv',['binding','role','x','y','width','height'],[[f'PLC_PRG.{t}',role,x,94+40*j,420,33] for tags,role,x in ((p['inputs'],'simulation input',24),(p['outputs'],'read-only status',474)) for j,t in enumerate(tags)])
    (folder/'README.md').write_text(f"# {p['title']}\n\n**Educational simulation only**. Target CODESYS Control Win V3 x64 3.5.22.50. Native import, compile, runtime, HMI and hardware NOT RUN.\n\n{p['overview']}\n\n{p['semantics']}\n\n## Source and use\n- Import CODESYS_LD_Import_Candidate.xml into a new empty CODESYS simulation project. If rejected, use PLCopen_LD_v201.xml or reconstruct from Network_Index.csv. Do not overwrite an existing PLC_PRG. Inspect rung order and ensure all tags are unaddressed simulation variables. A blank virtual project can use one cyclic task; actual target task setup/import validation remains pending.\n- Tags_and_HMI.csv and HMI_Widget_Plan.csv document bindings; HMI_Layout_Plan.svg is a static design, not an actual CODESYS GUI screenshot.\n- Do not deploy to hardware. No I/O address, live electrical settings, wiring, physical protection validation or synchronization is supplied.\n- All values are Boolean fictional model states. Each scan executes coils in Network_Index order; prior-state and feedback semantics shown above.\n\n## Evidence\n```json\n{json.dumps(stats,indent=2)}\n```\nActual_Reference_Test_Log.csv records every directed and seeded randomized step, and for the microgrid every exhaustive combination after start. The full counts above come from executable build_and_verify.py; rerun to reproduce.\nNative CODESYS = NOT RUN.\n")
    draw_svg(folder/'Logical_Flow.svg',p);hmi_svg(folder/'HMI_Layout_Plan.svg',p,list(p['inputs']),p['outputs']);report(folder/'Technical_Report.pdf',name,p,stats)
    print(name,json.dumps(stats),flush=True)
(ROOT/'Verification_Summary.json').write_text(json.dumps(summary,indent=2)+'\n')
(ROOT/'README.md').write_text('# Three electrical PLC virtual projects\n\nSeparate PLCopen LD candidates for load shedding, feeder fault isolation and SCADA-style microgrid dispatch. No actual CODESYS native runtime, physical equipment, real switching, live relay protection or field deployment tested. Each project includes two XML variants, network list, HMI tag/widget plans, logical diagram, report and actual reference log. Rerun with Python 3, lxml and reportlab: python build_and_verify.py. All input/output variables are virtual BOOLs.\n')
