from pathlib import Path
from lxml import etree as E
import csv, random, json, hashlib, zipfile, datetime, shutil
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
ROOT=Path(__file__).resolve().parent
N='http://www.plcopen.org/xml/tc6_0201'; H='http://www.w3.org/1999/xhtml'; V='http://www.3s-software.com/plcopenxml/'
SCHEMA=ROOT/'tc6_xml_v201.xsd'
if not SCHEMA.exists(): shutil.copyfile(ROOT.parent/'STAR_DELTA_LD_20261231/schema/tc6_xml_v201.xsd',SCHEMA)
schema=E.XMLSchema(E.parse(str(SCHEMA)))
def sub(p,t,**kw):return E.SubElement(p,'{'+N+'}'+t,**{k:str(v) for k,v in kw.items()})
def txt(p,t,v):sub(p,t).text=v
def html(p,s):E.SubElement(p,'{'+H+'}xhtml',nsmap={None:H}).text=s
def vendor(p,n,c,s=None,plain=False):
    a=p.find('{'+N+'}addData')
    if a is None:a=sub(p,'addData')
    d=sub(a,'data',name=V+n,handleUnknown='implementation')
    e=E.SubElement(d,c,xmlns='') if plain else sub(d,c)
    if s is not None:e.text=s
    return e
def rung(out,title,*branches):return (out,title,[b.split() for b in branches])
common_in={'xEnable':'Virtual enable request','xStop':'Virtual stop command','xEStopSim':'Simulated emergency stop flag','xSensorOK':'Synthetic sensor-valid flag','xFeedbackFault':'Synthetic feedback discrepancy flag','xAck':'One-shot alarm acknowledgement button','xReset':'One-shot reset button'}
base_out={'xAckEdge':'Acknowledgement rising edge','xResetEdge':'Reset rising edge','xFaultNow':'Live virtual fault','xResetAllowed':'Reset permitted only stopped, acknowledged, healthy','xFaultLatched':'Latched fault; dominates outputs','xAcked':'Acknowledged latched fault','xPermit':'Virtual supervisory permission','xAckPrev':'Previous ack input','xResetPrev':'Previous reset input','xAlarmUnacked':'Unacknowledged alarm'}
configs={
 'APFC_Virtual_Panel':{
  'name':'APFC virtual demand selection panel','inputs':{'xDemandLow':'Fictional low reactive-demand class','xDemandHigh':'Fictional high reactive-demand class','xChangeAllowed':'Synthetic sequencing permission'},
  'outputs':{'xClassConflict':'Contradictory demand class','xBankLow':'Virtual low-class bank selection indicator','xBankHigh':'Virtual high-class bank selection indicator','xNoBank':'Neither simulated bank selected'},
  'fault': ['xClassConflict'], 'pre':[rung('xClassConflict','Mutually exclusive demand classes','xDemandLow xDemandHigh')],
  'post':[rung('xBankLow','Select low class only with permission','xPermit xChangeAllowed xDemandLow !xDemandHigh'),rung('xBankHigh','Select high class only with permission','xPermit xChangeAllowed xDemandHigh !xDemandLow'),rung('xNoBank','Neutral virtual indication','!xBankLow !xBankHigh')],
  'desc':'Two mutually exclusive virtual bank-pattern indicators model demand classification and permissive sequencing. No capacitance values, switching timings, protection or actual power equipment.'
 },
 'OLTC_Virtual_Transformer':{
  'name':'OLTC virtual transformer tap supervisor','inputs':{'xVLowSim':'Synthetic low voltage class','xVHighSim':'Synthetic high voltage class','xAtUpperSim':'Virtual upper position flag','xAtLowerSim':'Virtual lower position flag','xBusySim':'Virtual actuator in transition','xStepRequest':'Virtual request strobe'},
  'outputs':{'xVoltageConflict':'Contradictory voltage flags','xLimitConflict':'Contradictory endpoint flags','xStepEdge':'Step request rising edge','xStepPrev':'Previous step input','xRaise':'Single virtual increment command','xLower':'Single virtual decrement command','xNeutral':'No directional command'},
  'fault':['xVoltageConflict','xLimitConflict'],
  'pre':[rung('xVoltageConflict','Reject contradictory voltage classes','xVLowSim xVHighSim'),rung('xLimitConflict','Reject impossible endpoint flags','xAtUpperSim xAtLowerSim'),rung('xStepEdge','Step strobe rising edge','xStepRequest !xStepPrev')],
  'post':[rung('xRaise','Single-scan virtual increment','xPermit xStepEdge xVLowSim !xVHighSim !xBusySim !xAtUpperSim'),rung('xLower','Single-scan virtual decrement','xPermit xStepEdge xVHighSim !xVLowSim !xBusySim !xAtLowerSim'),rung('xNeutral','No virtual motion command','!xRaise !xLower'),rung('xStepPrev','Update step input memory','xStepRequest')],
  'desc':'One-shot simulated increment/decrement requests with synthetic voltage classes, busy flag and virtual endpoint guards. No transformer tap settings, protection, hardware interface or live operation.'
 },
 'RTC_LDR_Virtual_Streetlight':{
  'name':'RTC/LDR virtual street-light feeder','inputs':{'xRtcNight':'Synthetic RTC night window flag','xLdrDark':'Synthetic light sensor dark flag','xManualMode':'Virtual manual-mode selector','xManualOn':'Virtual manual lamp request'},
  'outputs':{'xDisagree':'RTC and light sensor disagree (advisory)','xAutoDemand':'Virtual auto lighting demand','xManualDemand':'Virtual manual lighting demand','xLampOn':'Virtual lamp on indication','xLampOff':'Virtual off indication'},
  'fault': [],'pre':[rung('xDisagree','Advisory disagreement','xRtcNight !xLdrDark','!xRtcNight xLdrDark')],
  'post':[rung('xAutoDemand','Auto demand requires agreement','!xManualMode xRtcNight xLdrDark'),rung('xManualDemand','Manual-mode virtual demand','xManualMode xManualOn'),rung('xLampOn','Virtual lamp command; permission dominates','xPermit xAutoDemand','xPermit xManualDemand'),rung('xLampOff','Virtual off indication','!xLampOn')],
  'desc':'Synthetic RTC/LDR flags, auto agreement, manual request and fault-priority supervisory behavior. No live street-light wiring, electrical protection or feeder deployment.'
 }}
def networks(k):
    c=configs[k]
    return [rung('xAckEdge','Acknowledge rising edge','xAck !xAckPrev'),rung('xResetEdge','Reset rising edge','xReset !xResetPrev')]+c['pre']+[rung('xFaultNow','Live virtual fault','xEStopSim','!xSensorOK','xFeedbackFault',*c['fault']),rung('xResetAllowed','Acknowledged reset while stopped and healthy','xResetEdge xAcked xFaultLatched !xFaultNow !xEnable'),rung('xFaultLatched','Fault latch dominates reset','xFaultNow','xFaultLatched !xResetAllowed'),rung('xAcked','Acknowledge only while alarm latched','xFaultLatched xAckEdge','xFaultLatched xAcked'),rung('xPermit','Virtual permission','xEnable !xStop !xFaultLatched !xFaultNow'),rung('xAlarmUnacked','Unacknowledged alarm indication','xFaultLatched !xAcked')]+c['post']+[rung('xAckPrev','Store acknowledge state after use','xAck'),rung('xResetPrev','Store reset state after use','xReset')]
def writecsv(path,heads,rows):
    with path.open('w',newline='',encoding='utf-8') as f:
        w=csv.writer(f);w.writerow(heads);w.writerows(rows)
def generate(k):
    c=configs[k]; out=ROOT/k;out.mkdir(exist_ok=True); ins=common_in|c['inputs']; outs=base_out|c['outputs']; rungs=networks(k)
    root=E.Element('{'+N+'}project',nsmap={None:N})
    stamp='2026-12-31T00:00:00'
    sub(root,'fileHeader',companyName='',productName='CODESYS',productVersion='CODESYS V3.5',creationDateTime=stamp)
    h=sub(root,'contentHeader',name=k+'.project',modificationDateTime=stamp); co=sub(h,'coordinateInfo')
    for a in ('fbd','ld','sfc'):sub(sub(co,a),'scaling',x=1,y=1)
    types=sub(root,'types');sub(types,'dataTypes');pous=sub(types,'pous');p=sub(pous,'pou',name='PLC_PRG',pouType='program')
    decl='PROGRAM PLC_PRG\nVAR\n'+''.join(f'    {s} : BOOL := FALSE; (* {d} *)\n' for s,d in (ins|outs).items())+'END_VAR'
    face=sub(p,'interface');grp=sub(face,'localVars')
    for s in ins|outs:
        v=sub(grp,'variable',name=s);sub(sub(v,'type'),'BOOL');sub(sub(v,'initialValue'),'simpleValue',value='false')
    html(vendor(grp,'interfaceasplaintext','InterfaceAsPlainText'),decl)
    ld=sub(sub(p,'body'),'LD');ld.append(E.Comment('ObjectVersion: LD1'))
    rail=sub(ld,'leftPowerRail',localId=0);sub(rail,'position',x=0,y=0);sub(rail,'connectionPointOut',formalParameter='none')
    ix=1; rows=[]; y=0
    for dest,title,bs in rungs:
        head=sub(ld,'vendorElement',localId=ix);ix+=1;sub(head,'position',x=0,y=y);html(sub(head,'alternativeText'),title);vendor(head,'fbdelementtype','ElementType','networktitle',plain=True)
        tails=[]
        for j,branch in enumerate(bs):
            prev=0
            for z,lit in enumerate(branch):
                neg=lit.startswith('!');name=lit.lstrip('!');assert name in (ins|outs)
                e=sub(ld,'contact',localId=ix,negated=str(neg).lower(),storage='none',edge='none');sub(e,'position',x=100+120*z,y=y+30+j*65)
                sub(sub(e,'connectionPointIn'),'connection',refLocalId=prev);sub(e,'connectionPointOut');txt(e,'variable',name);prev=ix;ix+=1
            tails.append(prev)
        e=sub(ld,'coil',localId=ix,negated='false',storage='none');sub(e,'position',x=100+120*max(map(len,bs)),y=y+30)
        cp=sub(e,'connectionPointIn')
        for v in tails:sub(cp,'connection',refLocalId=v)
        sub(e,'connectionPointOut');txt(e,'variable',dest);ix+=1
        rows.append((len(rows)+1,title,' OR '.join('('+' AND '.join(('NOT '+v[1:] if v.startswith('!') else v) for v in b)+')' for b in bs),dest))
        y+=100+65*len(bs)
    rail=sub(ld,'rightPowerRail',localId=2147483646);sub(rail,'position',x=1100,y=0);sub(rail,'connectionPointIn')
    html(vendor(p,'interfaceasplaintext','InterfaceAsPlainText'),decl);sub(sub(root,'instances'),'configurations')
    file=out/(k+'.plcopen.xml');file.write_bytes(E.tostring(root,xml_declaration=True,encoding='UTF-8',pretty_print=True));schema.assertValid(E.parse(str(file)))
    (out/'PLC_PRG_Declaration.txt').write_text(decl+'\n')
    writecsv(out/'LD_Network_Register.csv',['Network','Title','Boolean expression','Coil'],rows)
    writecsv(out/'HMI_Tag_Map.csv',['Widget','IEC address','Type','Access','Meaning'],[('Toggle or momentary button','PLC_PRG.'+x,'BOOL','Read/write',d) for x,d in ins.items()]+[('Boolean lamp','PLC_PRG.'+x,'BOOL','Read only',d) for x,d in outs.items() if not x.endswith('Prev')])
    (out/'Sequence.md').write_text('''# Sequence (simulation only)\n\n```mermaid\nflowchart TD\n A[Read virtual inputs] --> B[Live fault checks]\n B --> C{Fault active or latched?}\n C -->|Yes| D[Suppress all virtual commands]\n D --> E[Acknowledge alarm]\n E --> F{Fault clear + enable off + new reset edge?}\n F -->|Yes| A\n F -->|No| D\n C -->|No| G{Enable and stop released?}\n G -->|No| H[Neutral virtual output]\n G -->|Yes| I[Evaluate project decision flags]\n I --> J[Virtual indication only]\n J --> A\n```\n'''+c['desc']+'\n')
    (out/'README.md').write_text(f'''# {c['name']}\n\n**Educational virtual PLC model only. No live wiring or hardware control.**\n\n{c['desc']}\n\nThe source file is a PLCopen TC6 v2.01 LD import candidate containing {len(rungs)} networks, with non-retained BOOL variables initialized FALSE and no hardware addresses. In an isolated CODESYS V3.5 simulation project, import the XML, add PLC_PRG to a cyclic task if required, inspect the LD networks and scan sequence, then build before running. Native import/build has not been executed. The HMI map is a binding specification, not an actual deployed HMI: add toggles for flags, momentary acknowledge/reset/strobe buttons and read-only lamps. Set xSensorOK true, xEnable true, xStop false and use synthetic flags. On faults, disable, clear fault inputs, acknowledge, release ack, then pulse reset; re-enable only after the latch clears. Reset requires xEnable FALSE; holding reset through a fault does not clear it. Restart resets all non-retained data and xEnable FALSE. No output is wired.\n\nXML schema validation and independent Boolean scan-reference tests are provided. They do not establish CODESYS runtime compatibility or physical performance.\n''')
    return file,ins,outs,rows
def parse_xml(file):
    ld=E.parse(str(file)).find('.//{'+N+'}LD');nodes={int(x.get('localId')):x for x in ld if isinstance(x.tag,str) and x.get('localId') is not None}
    def parents(e):return [int(x.get('refLocalId')) for x in e.findall('./{'+N+'}connectionPointIn/{'+N+'}connection')]
    def flow(j,s):
        if j==0:return True
        e=nodes[j];assert e.tag=='{'+N+'}contact';v=e.findtext('{'+N+'}variable');return any(flow(a,s) for a in parents(e)) and (s[v] != (e.get('negated')=='true'))
    def scan(s):
        for j,e in nodes.items():
            if e.tag=='{'+N+'}coil':s[e.findtext('{'+N+'}variable')]=any(flow(a,s) for a in parents(e))
        return s
    return scan
def ref(k,s):
    f=s.copy(); a=f['xAck'] and not f['xAckPrev'];r=f['xReset'] and not f['xResetPrev'];f.update(xAckEdge=a,xResetEdge=r)
    extra=False
    if k.startswith('APFC'):
        f['xClassConflict']=f['xDemandLow'] and f['xDemandHigh'];extra=f['xClassConflict']
    elif k.startswith('OLTC'):
        f['xVoltageConflict']=f['xVLowSim'] and f['xVHighSim'];f['xLimitConflict']=f['xAtUpperSim'] and f['xAtLowerSim'];extra=f['xVoltageConflict'] or f['xLimitConflict'];f['xStepEdge']=f['xStepRequest'] and not f['xStepPrev']
    else:f['xDisagree']=f['xRtcNight'] != f['xLdrDark']
    live=f['xEStopSim'] or not f['xSensorOK'] or f['xFeedbackFault'] or extra
    reset=r and f['xAcked'] and f['xFaultLatched'] and not live and not f['xEnable']
    latch=live or (f['xFaultLatched'] and not reset);ack=latch and (a or f['xAcked']);permit=f['xEnable'] and not(f['xStop'] or latch or live)
    f.update(xFaultNow=live,xResetAllowed=reset,xFaultLatched=latch,xAcked=ack,xPermit=permit,xAlarmUnacked=latch and not ack)
    if k.startswith('APFC'):
        one=permit and f['xChangeAllowed'] and f['xDemandLow'] and not f['xDemandHigh'];two=permit and f['xChangeAllowed'] and f['xDemandHigh'] and not f['xDemandLow'];f.update(xBankLow=one,xBankHigh=two,xNoBank=not(one or two))
    elif k.startswith('OLTC'):
        ready=permit and f['xStepEdge'] and not f['xBusySim'];up=ready and f['xVLowSim'] and not f['xVHighSim'] and not f['xAtUpperSim'];down=ready and f['xVHighSim'] and not f['xVLowSim'] and not f['xAtLowerSim'];f.update(xRaise=up,xLower=down,xNeutral=not(up or down),xStepPrev=f['xStepRequest'])
    else:
        auto=not f['xManualMode'] and f['xRtcNight'] and f['xLdrDark'];man=f['xManualMode'] and f['xManualOn'];lamp=permit and(auto or man);f.update(xAutoDemand=auto,xManualDemand=man,xLampOn=lamp,xLampOff=not lamp)
    f.update(xAckPrev=f['xAck'],xResetPrev=f['xReset']);return f
def cases(k):
    # apply overrides incrementally; every test compares XML execution against independent equations
    common=[('cold restart',{}, {'xPermit':False,'xFaultLatched':True}),('valid sensor; latch remains',{'xSensorOK':True},{'xFaultLatched':True}),('unacknowledged reset rejected',{'xReset':True},{'xFaultLatched':True}),('ack and release reset',{'xReset':False,'xAck':True},{'xAcked':True}),('new reset clears stopped latch',{'xAck':False,'xReset':True},{'xFaultLatched':False,'xAcked':False}),('release reset and enable',{'xReset':False,'xEnable':True},{'xPermit':True})]
    if k.startswith('APFC'):
        local=[('low virtual demand',{'xDemandLow':True,'xChangeAllowed':True},{'xBankLow':True,'xBankHigh':False}),('high virtual demand',{'xDemandLow':False,'xDemandHigh':True},{'xBankHigh':True,'xBankLow':False}),('change blocked',{'xChangeAllowed':False},{'xNoBank':True}),('contradictory demand faults',{'xDemandLow':True},{'xFaultLatched':True,'xNoBank':True}),('clear conflict while enabled',{'xDemandLow':False,'xAck':True},{'xAcked':True,'xNoBank':True})]
    elif k.startswith('OLTC'):
        local=[('raise pulse',{'xVLowSim':True,'xStepRequest':True},{'xRaise':True,'xLower':False}),('held strobe no repeat',{}, {'xNeutral':True}),('release strobe',{'xStepRequest':False},{'xNeutral':True}),('upper limit blocks raise',{'xStepRequest':True,'xAtUpperSim':True},{'xNeutral':True}),('release and change demand',{'xStepRequest':False,'xVLowSim':False,'xVHighSim':True,'xAtUpperSim':False},{'xNeutral':True}),('lower pulse',{'xStepRequest':True},{'xLower':True,'xRaise':False}),('release strobe',{'xStepRequest':False},{'xNeutral':True}),('busy inhibits',{'xStepRequest':True,'xBusySim':True},{'xNeutral':True}),('contradictory voltage faults',{'xVLowSim':True},{'xFaultLatched':True,'xNeutral':True}),('clear conflict while enabled',{'xVLowSim':False,'xAck':True},{'xAcked':True,'xNeutral':True})]
    else:
        local=[('night clock but light disagree',{'xRtcNight':True},{'xDisagree':True,'xLampOn':False}),('night and dark agreement',{'xLdrDark':True},{'xLampOn':True,'xDisagree':False}),('manual off overrides automatic request',{'xManualMode':True},{'xLampOff':True}),('manual on',{'xManualOn':True},{'xLampOn':True}),('simulated feedback fault',{'xFeedbackFault':True},{'xFaultLatched':True,'xLampOff':True}),('clear feedback while enabled',{'xFeedbackFault':False,'xAck':True},{'xAcked':True,'xLampOff':True})]
    end=[('reset while enabled rejected',{'xAck':False,'xReset':True},{'xFaultLatched':True}),('disable with reset held',{'xEnable':False},{'xFaultLatched':True}),('release held reset',{'xReset':False},{'xFaultLatched':True}),('fresh disabled reset',{'xReset':True},{'xFaultLatched':False}),('stop overrides enable',{'xEnable':True,'xReset':False,'xStop':True},{'xPermit':False}),('synthetic emergency stop',{'xStop':False,'xEStopSim':True},{'xFaultLatched':True,'xPermit':False})]
    return common+local+end
def verify(k,file,ins,outs):
    out=file.parent;xml_scan=parse_xml(file);s={v:False for v in ins|outs};rng=random.Random(1123);trace=[];records=[];checks=0
    def invariants(d):
        if k.startswith('APFC'): assert not(d['xBankLow'] and d['xBankHigh']);assert d['xPermit'] or d['xNoBank']
        elif k.startswith('OLTC'):assert not(d['xRaise'] and d['xLower']);assert d['xPermit'] or d['xNeutral']
        else:assert d['xLampOn'] != d['xLampOff'];assert d['xPermit'] or d['xLampOff']
    for i,(label,patch,exp) in enumerate(cases(k),1):
        s.update(patch);expected=ref(k,s);actual=xml_scan(s.copy());assert actual==expected,(label,actual,expected);assert all(actual[v]==b for v,b in exp.items()),(label,exp,actual);invariants(actual);s=actual;records.append((i,label,json.dumps(patch),json.dumps(exp),'PASS'));trace.append((i,label,*[int(s[v]) for v in ins|outs]));checks+=len(outs)
    nrand=3000
    for i in range(nrand):
        # correlated state plus both rare and random simultaneous/abnormal flags; enable toggles
        if i%53==0:s={v:False for v in ins|outs}
        s.update({v:rng.random() < (.92 if v=='xSensorOK' else .04 if v in ('xEStopSim','xFeedbackFault') else .42) for v in ins})
        expected=ref(k,s);actual=xml_scan(s.copy());assert actual==expected,(k,i);invariants(actual);s=actual;checks+=len(outs)
    writecsv(out/'Directed_Test_Results.csv',['Case','Description','Virtual changes','Expected flags','Result'],records)
    writecsv(out/'Actual_XML_Reference_Trace.csv',['Scan','Case',*list(ins|outs)],trace)
    qa={'project':k,'xml_schema':'PLCopen TC6 v2.01 PASS','directed_scans':len(records),'seeded_random_scans':nrand,'coil_comparisons':checks,'result':'PASS','native_codesys_import_build_gui':'NOT RUN','hardware':'NOT RUN'}
    (out/'QA.json').write_text(json.dumps(qa,indent=2));return qa,records
def make_pdf(k,rows,qa,recs):
    out=ROOT/k; c=configs[k];p=canvas.Canvas(str(out/'Technical_Report.pdf'),pagesize=A4);W,Hh=A4
    def page(t,num):
        p.setFillColor(colors.HexColor('#12334d'));p.rect(0,Hh-92,W,92,fill=1,stroke=0);p.setFillColor(colors.white);p.setFont('Helvetica-Bold',17);p.drawString(40,Hh-48,t);p.setFont('Helvetica',10);p.drawString(40,Hh-65,'CODESYS V3.5 | Educational virtual LD | No live equipment');p.setFillColor(colors.HexColor('#27465c'));p.setFont('Helvetica',9);p.drawString(40,30,f'{k} • {num}')
    import textwrap
    def block(y,t,size=10):
        p.setFillColor(colors.HexColor('#263d4b'));p.setFont('Helvetica',size)
        for line in textwrap.wrap(t,100 if size==9 else 89):p.drawString(42,y,line);y-=size+4
        return y-7
    page(c['name'],1);y=Hh-120
    for t in [c['desc'],'Inputs and outputs are simulated BOOL flags; all default FALSE and are non-retained. No hardware or native runtime was accessed.','Scan sequence: read synthetic flags -> check conflicts and fault -> reset and acknowledgement -> update latch -> permission -> decision -> virtual output. Fault and stop dominate; after fault clear, acknowledge and use a fresh reset edge while enable is off.','Schema validation: PASS. Directed scans: '+str(qa['directed_scans'])+'. Random scans: '+str(qa['seeded_random_scans'])+'. Coil comparisons: '+str(qa['coil_comparisons'])+'. The trace was generated by parsing XML contact/coil references and comparing an independent scan-state oracle.','No verified native CODESYS import/build, native HMI, calibration, hardware, protective operation or deployment. HMI tag map provided as a binding plan only.']:
        y=block(y,t)
    y-=8;p.setFont('Helvetica-Bold',11);p.drawString(42,y,'Directed reference results');y-=20
    for n,lab,*_ in recs:
        p.setFont('Helvetica',9);p.drawString(43,y,f'{n:02d}    {lab}');p.setFillColor(colors.HexColor('#17663e'));p.drawRightString(W-43,y,'PASS');p.setFillColor(colors.HexColor('#263d4b'));y-=17
        if y<62:p.showPage();page(c['name'],2);y=Hh-120
    p.showPage();page('Ladder network register',2);y=Hh-122
    for n,title,formula,dest in rows:
        p.setFont('Helvetica-Bold',10);p.setFillColor(colors.HexColor('#12334d'));p.drawString(42,y,f'{n:02d}   {title}  -> {dest}');y-=16;y=block(y,formula,9)
        if y<80:p.showPage();page('Ladder network register (continued)',3);y=Hh-120
    p.save()
summary=[]
for k in configs:
    f,ins,outs,rows=generate(k);qa,recs=verify(k,f,ins,outs);make_pdf(k,rows,qa,recs);summary.append({**qa,'networks':len(rows),'variables':len(ins|outs)})
(ROOT/'Manifest.json').write_text(json.dumps(summary,indent=2))
(ROOT/'README.md').write_text('Three separate educational PLCopen LD candidates. Each has virtual source, sequence/HMI binding plan, actual XML reference trace, tests and PDF. Native CODESYS import/build/runtime not run; no live equipment. Re-run python build.py with lxml and reportlab.\n')
files=[p for p in ROOT.rglob('*') if p.is_file() and p.suffix!='.zip' and p.name!='SHA256SUMS']
(ROOT/'SHA256SUMS').write_text(''.join(hashlib.sha256(p.read_bytes()).hexdigest()+'  '+p.relative_to(ROOT).as_posix()+'\n' for p in sorted(files)))
with zipfile.ZipFile(ROOT/'CODESYS_Three_EE_Virtual_LD.zip','w',compression=zipfile.ZIP_DEFLATED) as z:
    for p in sorted(files+[ROOT/'SHA256SUMS']):z.write(p,p.relative_to(ROOT))
with zipfile.ZipFile(ROOT/'CODESYS_Three_EE_Virtual_LD.zip') as z:assert z.testzip() is None
print(json.dumps(summary,indent=2))
