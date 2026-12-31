from pathlib import Path
from lxml import etree as E
import csv,json,random,hashlib,zipfile,html,shutil
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import simpleSplit
ROOT=Path(__file__).resolve().parent
SCHEMA=ROOT/'tc6_xml_v201.xsd'
NS='http://www.plcopen.org/xml/tc6_0201'
XHTML='http://www.w3.org/1999/xhtml'
q=lambda x:f'{{{NS}}}{x}'
def add(parent,tag,**attrs):return E.SubElement(parent,q(tag),**{k:str(v) for k,v in attrs.items()})
# All flags and recommendations are simulated. No equipment commands.
common={'xStart':'Start virtual observation session','xStop':'Stop virtual session','xReset':'Clear inactive fixture fault; reset session','xValid':'Fixture data validated','xFaultInject':'Synthetic fault flag'}
def rung(o,description,*terms):return (o,description,[t.split() for t in terms])
head=[rung('xStartEdge','Rising observation session request','xStart !xPrevStart')]
tail=[rung('xReady','Ready for a new observation session','xValid !xFaultInject !xConflict !xLatched !xStop !xReset'),rung('xPrevStart','Previous input history','xStart')]
base=[rung('xFault','Invalid or inconsistent fixture','!xValid','xFaultInject','xConflict'),rung('xLatched','Latch fixture fault until valid reset','xFault','xLatched !xReset'),rung('xRun','Session latch; stop/reset/fault dominate','xStartEdge !xStop !xReset !xLatched','xRun !xStop !xReset !xLatched')]
specs=[]
def spec(code,title,desc,extra,conflict,body,defaults,scenarios,oracle):
    specs.append(dict(code=code,title=title,desc=desc,inputs={**common,**extra},rungs=head+[conflict]+base+body+tail,defaults=defaults,scenarios=scenarios,oracle=oracle))
def c_oracle(i,g,p):
    conflict=i['xHighBand'] and not i['xWarmBand']
    return conflict,lambda run:{'xStageOneNote':run and i['xWarmBand'] and i['xBankAAvailable'],'xStageTwoNote':run and i['xHighBand'] and i['xBankAAvailable'] and i['xBankBAvailable'],'xCapacityWarning':run and ((i['xWarmBand'] and not i['xBankAAvailable']) or (i['xHighBand'] and not i['xBankBAvailable'])),'xStableBand':run and not i['xWarmBand'],'xServiceNote':run and i['xServiceDue']}
spec('12_Transformer_Cooling_Observation','Transformer cooling-bank condition monitor','Evaluate abstract thermal band and virtual available cooling capacity; display staged capacity recommendations only.',{'xWarmBand':'Synthetic warm-band flag','xHighBand':'Synthetic nested high-band flag','xBankAAvailable':'Fixture bank A available','xBankBAvailable':'Fixture bank B available','xServiceDue':'Synthetic service reminder'},rung('xConflict','Nested thermal bands inconsistent','xHighBand !xWarmBand'),[rung('xStageOneNote','Stage-one capacity recommendation','xRun xWarmBand xBankAAvailable'),rung('xStageTwoNote','Stage-two indication with both banks available','xRun xHighBand xBankAAvailable xBankBAvailable'),rung('xCapacityWarning','Capacity unavailable at requested band','xRun xWarmBand !xBankAAvailable','xRun xHighBand !xBankBAvailable'),rung('xStableBand','Stable thermal observation','xRun !xWarmBand'),rung('xServiceNote','Service reminder','xRun xServiceDue')],{'xBankAAvailable':True,'xBankBAvailable':True},[('warm',{'xWarmBand':True},{'xStageOneNote':True,'xStageTwoNote':False}),('high',{'xWarmBand':True,'xHighBand':True},{'xStageTwoNote':True}),('missing bank',{'xWarmBand':True,'xHighBand':True,'xBankBAvailable':False},{'xCapacityWarning':True,'xStageTwoNote':False}),('contradiction',{'xHighBand':True},{'xLatched':True,'xRun':False})],c_oracle)
def b_oracle(i,g,p):
    conflict=i['xZoneAHot'] and i['xZoneACold'] or i['xZoneBHot'] and i['xZoneBCold']
    return conflict,lambda run:{'xZoneAReview':run and (i['xZoneAHot'] or i['xZoneACold']),'xZoneBReview':run and (i['xZoneBHot'] or i['xZoneBCold']),'xUnevenNote':run and (i['xZoneAHot']!=i['xZoneBHot'] or i['xZoneACold']!=i['xZoneBCold']),'xCirculationNote':run and (i['xZoneAHot'] or i['xZoneBHot']) and not i['xCirculationOK'],'xNormalNote':run and not any(i[k] for k in ('xZoneAHot','xZoneACold','xZoneBHot','xZoneBCold'))}
spec('13_Battery_Thermal_Zone_Assessment','Battery thermal-zone assessment','Compare qualitative synthetic thermal zones and classify unequal conditions, not control a real battery.',{k:'Synthetic '+v for k,v in [('xZoneAHot','zone A hot flag'),('xZoneACold','zone A cold flag'),('xZoneBHot','zone B hot flag'),('xZoneBCold','zone B cold flag'),('xCirculationOK','circulation status')]},rung('xConflict','Contradictory flags within a zone','xZoneAHot xZoneACold','xZoneBHot xZoneBCold'),[rung('xZoneAReview','Review thermal zone A','xRun xZoneAHot','xRun xZoneACold'),rung('xZoneBReview','Review thermal zone B','xRun xZoneBHot','xRun xZoneBCold'),rung('xUnevenNote','Qualitative imbalance','xRun xZoneAHot !xZoneBHot','xRun !xZoneAHot xZoneBHot','xRun xZoneACold !xZoneBCold','xRun !xZoneACold xZoneBCold'),rung('xCirculationNote','Review circulation fixture','xRun xZoneAHot !xCirculationOK','xRun xZoneBHot !xCirculationOK'),rung('xNormalNote','Both zones nominal','xRun !xZoneAHot !xZoneACold !xZoneBHot !xZoneBCold')],{'xCirculationOK':True},[('normal',{}, {'xNormalNote':True}),('uneven',{'xZoneAHot':True},{'xUnevenNote':True,'xZoneAReview':True,'xZoneBReview':False}),('circulation',{'xZoneBHot':True,'xCirculationOK':False},{'xCirculationNote':True}),('contradiction',{'xZoneAHot':True,'xZoneACold':True},{'xLatched':True})],b_oracle)
def u_oracle(i,g,p):
    conflict=i['xReserveLow'] and i['xReserveHigh']
    return conflict,lambda run:{'xReserveAttention':run and i['xReserveLow'],'xLoadPriorityNote':run and i['xReserveLow'] and i['xCriticalFixture'],'xMaintenanceNote':run and not i['xModuleAvailable'],'xContinuityRisk':run and not i['xInputSourceOK'] and (i['xReserveLow'] or not i['xModuleAvailable']),'xNominalNote':run and i['xInputSourceOK'] and not i['xReserveLow'] and i['xModuleAvailable']}
spec('14_UPS_Reserve_Observation','UPS reserve and continuity observation','Classify virtual reserve availability and continuity risk without source-transfer logic or real settings.',{'xReserveLow':'Synthetic low reserve band','xReserveHigh':'Synthetic high reserve band','xCriticalFixture':'Fictional high-priority load flag','xInputSourceOK':'Fixture input-source status','xModuleAvailable':'Virtual reserve module available'},rung('xConflict','Contradictory reserve bands','xReserveLow xReserveHigh'),[rung('xReserveAttention','Review reserve state','xRun xReserveLow'),rung('xLoadPriorityNote','Priority review for fictional critical load','xRun xReserveLow xCriticalFixture'),rung('xMaintenanceNote','Reserve module unavailable','xRun !xModuleAvailable'),rung('xContinuityRisk','Continuity risk indication','xRun !xInputSourceOK xReserveLow','xRun !xInputSourceOK !xModuleAvailable'),rung('xNominalNote','Normal observation','xRun xInputSourceOK !xReserveLow xModuleAvailable')],{'xInputSourceOK':True,'xModuleAvailable':True},[('nominal',{}, {'xNominalNote':True}),('reserve low',{'xReserveLow':True,'xCriticalFixture':True},{'xLoadPriorityNote':True}),('continuity',{'xInputSourceOK':False,'xModuleAvailable':False},{'xContinuityRisk':True,'xMaintenanceNote':True}),('contradiction',{'xReserveLow':True,'xReserveHigh':True},{'xLatched':True})],u_oracle)
def h_oracle(i,g,p):
    conflict=i['xHarmonicElevated'] and i['xHarmonicNormal']
    def obs(run):
        event=run and i['xHarmonicElevated']
        return {'xHarmonicEvent':event,'xEventMemory':g['xFault'] is False and not i['xReset'] and (event or p.get('xEventMemory',False)),'xDistortionNote':run and i['xHarmonicElevated'] and i['xVoltageEvent'],'xDataReview':run and not i['xWindowComplete'],'xEventRising':event and not p.get('xPreviousEvent',False),'xPreviousEvent':event}
    return conflict,obs
spec('15_Harmonic_Event_Monitor','Power-quality harmonic event observer','Observe qualitative harmonic/voltage events, latch event history, and report incomplete data windows.',{'xHarmonicElevated':'Synthetic elevated harmonic band','xHarmonicNormal':'Synthetic nominal harmonic band','xVoltageEvent':'Synthetic concurrent voltage event','xWindowComplete':'Fixture measurement window complete'},rung('xConflict','Contradictory harmonic flags','xHarmonicElevated xHarmonicNormal'),[rung('xHarmonicEvent','Current observed event','xRun xHarmonicElevated'),rung('xEventMemory','Remember event until reset, drop invalid fixture record','!xFault !xReset xHarmonicEvent','!xFault !xReset xEventMemory'),rung('xDistortionNote','Concurrent abnormal event','xRun xHarmonicElevated xVoltageEvent'),rung('xDataReview','Incomplete observation window','xRun !xWindowComplete'),rung('xEventRising','New observed event edge','xHarmonicEvent !xPreviousEvent'),rung('xPreviousEvent','Store observation state','xHarmonicEvent')],{'xWindowComplete':True},[('event',{'xHarmonicElevated':True},{'xEventRising':True,'xEventMemory':True}),('held',{'xHarmonicElevated':True},{'xEventRising':False}),('event gone',{}, {'xHarmonicEvent':False,'xEventMemory':True}),('correlated',{'xHarmonicElevated':True,'xVoltageEvent':True,'xWindowComplete':False},{'xDistortionNote':True,'xDataReview':True}),('conflict',{'xHarmonicElevated':True,'xHarmonicNormal':True},{'xLatched':True,'xEventMemory':False})],h_oracle)
def m_oracle(i,g,p):
    conflict=i['xSamplePass'] and i['xSampleFail']
    return conflict,lambda run:{'xSetupNote':run and not i['xBaselineReady'],'xSampleEligible':run and i['xBaselineReady'] and i['xSampleReady'] and i['xCalibrationOK'],'xReviewNote':run and i['xBaselineReady'] and not i['xCalibrationOK'],'xAcceptedNote':run and i['xBaselineReady'] and i['xSampleReady'] and i['xCalibrationOK'] and i['xSamplePass'],'xRejectedNote':run and i['xBaselineReady'] and i['xSampleReady'] and i['xCalibrationOK'] and i['xSampleFail'],'xWaitingNote':run and i['xBaselineReady'] and i['xCalibrationOK'] and not i['xSampleReady']}
spec('16_Motor_Efficiency_Test_Workflow','Motor-efficiency test-bench data workflow','Supervise a fictional measurement-quality review: baseline, sample availability, calibration and pass/fail interpretation. No motor drive or equipment actuation.',{'xBaselineReady':'Fixture baseline dataset ready','xCalibrationOK':'Fixture calibration-valid flag','xSampleReady':'Fixture test sample ready','xSamplePass':'Synthetic study pass label','xSampleFail':'Synthetic study fail label'},rung('xConflict','Conflicting sample classifications','xSamplePass xSampleFail'),[rung('xSetupNote','Baseline required','xRun !xBaselineReady'),rung('xSampleEligible','Ready sample for observation','xRun xBaselineReady xSampleReady xCalibrationOK'),rung('xReviewNote','Calibration review required','xRun xBaselineReady !xCalibrationOK'),rung('xAcceptedNote','Accepted fictional data record','xSampleEligible xSamplePass'),rung('xRejectedNote','Rejected fictional data record','xSampleEligible xSampleFail'),rung('xWaitingNote','Waiting for test fixture sample','xRun xBaselineReady xCalibrationOK !xSampleReady')],{'xCalibrationOK':True},[('setup',{}, {'xSetupNote':True}),('waiting',{'xBaselineReady':True},{'xWaitingNote':True}),('accepted',{'xBaselineReady':True,'xSampleReady':True,'xSamplePass':True},{'xAcceptedNote':True,'xRejectedNote':False}),('rejected',{'xBaselineReady':True,'xSampleReady':True,'xSampleFail':True},{'xRejectedNote':True,'xAcceptedNote':False}),('conflict',{'xSamplePass':True,'xSampleFail':True},{'xLatched':True})],m_oracle)
def make_xml(s):
    root=E.Element(q('project'),nsmap={None:NS,'xhtml':XHTML})
    add(root,'fileHeader',companyName='Original virtual educational models',productName='PLCopen XML',productVersion='2.01',creationDateTime='2027-01-01T00:00:00Z')
    ch=add(root,'contentHeader',name=s['code'],version='1.0',language='en');ci=add(ch,'coordinateInfo')
    for n in ['fbd','ld','sfc']:add(add(ci,n),'scaling',x=1,y=1)
    types=add(root,'types');add(types,'dataTypes');pou=add(add(types,'pous'),'pou',name='PLC_PRG',pouType='program')
    local=add(add(pou,'interface'),'localVars');names=list(s['inputs'])+[x[0] for x in s['rungs']]
    assert len(set(names))==len(names)
    for name in names:add(add(add(local,'variable',name=name),'type'),'BOOL')
    ld=add(add(pou,'body'),'LD');idx=1
    for row,(out,desc,branches) in enumerate(s['rungs']):
        y=200*row
        com=add(ld,'comment',localId=idx,width=650,height=25);idx+=1;add(com,'position',x=0,y=y);E.SubElement(add(com,'content'),f'{{{XHTML}}}xhtml').text=desc
        lr=add(ld,'leftPowerRail',localId=idx);left=idx;idx+=1;add(lr,'position',x=0,y=y+30);add(lr,'connectionPointOut',formalParameter='none')
        ends=[]
        for b,branch in enumerate(branches):
            prev=left
            for col,term in enumerate(branch):
                assert term.lstrip('!') in names
                n=add(ld,'contact',localId=idx,negated=str(term.startswith('!')).lower(),storage='none',edge='none');idx+=1
                add(n,'position',x=90+120*col,y=y+30+28*b);add(add(n,'connectionPointIn'),'connection',refLocalId=prev);add(n,'connectionPointOut');add(n,'variable').text=term.lstrip('!');prev=int(n.get('localId'))
            ends.append(prev)
        c=add(ld,'coil',localId=idx,negated='false',storage='none');cid=idx;idx+=1;add(c,'position',x=1050,y=y+30);cp=add(c,'connectionPointIn')
        for end in ends:add(cp,'connection',refLocalId=end)
        add(c,'connectionPointOut');add(c,'variable').text=out
        rr=add(ld,'rightPowerRail',localId=idx);idx+=1;add(rr,'position',x=1170,y=y+30);add(add(rr,'connectionPointIn'),'connection',refLocalId=cid)
    d=add(add(pou,'addData'),'data',name='http://www.3s-software.com/plcopenxml/interfaceasplaintext',handleUnknown='implementation')
    E.SubElement(E.SubElement(d,'InterfaceAsPlainText'),f'{{{XHTML}}}xhtml').text='PROGRAM PLC_PRG\nVAR\n'+''.join('    '+n+' : BOOL;\n' for n in names)+'END_VAR\n'
    add(add(root,'instances'),'configurations')
    return E.tostring(root,pretty_print=True,xml_declaration=True,encoding='UTF-8')
def oracle(s,p,i):
    g={};g['xStartEdge']=i['xStart'] and not p.get('xPrevStart',False)
    conflict,fn=s['oracle'](i,g,p);g['xConflict']=conflict;g['xFault']=not i['xValid'] or i['xFaultInject'] or conflict
    g['xLatched']=g['xFault'] or p.get('xLatched',False) and not i['xReset']
    g['xRun']=(g['xStartEdge'] or p.get('xRun',False)) and not(i['xStop'] or i['xReset'] or g['xLatched'])
    g.update(fn(g['xRun']))
    g['xReady']=i['xValid'] and not any((i['xFaultInject'],conflict,g['xLatched'],i['xStop'],i['xReset']))
    g['xPrevStart']=i['xStart']
    return g
class Graph:
    def __init__(self,data):
        tree=E.fromstring(data);E.XMLSchema(E.parse(str(SCHEMA))).assertValid(tree)
        ld=tree.find('.//'+q('LD'));self.nodes={int(n.get('localId')):n for n in ld};assert len(self.nodes)==len(ld)
        self.coils=[n for n in ld if n.tag==q('coil')];self.output=[c.findtext(q('variable')) for c in self.coils]
        assert len(set(self.output))==len(self.output)
        for n in ld:
            for c in n.findall('.//'+q('connection')):assert int(c.get('refLocalId')) in self.nodes
    def scan(self,p,inputs):
        state={**dict.fromkeys(self.output,False),**p,**inputs}
        def signal(n,seen):
            assert n not in seen
            node=self.nodes[n]
            if node.tag==q('leftPowerRail'):return True
            val=any(signal(int(c.get('refLocalId')),seen|{n}) for c in node.find(q('connectionPointIn')).findall(q('connection')))
            if node.tag==q('contact'):
                v=state[node.findtext(q('variable'))];return val and (not v if node.get('negated')=='true' else v)
            assert node.tag==q('coil');return val
        for c in self.coils:state[c.findtext(q('variable'))]=signal(int(c.get('localId')),set())
        return {k:state[k] for k in self.output}
def writecsv(path,head,rows):
    with path.open('w',newline='') as f:csv.writer(f).writerows([head,*rows])
def check(s,data,d):
    gr=Graph(data);default={**dict.fromkeys(s['inputs'],False),'xValid':True,**s['defaults']}
    tests=[('idle',{}, {'xRun':False}),('start',{'xStart':True},{'xRun':True}),('held start',{'xStart':True},{'xStartEdge':False}),('stop',{'xStart':True,'xStop':True},{'xRun':False}),('held start no restart',{'xStart':True},{'xRun':False}),('release',{}, {'xRun':False}),('fresh start',{'xStart':True},{'xRun':True})]+s['scenarios']+[('reset while fault',{'xReset':True,'xFaultInject':True},{'xLatched':True}),('no implicit clear',{}, {'xLatched':True}),('explicit reset',{'xReset':True},{'xLatched':False,'xRun':False}),('fresh start',{'xStart':True},{'xRun':True}),('invalid fixture',{'xValid':False},{'xLatched':True,'xRun':False})]
    p={};ref={};rows=[];comp=0;invariants=0
    def one(i,expected):
        nonlocal p,ref,comp,invariants
        a=gr.scan(p,i);b=oracle(s,ref,i)
        assert a==b,(s['code'],a,b,i);comp+=len(a)
        for k,v in expected.items():assert a[k]==v,(s['code'],k,a[k],v);comp+=1
        if i['xStop'] or i['xReset'] or a['xLatched']:assert not a['xRun'];invariants+=1
        if s['code'].startswith('16'):assert not(a['xAcceptedNote'] and a['xRejectedNote']);invariants+=1
        p=a;ref=b;return a
    for name,patch,expected in tests:
        i={**default,**patch};v=one(i,expected);rows.append([name,json.dumps(i),json.dumps(expected),json.dumps(v),'PASS'])
    rng=random.Random(20270101+int(s['code'][:2]));randomrows=[]
    for n in range(5000):
        if n%157==0:p={};ref={}
        i={k:(not v if rng.random()<(.10 if k in ('xStop','xReset','xFaultInject') else .23) else v) for k,v in default.items()}
        a=one(i,{});randomrows.append([n,*[int(i[k]) for k in default],*[int(a[k]) for k in gr.output]])
    writecsv(d/'Directed_Test_Log.csv',['Case','Input fixture','Expected','Actual parsed LD','Result'],rows)
    writecsv(d/'Random_Trace.csv',['Scan',*default,*gr.output],randomrows)
    return {'networks':len(gr.output),'directed_cases':len(tests),'seeded_scans':5000,'comparisons':comp,'invariants':invariants,'schema':'PLCopen TC6 v2.01 PASS','native_Codesys':'NOT RUN'}
def report(s,m,d):
    c=canvas.Canvas(str(d/'Technical_Report.pdf'),pagesize=A4);w,h=A4
    c.setFillColor(HexColor('#183653'));c.rect(0,h-105,w,105,fill=1,stroke=0);c.setFillColor(HexColor('#ffffff'));c.setFont('Helvetica-Bold',12);c.drawString(38,h-34,'VIRTUAL PLC LAB | '+s['code'][:2]);c.setFont('Helvetica-Bold',19)
    yy=h-60
    for line in simpleSplit(s['title'],'Helvetica-Bold',19,w-76):c.drawString(38,yy,line);yy-=23
    y=h-135
    def sec(title,body):
        nonlocal y
        c.setFillColor(HexColor('#183653'));c.setFont('Helvetica-Bold',13);c.drawString(38,y,title);y-=20;c.setFont('Helvetica',10);c.setFillColor(HexColor('#323b45'))
        for line in simpleSplit(body,'Helvetica',10,w-76):c.drawString(38,y,line);y-=15
        y-=12
    sec('Purpose',s['desc']);sec('Model operation','Virtual START rising edge opens a session. STOP, RESET, invalid data and inconsistent fixture flags dominate. Fault memory requires explicit reset after the condition clears. Recommendations and diagnostics are observation-only BOOL flags.')
    sec('Project-specific observation pathways','; '.join(r[1] for r in s['rungs'][5:-2])+'.')
    sec('Measured source verification',f"{m['networks']} real LD coil networks; {m['directed_cases']} directed cases and {m['seeded_scans']:,} seeded scans. {m['comparisons']:,} output/expected comparisons and {m['invariants']:,} invariants passed. XML validates against PLCopen v2.01. Parsed graph evaluation was compared with an independently written Boolean model.")
    sec('Reproduction and limitations','Run python build.py in the package with lxml and reportlab. Import the XML into an isolated CODESYS simulation project only and inspect the Ladder order and local BOOL variables before using the provided fixture vectors. Native import, compile, online and HMI remain NOT RUN. No physical I/O, safety certification, switching or real thresholds are supplied.')
    c.setFillColor(HexColor('#ebf1f5'));c.rect(38,38,w-76,36,fill=1,stroke=0);c.setFillColor(HexColor('#183653'));c.setFont('Helvetica-Bold',9);c.drawString(48,52,'SOURCE-VERIFIED EDUCATIONAL CONCEPT | NO NATIVE/HARDWARE CLAIM');c.save()
def hmi(s,d):
    ins=list(s['inputs']);outs=[r[0] for r in s['rungs']]
    writecsv(d/'HMI_Tag_Map.csv',['Variable','IEC type','Access','Description'],[[k,'BOOL','Fixture input',v] for k,v in s['inputs'].items()]+[[k,'BOOL','Read only',desc] for k,desc,_ in s['rungs']])
    height=150+max(len(ins),len(outs))*40
    p=[f'<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="{height}"><rect width="1200" height="{height}" fill="#f4f7fa"/><rect width="1200" height="100" fill="#183653"/><text x="28" y="43" font-size="29" fill="white" font-family="Arial">{html.escape(s["title"])}</text><text x="28" y="72" font-size="17" fill="#e6eefa" font-family="Arial">HMI binding design only - not native capture</text>']
    for col,(caption,items) in enumerate([('Virtual fixture controls',ins),('Read-only status indicators',outs)]):
        x=28+col*590;p.append(f'<text x="{x}" y="132" font-size="20" fill="#183653" font-family="Arial">{caption}</text>')
        for j,item in enumerate(items):
            y=148+j*40;p.append(f'<rect x="{x}" y="{y}" width="552" height="33" rx="5" fill="white" stroke="#b7ccdc"/><circle cx="{x+20}" cy="{y+17}" r="7" fill="#a1aab1"/><text x="{x+38}" y="{y+23}" font-size="15" font-family="Arial" fill="#22394e">{item}</text>')
    (d/'HMI_Layout.svg').write_text(''.join(p)+'</svg>')
def main():
    results=[]
    for s in specs:
        d=ROOT/s['code'];d.mkdir(exist_ok=True)
        data=make_xml(s);(d/'PLCopen_LD_v201.xml').write_bytes(data)
        m=check(s,data,d);(d/'Verification.json').write_text(json.dumps(m,indent=2));results.append({'project':s['code'],**m})
        writecsv(d/'Network_Register.csv',['Network','Coil','Description','Branches'],[[j,o,desc,' OR '.join(' AND '.join(b) for b in branches)] for j,(o,desc,branches) in enumerate(s['rungs'],1)])
        hmi(s,d);report(s,m,d)
        (d/'README.md').write_text(f'# {s["title"]}\n\n{s["desc"]}\n\n## Scope\nPLCopen v2.01 LD source; virtual-only observation flags, no physical commands or device mappings. Native CODESYS import, build, online and HMI not tested.\n\n## Verified\n{m["networks"]} networks; {m["directed_cases"]} directed cases; {m["seeded_scans"]} seeded scans. {m["comparisons"]} comparisons, {m["invariants"]} invariants. See the actual trace and source.\n\n## Use\nImport into isolated CODESYS V3.5 evaluation project, check native LD order and compile. Bind local BOOL variables to a simulation-only visualization using the HMI map. No physical deployment.\n')
        print(s['code'],m,flush=True)
    (ROOT/'Verification_Summary.json').write_text(json.dumps(results,indent=2))
    (ROOT/'README.md').write_text('# Five original EE virtual PLC studies\n\nNo operational plant controls. Source graph and independent reference verification only; native CODESYS NOT RUN. Each folder includes LD XML, HMI binding plan, network register, actual test logs and PDF. Python build.py reproduces the tests.\n')
    files=sorted(p for p in ROOT.rglob('*') if p.is_file() and p.name not in ('SHA256SUMS.txt',) and p.suffix!='.zip')
    (ROOT/'SHA256SUMS.txt').write_text(''.join(f'{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.relative_to(ROOT)}\n' for p in files))
    with zipfile.ZipFile(ROOT/'Overnight_EE_PLC_12_16.zip','w',zipfile.ZIP_DEFLATED) as z:
        for p in files+[ROOT/'SHA256SUMS.txt']:z.write(p,p.relative_to(ROOT))
    with zipfile.ZipFile(ROOT/'Overnight_EE_PLC_12_16.zip') as z:assert z.testzip() is None
if __name__=='__main__':main()
