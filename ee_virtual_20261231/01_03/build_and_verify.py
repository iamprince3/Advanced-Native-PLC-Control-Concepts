"""Original offline PLCopen LD source and actual independent reference checks.
No runtime/device mapping. Native CODESYS import/compile/run NOT RUN."""
from pathlib import Path
from lxml import etree as E
import csv,json,hashlib,random,html,sys,math
ROOT=Path(__file__).resolve().parent
SCHEMA=Path(sys.argv[1])
NS='http://www.plcopen.org/xml/tc6_0201'
XHTML='http://www.w3.org/1999/xhtml'
q=lambda n:f'{{{NS}}}{n}'
def save(p,data): p.write_text(data,encoding='utf-8')
def link(p,n,**a):return E.SubElement(p,q(n),**{k:str(v) for k,v in a.items()})
def h(p,n,text): E.SubElement(p,f'{{{XHTML}}}{n}').text=text
# Networks are OR of AND branches; negated contacts marked '!'. Outputs are
# purely abstract virtual state/readbacks. Each ordinary coil assigned once.
common_inputs={
 'xStart':'Momentary virtual START request; rising edge accepted only when eligible',
 'xStop':'Virtual STOP; priority, never tied to equipment',
 'xReset':'Virtual diagnostic RESET; active fault cannot be cleared',
 'xInputValid':'Fixture data validity; false blocks the model',
 'xFixtureFault':'Synthetic diagnostic fault injection'
}
COMMON_HEAD=[
 ('xStartEdge','Rising edge of virtual Start',[['xStart','!xPreviousStart']]),
]
COMMON_TAIL=[
 ('xPreviousStart','Store Start sample for next scan',[['xStart']])
]
def spec(code,title,inputs,net,steps,notes,invariant):
 return dict(code=code,title=title,inputs={**common_inputs,**inputs},net=net,steps=steps,notes=notes,invariant=invariant)
DG=spec('01_DG_AMF_VIRTUAL','DG AMF — abstract two-source load allocation',
 {'xGridAvailable':'Virtual preferred source availability',
  'xBackupReady':'Virtual secondary source availability (not generator start)',
  'xGridReported':'Simulated preferred-source occupancy feedback',
  'xBackupReported':'Simulated secondary-source occupancy feedback'},
 COMMON_HEAD+[
 ('xConflict','Detect impossible simultaneous virtual occupancy',[['xGridReported','xBackupReported']]),
 ('xFaultNow','Fixture invalid or conflicting report',[['!xInputValid'],['xFixtureFault'],['xConflict']]),
 ('xFaultLatch','Latch fault; Reset cannot clear an active fault',[['xFaultNow'],['xFaultLatch','!xReset']]),
 ('xRun','Hold virtual session; Stop/Reset/fault dominate',[['xStartEdge','!xStop','!xReset','!xFaultLatch'],['xRun','!xStop','!xReset','!xFaultLatch']]),
 ('xGridToken','Preferred source allocation token; secondary report blocks',[['xRun','xGridAvailable','!xBackupReported','!xFaultLatch']]),
 ('xBackupToken','Secondary allocation token only when preferred unavailable',[['xRun','!xGridAvailable','xBackupReady','!xGridReported','!xFaultLatch']]),
 ('xAwaiting','No allocation yet while session active',[['xRun','!xGridToken','!xBackupToken']]),
 ('xFeedbackNote','Display token / fixture report disagreement',[['xGridToken','!xGridReported'],['!xGridToken','xGridReported'],['xBackupToken','!xBackupReported'],['!xBackupToken','xBackupReported']]),
 ('xReadyToStart','Virtual availability indicator independent of commands',[['xInputValid','!xFixtureFault','!xConflict','!xFaultLatch','!xReset','!xStop']])
 ]+COMMON_TAIL,
 ['Idle / all allocation tokens false','Request active virtual session','Evaluate availability / incompatible feedback','Preferred or secondary token, or waiting','STOP or fault → all tokens false / reset when clear'],
 'No generator starting, real ATS sequence, physical timing, breaker wiring or voltage/frequency settings. The two outputs are classroom allocation tokens only. Feedback is injected manually from a fictional fixture; no equipment or field I/O.',
 'Preferred and secondary output tokens must never coexist; an invalid/conflicting fixture must suppress both.')
ALT=spec('02_ALTERNATOR_SYNC_VIRTUAL','Two alternators — abstract agreement and co-allocation',
 {'xRefAvailable':'Reference model availability',
  'xPeerAvailable':'Peer model availability',
  'xPairRequest':'Request to show co-allocation in the virtual model',
  'xReferenceValid':'Reference agreement fixture validity',
  'xPeerValid':'Peer agreement fixture validity',
  'xAgreement':'External fictional agreement flag; no phase/frequency thresholds',
  'xReferenceReported':'Reference virtual occupancy feedback',
  'xPeerReported':'Peer virtual occupancy feedback'},
 COMMON_HEAD+[
 ('xValidated','All abstract pair-agreement flags valid',[['xInputValid','xRefAvailable','xPeerAvailable','xReferenceValid','xPeerValid','xAgreement','xPairRequest','xReferenceReported']]),
 ('xConflict','Peer reported without all virtual conditions',[['xPeerReported','!xValidated']]),
 ('xFaultNow','Invalid fixture or inconsistent peer report',[['!xInputValid'],['xFixtureFault'],['xConflict']]),
 ('xFaultLatch','Persist fault until explicit clear reset',[['xFaultNow'],['xFaultLatch','!xReset']]),
 ('xRun','Run latch with Stop/Reset/fault dominance',[['xStartEdge','!xStop','!xReset','!xFaultLatch'],['xRun','!xStop','!xReset','!xFaultLatch']]),
 ('xReferenceToken','Reference viewing token only during valid session',[['xRun','xRefAvailable','!xFaultLatch']]),
 ('xPairToken','Co-allocation visualization gated by abstract agreement',[['xRun','xReferenceToken','xValidated','!xFaultLatch']]),
 ('xWaitingPair','Waiting for abstract co-allocation conditions',[['xRun','xPairRequest','!xPairToken']]),
 ('xFeedbackNote','Display reported peer vs co-allocation mismatch',[['xPairToken','!xPeerReported'],['!xPairToken','xPeerReported']]),
 ('xReadyToStart','Virtual session available',[['xInputValid','!xFixtureFault','!xConflict','!xFaultLatch','!xStop','!xReset']])
 ]+COMMON_TAIL,
 ['Idle (no tokens)','Reference-only virtual viewing','Pair requested: check externally supplied agreement booleans','Show co-allocation only with all fictional flags','Unexpected peer report / invalidity / STOP → fail state'],
 'No real synchronization method, phase-angle/frequency/voltage threshold, switching time, exciter, governor, breaker close command or protection commissioning. Tokens visualize a fictional agreement condition supplied by a test fixture, not a controller for paralleling alternators.',
 'Pair token implies reference token, all abstract validation flags, active session, and no fault; unexpected peer report must inhibit both.')
SOL=spec('03_SOLAR_GRID_VIRTUAL','Solar–grid hybrid — abstract source preference',
 {'xSolarAvailable':'Virtual solar energy model available',
  'xGridAvailable':'Virtual grid model available',
  'xReserveOK':'Fictional reserve availability flag (no battery threshold)',
  'xPreferSolar':'Classroom preference toggle',
  'xSolarReported':'Fixture reports solar occupancy',
  'xGridReported':'Fixture reports grid occupancy',
  'xOtherSourceReported':'Fixture reports incompatible third source; blocks session'},
 COMMON_HEAD+[
 ('xSolarEligible','Solar model available with fictional reserve',[['xSolarAvailable','xReserveOK']]),
 ('xConflict','Incompatible occupancy reports',[['xSolarReported','xGridReported'],['xOtherSourceReported']]),
 ('xFaultNow','Fault on invalid or incompatible fixture',[['!xInputValid'],['xFixtureFault'],['xConflict']]),
 ('xFaultLatch','Latched virtual diagnostic',[['xFaultNow'],['xFaultLatch','!xReset']]),
 ('xRun','Active virtual session; Stop/Reset/fault dominate',[['xStartEdge','!xStop','!xReset','!xFaultLatch'],['xRun','!xStop','!xReset','!xFaultLatch']]),
 ('xChooseSolar','Preference or unavailable grid; no physical transfer',[['xSolarEligible','xPreferSolar'],['xSolarEligible','!xGridAvailable']]),
 ('xSolarToken','Exclusive allocation token without grid occupancy',[['xRun','xChooseSolar','!xGridReported','!xFaultLatch']]),
 ('xGridToken','Exclusive allocation token without solar occupancy',[['xRun','!xChooseSolar','xGridAvailable','!xSolarReported','!xFaultLatch']]),
 ('xAwaiting','Waiting for eligible compatible source',[['xRun','!xSolarToken','!xGridToken']]),
 ('xFeedbackNote','Display predicted vs fixture occupancy disagreement',[['xSolarToken','!xSolarReported'],['!xSolarToken','xSolarReported'],['xGridToken','!xGridReported'],['!xGridToken','xGridReported']]),
 ('xReadyToStart','Virtual session available',[['xInputValid','!xFixtureFault','!xConflict','!xFaultLatch','!xStop','!xReset']])
 ]+COMMON_TAIL,
 ['Idle / all tokens false','Run requested with valid fictional model','Select preferred eligible source or alternate','Show exclusive token only with compatible model feedback','Third source / invalid fixture / STOP → fail state'],
 'No inverter controls, islanding, grid connection, physical transfer, real BMS threshold or interconnection approval. Third-source report is a simulated incompatibility flag only, not a real control interface.',
 'Solar and grid tokens never coexist, third-source report suppresses both, and an ineligible solar model cannot get token.')
SPECS=[DG,ALT,SOL]
SC=E.XMLSchema(E.parse(str(SCHEMA)))
def xml(spec):
 code=spec['code'];nsmap={None:NS,'xhtml':XHTML}
 root=E.Element(q('project'),nsmap=nsmap)
 link(root,'fileHeader',companyName='Independent virtual engineering study',productName='PLCopen XML source candidate',productVersion='1.0',creationDateTime='2026-12-31T00:00:00Z')
 ch=link(root,'contentHeader',name=code,version='1.0',language='en')
 ci=link(ch,'coordinateInfo')
 for n in ['fbd','ld','sfc']:link(link(ci,n),'scaling',x=1,y=1)
 types=link(root,'types');link(types,'dataTypes');pou=link(link(types,'pous'),'pou',name='PLC_PRG',pouType='program')
 interface=link(pou,'interface');local=link(interface,'localVars')
 names=list(spec['inputs'])+[n[0] for n in spec['net']]
 assert len(set(names))==len(names)
 for name in names:
  v=link(local,'variable',name=name);link(link(v,'type'),'BOOL')
 body=link(link(pou,'body'),'LD')
 lr=link(body,'leftPowerRail',localId=0);link(lr,'position',x=0,y=0);link(lr,'connectionPointOut',formalParameter='none')
 idx=1
 for row,(out,title,branches) in enumerate(spec['net'],1):
  y=row*180
  comment=link(body,'comment',localId=idx,width=0,height=0);idx+=1;link(comment,'position',x=0,y=y);h(link(comment,'content'),'xhtml',title)
  vendor=link(body,'vendorElement',localId=idx);idx+=1;link(vendor,'position',x=0,y=y);h(link(vendor,'alternativeText'),'xhtml',f'Network {row}: {title}')
  data=link(link(vendor,'addData'),'data',name='http://www.3s-software.com/plcopenxml/fbdelementtype',handleUnknown='implementation')
  E.SubElement(data,'ElementType').text='networktitle'
  ends=[]
  for b,branch in enumerate(branches):
   prev=0
   for col,term in enumerate(branch):
    var=term.lstrip('!');assert var in names
    n=link(body,'contact',localId=idx,negated='true' if term.startswith('!') else 'false',storage='none',edge='none')
    link(n,'position',x=90+110*col,y=y+40+b*26);link(link(n,'connectionPointIn'),'connection',refLocalId=prev)
    link(n,'connectionPointOut');link(n,'variable').text=var;prev=idx;idx+=1
   ends.append(prev)
  coil=link(body,'coil',localId=idx,negated='false',storage='none');idx+=1
  link(coil,'position',x=1000,y=y+40);cp=link(coil,'connectionPointIn')
  for end in ends:link(cp,'connection',refLocalId=end)
  link(coil,'connectionPointOut');link(coil,'variable').text=out
 rr=link(body,'rightPowerRail',localId=2147483646);link(rr,'position',x=1130,y=0);link(rr,'connectionPointIn')
 d=link(link(pou,'addData'),'data',name='http://www.3s-software.com/plcopenxml/interfaceasplaintext',handleUnknown='implementation')
 plain=E.SubElement(d,'InterfaceAsPlainText')
 h(plain,'xhtml','PROGRAM PLC_PRG\nVAR\n'+''.join(f'    {name} : BOOL;\n' for name in names)+'END_VAR\n')
 link(link(root,'instances'),'configurations')
 return E.tostring(root,encoding='UTF-8',xml_declaration=True,pretty_print=True)
# Independent expected model: direct expressions written separately from XML
# and independently of SOP evaluator. State updates are evaluated in scan order.
def ref(code,prev,i):
 g=dict(i);start=i['xStart'] and not prev.get('xPreviousStart',False)
 if code.startswith('01'):
  conflict=i['xGridReported'] and i['xBackupReported']
 elif code.startswith('02'):
  valid=all(i[n] for n in ('xInputValid','xRefAvailable','xPeerAvailable','xReferenceValid','xPeerValid','xAgreement','xPairRequest','xReferenceReported'))
  g['xValidated']=valid;conflict=i['xPeerReported'] and not valid
 else:
  elig=i['xSolarAvailable'] and i['xReserveOK'];g['xSolarEligible']=elig
  conflict=(i['xSolarReported'] and i['xGridReported']) or i['xOtherSourceReported']
 fault=not i['xInputValid'] or i['xFixtureFault'] or conflict
 latch=fault or (prev.get('xFaultLatch',False) and not i['xReset'])
 run=(start or prev.get('xRun',False)) and not (i['xStop'] or i['xReset'] or latch)
 g.update(xStartEdge=start,xConflict=conflict,xFaultNow=fault,xFaultLatch=latch,xRun=run)
 if code.startswith('01'):
  a=run and i['xGridAvailable'] and not i['xBackupReported']
  b=run and not i['xGridAvailable'] and i['xBackupReady'] and not i['xGridReported']
  g.update(xGridToken=a,xBackupToken=b,xAwaiting=run and not (a or b),xFeedbackNote=(a!=i['xGridReported']) or (b!=i['xBackupReported']))
 elif code.startswith('02'):
  a=run and i['xRefAvailable'];b=run and a and g['xValidated']
  g.update(xReferenceToken=a,xPairToken=b,xWaitingPair=run and i['xPairRequest'] and not b,xFeedbackNote=b!=i['xPeerReported'])
 else:
  choose=elig and (i['xPreferSolar'] or not i['xGridAvailable'])
  a=run and choose and not i['xGridReported'];b=run and not choose and i['xGridAvailable'] and not i['xSolarReported']
  g.update(xChooseSolar=choose,xSolarToken=a,xGridToken=b,xAwaiting=run and not(a or b),xFeedbackNote=(a!=i['xSolarReported']) or (b!=i['xGridReported']))
 g['xReadyToStart']=i['xInputValid'] and not(i['xFixtureFault'] or conflict or latch or i['xStop'] or i['xReset'])
 g['xPreviousStart']=i['xStart']
 return g
class LDEval:
 def __init__(self,data):
  root=E.fromstring(data);self.nodes={int(n.get('localId')):n for n in root.find('.//'+q('LD'))}
  self.coils=[n for n in self.nodes.values() if n.tag==q('coil')]
  self.outputs=[n.findtext(q('variable')) for n in self.coils]
  self.connections=0
  for node in self.nodes.values():
   for c in node.findall('.//'+q('connection')):
    assert int(c.get('refLocalId')) in self.nodes
    self.connections+=1
 def apply(self,prev,i):
  state={**{n:False for n in self.outputs},**prev,**i}
  def evalnode(n,seen):
   assert n not in seen,'cycle in graph'
   node=self.nodes[n]
   if node.tag==q('leftPowerRail'):return True
   cp=node.find(q('connectionPointIn'));assert cp is not None
   val=any(evalnode(int(c.get('refLocalId')),seen|{n}) for c in cp.findall(q('connection')))
   if node.tag==q('contact'):
    b=state[node.findtext(q('variable'))]
    return val and (not b if node.get('negated')=='true' else b)
   assert node.tag==q('coil');return val
  for n in self.coils:state[n.findtext(q('variable'))]=bool(evalnode(int(n.get('localId')),set()))
  return state
def verify(spec,data):
 root=E.fromstring(data);SC.assertValid(root);L=LDEval(data);names=list(spec['inputs']);out=L.outputs
 # Isolated state and directed scenario cases. Defaults all false except valid.
 baseline={k:False for k in names};baseline['xInputValid']=True
 if spec is DG:baseline.update(xGridAvailable=True,xBackupReady=True)
 if spec is ALT:baseline.update(xRefAvailable=True,xPeerAvailable=True,xReferenceValid=True,xPeerValid=True,xAgreement=True,xReferenceReported=True)
 if spec is SOL:baseline.update(xSolarAvailable=True,xGridAvailable=True,xReserveOK=True,xPreferSolar=True)
 directed=[]
 def event(name,patch,expected):directed.append((name,patch,expected))
 event('initial idle',{}, {'xRun':False,'xFaultLatch':False})
 event('start rising',{'xStart':True},{'xRun':True})
 event('start held',{'xStart':True},{'xStartEdge':False,'xRun':True})
 event('stop dominates held start',{'xStart':True,'xStop':True},{'xRun':False})
 event('no restart on held start',{'xStart':True},{'xRun':False})
 event('start released',{}, {'xRun':False})
 event('start again',{'xStart':True},{'xRun':True})
 if spec is DG:
  event('preferred allocation',{}, {'xGridToken':True,'xBackupToken':False})
  event('incompatible reported preferred blocks backup',{'xGridAvailable':False,'xGridReported':True},{'xBackupToken':False,'xAwaiting':True})
  event('backup token when eligible',{'xGridAvailable':False},{'xBackupToken':True,'xGridToken':False})
  event('both occupancy reports',{'xGridReported':True,'xBackupReported':True},{'xRun':False,'xFaultLatch':True,'xGridToken':False,'xBackupToken':False})
 elif spec is ALT:
  event('reference-only',{}, {'xReferenceToken':True,'xPairToken':False})
  event('pair token eligible abstractly',{'xPairRequest':True},{'xPairToken':True})
  event('agreement removed, peer not reported',{'xPairRequest':True,'xAgreement':False},{'xPairToken':False,'xWaitingPair':True})
  event('unexpected peer report causes fault',{'xPairRequest':True,'xAgreement':False,'xPeerReported':True},{'xRun':False,'xFaultLatch':True,'xPairToken':False,'xReferenceToken':False})
 else:
  event('solar preferred',{}, {'xSolarToken':True,'xGridToken':False})
  event('reserve false but solar reported blocks grid',{'xReserveOK':False,'xSolarReported':True},{'xSolarToken':False,'xGridToken':False,'xAwaiting':True})
  event('grid token selected, no solar report',{'xReserveOK':False},{'xGridToken':True,'xSolarToken':False})
  event('incompatible third source',{'xOtherSourceReported':True},{'xRun':False,'xFaultLatch':True,'xSolarToken':False,'xGridToken':False})
 event('active fault survives reset',{'xReset':True,'xFixtureFault':True},{'xRun':False,'xFaultLatch':True})
 event('clear without reset retains latch',{}, {'xFaultLatch':True})
 event('clear plus reset',{'xReset':True},{'xRun':False,'xFaultLatch':False})
 event('fresh restart',{'xStart':True},{'xRun':True})
 event('invalid data while running',{'xInputValid':False},{'xRun':False,'xFaultLatch':True})
 # Test restart with all state cleared as a separate fixture.
 cases=[];prev={};rp={};checks=0;invariants=0
 def one(i,n,expected=None):
  nonlocal prev,rp,checks,invariants
  actual=L.apply(prev,i);r=ref(spec['code'],rp,i)
  for k in out:assert actual[k]==r[k],(spec['code'],n,k,actual[k],r[k]);checks+=1
  if expected:
   for k,v in expected.items():assert actual[k]==v,(spec['code'],n,k,v,actual[k]);checks+=1
  if spec is DG:assert not(actual['xGridToken'] and actual['xBackupToken']);invariants+=1
  elif spec is ALT:assert not actual['xPairToken'] or (actual['xReferenceToken'] and actual['xValidated']);invariants+=1
  else:assert not(actual['xSolarToken'] and actual['xGridToken']);assert not actual['xSolarToken'] or actual['xSolarEligible'];invariants+=2
  if actual['xFaultLatch'] or i['xStop'] or i['xReset'] or not i['xInputValid']:
   toks=[k for k in out if k.endswith('Token')]
   assert not any(actual[k] for k in toks);invariants+=1
  prev={k:actual[k] for k in out};rp={k:r[k] for k in out}
  return actual
 for name,patch,expected in directed:
  i={**baseline,**patch};a=one(i,name,expected)
  cases.append([name,json.dumps(i,sort_keys=True),json.dumps(expected,sort_keys=True),json.dumps({k:a[k] for k in out},sort_keys=True),'PASS'])
 prev={};rp={}
 a=one(baseline,'cold restart',{'xRun':False,'xFaultLatch':False})
 cases.append(['cold restart',json.dumps(baseline),json.dumps({'xRun':False,'xFaultLatch':False}),json.dumps({k:a[k] for k in out}),'PASS'])
 rng=random.Random(20261231+SPECS.index(spec))
 for n in range(6000):
  # Biased to sample normal operation as well as fault and inconsistent inputs.
  if n%199==0:prev={};rp={}
  i=dict(baseline)
  for k in i:
   prob=.12 if k in ('xStop','xReset','xFixtureFault') else .32
   if rng.random()<prob:i[k]=not i[k]
  one(i,f'random-{n}')
 return dict(native_Codesys='NOT RUN',schema='PLCopen 2.01 XSD PASS',networks=len(out),connection_references=L.connections,directed_cases=len(cases),random_scans=6000,comparison_assertions=checks,invariant_assertions=invariants),cases
def csvwrite(p,header,rows):
 with p.open('w',newline='',encoding='utf-8') as f:csv.writer(f).writerows([header,*rows])
def diagram(spec):
 # Original conceptual sequence graphics, not a native visualization capture.
 w=900;h=490
 a=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><rect width="{w}" height="{h}" fill="#f5f8fc"/><text x="45" y="42" font-family="Arial" font-size="24" font-weight="bold" fill="#16324f">{html.escape(spec["title"])}</text><text x="45" y="66" font-family="Arial" font-size="14" fill="#46586b">Conceptual virtual state diagram • NOT a native HMI / switching procedure</text>']
 for i,step in enumerate(spec['steps']):
  y=88+i*71
  a.append(f'<rect x="45" y="{y}" width="810" height="48" rx="9" fill="{["#dceaf7","#cfe7dc","#fff0cc","#dceaf7","#f5dadd"][i]}" stroke="#37546d"/><text x="67" y="{y+29}" font-family="Arial" font-size="17" fill="#172f48">{i+1}. {html.escape(step)}</text>')
  if i<4:a.append(f'<path d="M450 {y+48} V{y+69}" stroke="#37546d" stroke-width="3"/><path d="M443 {y+62} L450 {y+69} L457 {y+62}" fill="none" stroke="#37546d" stroke-width="2"/>')
 a.append('<text x="45" y="466" font-family="Arial" font-size="15" fill="#9c1a29">Simulation-only abstract tokens; no device mapping or physical commissioning.</text></svg>')
 return ''.join(a)
for spec in SPECS:
 p=ROOT/spec['code'];p.mkdir(exist_ok=True);(p/'source').mkdir(exist_ok=True);(p/'hmi').mkdir(exist_ok=True);(p/'verification').mkdir(exist_ok=True)
 data=xml(spec)
 qa,cases=verify(spec,data)
 (p/'source/PLCopen_2_01.xml').write_bytes(data)
 # Same legacy namespace adaptation used in the existing portfolio; target
 # importer not available, so only canonical 2.01 is schema-validated.
 (p/'source/CODESYS_Import_Candidate.xml').write_bytes(data.replace(NS.encode(),b'http://www.plcopen.org/xml/tc6_0200'))
 save(p/'source/network_index.json',json.dumps([dict(network=i,coil=n,title=t,branches=b) for i,(n,t,b) in enumerate(spec['net'],1)],indent=2))
 names=list(spec['inputs']);outs=[n[0] for n in spec['net']]
 table=[[f'PLC_PRG.{k}', 'BOOL','FALSE','Virtual fixture input',v,'toggle/momentary' if k in ('xStart','xStop','xReset') else 'toggle'] for k,v in spec['inputs'].items()]
 table += [[f'PLC_PRG.{k}','BOOL','FALSE','Read-only internal signal',title,'status lamp'] for k,title,_ in spec['net']]
 csvwrite(p/'hmi/tag_table.csv',['tag','type','initial','scope','meaning','widget proposal'],table)
 layout=[]
 for j,(tag,typ,initial,scope,meaning,widget) in enumerate(table):
  x=25 if scope.startswith('Virtual') else 660
  idx=j if scope.startswith('Virtual') else j-len(names)
  layout.append(dict(tag=tag,widget=widget,mode='write_fixture_only' if scope.startswith('Virtual') else 'read_only',x=x,y=90+idx*43,width=595,height=37))
 # Independent layout bounds/overlap pass; planned 1280x800, no HMI UI built.
 for ob in layout:assert 0<=ob['x'] and ob['x']+ob['width']<=1280 and 0<=ob['y'] and ob['y']+ob['height']<=800
 for i,a in enumerate(layout):
  for b in layout[i+1:]:assert a['x']+a['width']<=b['x'] or b['x']+b['width']<=a['x'] or a['y']+a['height']<=b['y'] or b['y']+b['height']<=a['y']
 qa['planned_hmi_bindings']=len(layout);qa['hmi_layout']='1280x800 plan bounds/overlap PASS; native HMI NOT BUILT'
 save(p/'hmi/typed_layout_plan.json',json.dumps(dict(viewport=[1280,800],status='PLAN ONLY; native HMI NOT BUILT',widgets=layout),indent=2))
 save(p/'hmi/sequence_diagram.svg',diagram(spec))
 csvwrite(p/'verification/independent_directed_results.csv',['case','fixture_input','expected_subset','observed_XML_reference_model','result'],cases)
 csvwrite(p/'verification/native_acceptance_plan.csv',['case','expected_subset','native_status'],[[c[0],c[2],'NOT RUN'] for c in cases])
 save(p/'verification/actual_reference_results.json',json.dumps(qa,indent=2))
 readme=f"""# {spec['title']}

**Educational virtual project | Target CODESYS V3.5.22.50 | Native import, compile, runtime, HMI and physical operation: NOT RUN.**

## Model and limits
{spec['notes']}

Invariant: {spec['invariant']}

All variables are fictional Boolean fixtures and internal visualization tokens. No physical output addresses, equipment settings, engineering units, timer thresholds or field wiring are included. Nonretentive initial state is FALSE for every variable; choose valid virtual inputs, then pulse virtual START. STOP and fault dominate; RESET cannot clear an active fault. Holding START cannot restart after STOP/RESET; a new rising edge is required. The task cycle is an abstract scan, not a physical timing specification.

## LD source and independent validation
- {qa['networks']} graphical ordinary-coil networks; {qa['connection_references']} exact graph reference checks.
- PLCopen 2.01 canonical XML validated against the official schema. Candidate 2.00 namespace variant follows existing portfolio convention, but import compatibility is unverified.
- {qa['directed_cases']} directed cases and {qa['random_scans']:,} deterministic random scans executed offline by reading actual PLCopen LD XML graph and comparing independently written reference expressions. {qa['comparison_assertions']:,} comparisons and {qa['invariant_assertions']:,} invariant assertions PASS. These are not native CODESYS assertions.
- {qa['planned_hmi_bindings']} typed planned HMI bindings, 1280x800 layout bounds and overlap checked. No native GUI or screenshots.

Source: [Canonical PLCopen](source/PLCopen_2_01.xml) · [Import candidate](source/CODESYS_Import_Candidate.xml) · [Network index](source/network_index.json)

HMI: [Tag table](hmi/tag_table.csv) · [Layout plan](hmi/typed_layout_plan.json) · [Conceptual sequence](hmi/sequence_diagram.svg)

Evidence: [actual offline results](verification/actual_reference_results.json) · [directed cases](verification/independent_directed_results.csv) · [native acceptance plan — NOT RUN](verification/native_acceptance_plan.csv)

## Isolated software-only reproduction
After explicit authorized PC access, create a separate software-simulation CODESYS workspace and import PLCopen XML as a candidate; configure only an isolated cyclic virtual program, do not map an actual device or I/O. Native importer may require adaptation; save real compiler/import diagnostics. Verify the supplied native acceptance plan in the simulator, then implement native Visualization using the planned tags only. Stop and close the isolated simulation after testing. Never connect to machinery or physical electrical equipment.

Offline reference reproduction: from package root run `python build_and_verify.py /path/to/official/tc6_xml_v201.xsd` in a disposable copy. Requires Python and lxml; overwrites generated package files in that copy. Official source: https://www.plcopen.org/downloads/. XSD SHA-256 recorded in root results. 
"""
 save(p/'README.md',readme)
 print(spec['code'],json.dumps(qa))
summary={'scope':'offline PLCopen Ladder graphical XML schema and independent reference tests; native CODESYS NOT RUN','official_schema_sha256':hashlib.sha256(SCHEMA.read_bytes()).hexdigest(),'projects':[json.loads((ROOT/s['code']/'verification/actual_reference_results.json').read_text()) for s in SPECS]}
save(ROOT/'ACTUAL_VALIDATION.json',json.dumps(summary,indent=2))
