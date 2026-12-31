#!/usr/bin/env python3
"""Five original classroom logic simulations. PLCopen source candidate, NOT native CODESYS.
Generic XML serializer and graph parser adapted from previous original educational tooling."""
from pathlib import Path
import csv,json,hashlib,random,shutil,zipfile
from lxml import etree as ET
from xml.sax.saxutils import escape
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import simpleSplit
ROOT=Path(__file__).resolve().parent
NS='http://www.plcopen.org/xml/tc6_0201'
XHTML='http://www.w3.org/1999/xhtml'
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

# Independent project descriptions, four explicit stage transitions each.
SPECS=[
("06_CHILLWATER", "Chilled-water pump staging", ["DemandPresent","PrimaryFeedback","ExtraDemand","SecondaryFeedback"],
 ["Select primary","Confirm primary","Stage secondary on demand","Confirm capacity"], ["PrimaryToken","SecondaryToken"], "Virtual chilled-water service: first pump report, pressure demand and second stage confirmation. No physical pump wiring or pressure thresholds."),
("07_CLARIFIER", "Clarifier sludge extraction sequence", ["LevelPermitted","CollectorReady","SludgeReported","FlushComplete"],
 ["Check sludge level","Collector ready","Extraction confirmation","Flush verification"], ["CollectorToken","ExtractionToken","FlushToken"], "Virtual clarifier sequence to coordinate extraction and flush; no real wastewater actuation."),
("08_REJECTTRACE", "Packaging reject verification and traceability", ["ItemPresent","InspectionFail","RejectConfirmed","LedgerAck"],
 ["Identify package","Read failed inspection","Verify rejection","Record event acknowledgement"], ["InspectionToken","RejectToken","RecordToken"], "Four-step failed-item path; healthy package is not rejected. No physical conveyor or actuator mapping."),
("09_LEAKREVIEW", "Virtual manifold leak-review workflow", ["FixturePresent","FixtureReady","StableSample","ReviewAck"],
 ["Identify classroom fixture","Confirm simulated setup","Capture fictional observation","Acknowledge result"], ["SetupToken","SampleToken","ReviewToken"], "Purely virtual normalized fixture observations. No pressure values, gas actuation, procedures or real leak certification."),
("10_BACKWASH", "Water filtration backwash sequence", ["FilterNeedsService","IsolationReported","BackwashReported","RinseReported"],
 ["Service demand","Confirm fictional isolation","Observe backwash","Confirm rinse"], ["IsolationToken","WashToken","RinseToken"], "Virtual water-filter service sequencing; no valve mapping or physical water-quality claims.")
]
def R(title,dest,*paths): return title,dest,[s.split() for s in paths]
def spec(item):
    code,title,events,stages,tokens,summary=item
    inputs=dict(Start=False,Stop=False,Reset=False,Valid=True,FixtureFault=False,StageTimeout=False,**dict.fromkeys(events,False))
    r=[R('Fault from simulated invalidity or timeout','Trip','!Valid','FixtureFault','StageTimeout'),
       R('Clear only on valid released idle reset','ResetOK','Reset !Trip !Start !Stop !Run'),
       R('Latched fault','Fault','Trip','Fault !ResetOK'),
       R('Permit: stop/reset/fault dominant','Permit','!Trip !Fault !Stop !Reset'),
       R('Fresh start after released idle','Accepted','Permit Armed Start !Run !Done'),
       R('Active session','Run','Permit Run !Done','Accepted'),
       R('Rearm start on idle release','Armed','Permit !Run !Start !Done')]
    # Snapshots: current stage can advance only one per scan; false initial stages.
    for j in range(1,5):r.append(R('Snapshot prior stage','Old'+str(j),'S'+str(j)))
    for j,event in enumerate(events,1):r.append(R('Advance on witnessed fixture '+event,'Advance'+str(j),f'Run Old{j} {event}'))
    r += [R('Initial stage accepted or wait until first observation','S1','Accepted','Run Old1 !Advance1')]
    for j in range(2,5):r.append(R('Enter next stage or wait for its report',f'S{j}',f'Run Advance{j-1}',f'Run Old{j} !Advance{j}'))
    r.append(R('Completion latched until explicit reset','Done','Advance4','Done !Reset !Trip'))
    # Domain-specific process token timing independent of old stage.
    mapping=[[2,3,4],[4]] if code=='06_CHILLWATER' else [[2],[3],[4]]
    for token,ss in zip(tokens,mapping):r.append(R('Virtual display only: '+token,token,*[f'Run S{j}' for j in ss]))
    r += [R('Waiting for stage observations','Waiting','Run !Done'),R('Ready for new session','Ready','Permit Armed !Run !Done')]
    return dict(title=title,inputs=inputs,rungs=r,initial={},outputs=['Run','Done','Fault','Ready','Waiting']+['S'+str(i) for i in range(1,5)]+tokens,mapping=mapping,events=events,stages=stages,tokens=tokens,summary=summary)
# Independent state machine reference: state integer, not XML/rung graph.
def reference(s,i,p):
    trip=not i['Valid'] or i['FixtureFault'] or i['StageTimeout']
    clear=i['Reset'] and not(trip or i['Start'] or i['Stop'] or s['run'])
    fault=trip or (s['fault'] and not clear)
    permit=not(trip or fault or i['Stop'] or i['Reset'])
    accepted=permit and s['armed'] and i['Start'] and not(s['run'] or s['done'])
    run=permit and ((s['run'] and not s['done']) or accepted)
    stage=s['stage']; complete=False
    if not run:stage=0
    elif accepted:stage=1
    elif stage and i[p['events'][stage-1]]:
        if stage==4:complete=True;stage=0
        else:stage+=1
    done=complete or (s['done'] and not(i['Reset'] or trip))
    armed=permit and not(run or i['Start'] or s['done'])
    s.update(run=run,done=done,fault=fault,stage=stage,armed=armed)
    out={'Run':run,'Done':done,'Fault':fault,'Ready':permit and armed and not(run or done),'Waiting':run and not done}
    out.update({f'S{n}':stage==n for n in range(1,5)})
    out.update({name:run and stage in stages for name,stages in zip(p['tokens'],p['mapping'])})
    return out
def report(path,code,p,qa):
    c=canvas.Canvas(str(path),pagesize=A4)
    rows=[('Scope',p['summary']),('Design','Four-stage state machine, snapshots prevent multiple-stage jumps per scan. Stop or fault deasserts every stage and token. Fault reset requires idle, healthy, released controls. Explicit virtual start after release.'),('Stage sequence','; '.join(f'{n+1}. {a} (input {b})' for n,(a,b) in enumerate(zip(p['stages'],p['events'])))),('Validation',f"{qa['scans']} actual graph replay scans; {qa['comparisons']} independent output comparisons; {qa['networks']} LD networks; PLCopen 2.01 schema validation passed."),('Limitations','Educational virtual Boolean fixture only. Native CODESYS import, compilation, PLC task configuration, visualization binding and runtime untested. No physical equipment, process safety, certification or field I/O. HMI tags are an import/layout plan, not native visualization.'),('Native acceptance','Import XML into a new CODESYS project, assign PLC_PRG to cyclic virtual task, compile, bind simulated inputs and outputs, run directed scenarios and observe actual online Ladder. Preserve original project.')]
    W,H=A4;c.setFillColorRGB(.05,.16,.28);c.rect(0,H-105,W,105,fill=1,stroke=0);c.setFillColorRGB(1,1,1);c.setFont('Helvetica-Bold',20);c.drawString(35,H-43,p['title']);c.setFont('Helvetica',11);c.drawString(35,H-64,code+' | PLCopen virtual design')
    y=H-132
    for k,v in rows:
        c.setFillColorRGB(.05,.24,.4);c.setFont('Helvetica-Bold',12);c.drawString(35,y,k);y-=17
        c.setFillColorRGB(.08,.08,.08);c.setFont('Helvetica',10)
        for line in simpleSplit(v,'Helvetica',10,W-70):c.drawString(35,y,line);y-=13
        y-=11
    c.setFont('Helvetica',8);c.drawString(35,30,'Simulation evidence only | 31 December 2026');c.save()
def build(item):
    code=item[0];p=spec(item);d=ROOT/code;d.mkdir(exist_ok=True)
    schema=ET.XMLSchema(ET.parse(str(ROOT/'tc6_xml_v201.xsd')))
    for fname,vendor in [('PLCopen_LD_v201.xml',False),('CODESYS_LD_Import_Candidate.xml',True)]:
        t=generate_xml(code,p,codesys=vendor);schema.assertValid(t);t.write(str(d/fname),xml_declaration=True,encoding='UTF-8',pretty_print=True)
    state,scan,count=get_graph(d/'CODESYS_LD_Import_Candidate.xml')
    ref=dict(run=False,done=False,fault=False,stage=0,armed=False)
    seq=[]
    def vector(label,**kw):seq.append((label,{**p['inputs'],**kw}))
    vector('released idle');vector('start',Start=True)
    for event in p['events']:vector('advance '+event,**{event:True})
    vector('done holds');vector('reset',Reset=True);vector('released idle');vector('restart',Start=True)
    vector('all inputs simultaneously',**dict.fromkeys(p['events'],True));vector('fault injection',FixtureFault=True);vector('invalid reset',Reset=True,Valid=False);vector('valid reset',Reset=True);vector('held start',Start=True);vector('released stop',Stop=True)
    vector('released idle');vector('restart',Start=True);vector('stop immediately',Stop=True);vector('release')
    rng=random.Random(20261231+int(code[:2]))
    for j in range(3000):
        v={k:(rng.random()<(.97 if k=='Valid' else .10 if k in ['FixtureFault','StageTimeout','Reset','Stop'] else .44)) for k in p['inputs']}
        seq.append(('seeded',v))
    result=[]
    for ix,(label,i) in enumerate(seq):
        scan(state,i);expected=reference(ref,i,p)
        assert all(state[k]==v for k,v in expected.items()),(code,ix,label,state,expected)
        assert sum(state['S'+str(n)] for n in range(1,5))<=1
        if i['Stop'] or state['Fault'] or i['Reset']: assert not any(state[k] for k in p['tokens'])
        result.append([ix,label,*[int(i[k]) for k in p['inputs']],*[int(state[k]) for k in p['outputs']]])
    write_csv(d/'Actual_XML_Replay.csv',['scan','case',*p['inputs'],*p['outputs']],result)
    write_csv(d/'Network_Index.csv',['network','coil','purpose','branches'],[[n,o,t,' OR '.join(' AND '.join(b) for b in paths)] for n,(t,o,paths) in enumerate(p['rungs'],1)])
    write_csv(d/'HMI_Tag_Map.csv',['tag','type','access','initial','widget'],[[k,'BOOL','virtual input' if k in p['inputs'] else 'read only',int(v),'button/toggle' if k in p['inputs'] else 'indicator'] for k,v in defaults(p).items()])
    x=20;boxes=[];height=190
    for j,(name,event) in enumerate(zip(p['stages'],p['events']),1):
        boxes.append(f'<rect x="{x}" y="45" width="210" height="95" rx="7" fill="#e4eef8" stroke="#163e6a"/><text x="{x+10}" y="72" font-size="15" fill="#163e6a">Stage {j}</text><text x="{x+10}" y="96" font-size="13">{escape(name)}</text><text x="{x+10}" y="118" font-size="12">{event}</text>')
        if j<4: boxes.append(f'<path d="M{x+210} 90h30l-8 -7m8 7l-8 7" fill="none" stroke="#163e6a" stroke-width="2"/>')
        x+=240
    (d/'HMI_Layout_Plan.svg').write_text('<svg xmlns="http://www.w3.org/2000/svg" width="970" height="190" viewBox="0 0 970 190"><rect width="970" height="190" fill="white"/><text x="20" y="25" font-size="18">'+escape(p['title'])+' | HMI plan (not native)</text>'+''.join(boxes)+'<text x="20" y="170" font-size="13">Virtual inputs • Ready / Run / Done / Fault • Read-only stage indicators</text></svg>')
    qa=dict(project=code,networks=count,scans=len(seq),comparisons=len(seq)*len(p['outputs']),xsd='PASS',native='NOT RUN',output='PASS')
    (d/'QA.json').write_text(json.dumps(qa,indent=2))
    (d/'README.md').write_text('# '+p['title']+'\n\n'+p['summary']+'\n\n## Stages\n'+''.join(f'- {a}: {b}\n' for a,b in zip(p['stages'],p['events']))+'\n## Verification\n'+str(qa)+'\n\nCODESYS XML import candidate only, native import and run NOT tested. Virtual controls only; no field I/O. HMI SVG/tag map are design plans.\n')
    report(d/'Technical_Report.pdf',code,p,qa)
    print(qa,flush=True);return qa
if __name__=='__main__':
    results=[build(s) for s in SPECS]
    (ROOT/'QA_Summary.json').write_text(json.dumps(results,indent=2))
    (ROOT/'README.md').write_text('# Five original industrial PLC virtual designs\n\nActual PLCopen XML graph replay versus separate state-machine reference. Native CODESYS not run. Educational virtual inputs only, no physical controller. Reproduce with python build_and_verify.py (lxml, reportlab). Generic PLCopen exporter and schema retained from prior project tooling.\n')
    paths=sorted(x for x in ROOT.rglob('*') if x.is_file() and x.name not in ['SHA256SUMS.txt','PLC_Overnight_B.zip'])
    (ROOT/'SHA256SUMS.txt').write_text(''.join(f'{hashlib.sha256(x.read_bytes()).hexdigest()}  {x.relative_to(ROOT)}\n' for x in paths))
    with zipfile.ZipFile(ROOT/'PLC_Overnight_B.zip','w',zipfile.ZIP_DEFLATED) as z:
        for x in paths+[ROOT/'SHA256SUMS.txt']:z.write(x,x.relative_to(ROOT))
    with zipfile.ZipFile(ROOT/'PLC_Overnight_B.zip') as z: assert z.testzip() is None
