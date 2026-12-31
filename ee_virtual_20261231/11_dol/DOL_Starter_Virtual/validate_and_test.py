from pathlib import Path
from lxml import etree as E
import hashlib,zipfile,json,csv,random,itertools,re,sys
ROOT=Path(__file__).resolve().parent;NS='http://www.plcopen.org/xml/tc6_0201';N={'p':NS};xml=ROOT/'DOL_Starter_Ladder.plcopen.xml';raw=xml.read_bytes();doc=E.fromstring(raw)
# Validate actual official TC6 2.01 schema, optionally provided as extracted file or ZIP.
schema_path=Path(sys.argv[1]) if len(sys.argv)>1 else ROOT.parent/'PLCopen_TC6_201_official.zip'
schema_raw=zipfile.ZipFile(schema_path).read('tc6_xml_v201.xsd') if schema_path.suffix=='.zip' else schema_path.read_bytes();schema=E.XMLSchema(E.fromstring(schema_raw));assert schema.validate(doc),schema.error_log
pou=doc.xpath('/p:project/p:types/p:pous/p:pou',namespaces=N);assert len(pou)==1 and pou[0].get('name')=='PRG_DOL' and pou[0].get('pouType')=='program';assert not doc.xpath('//p:ST',namespaces=N)
ld=pou[0].find('p:body/p:LD',N);decl=pou[0].find('p:interface/p:localVars',N)
vars={v.get('name'):v for v in decl.findall('p:variable',N)}
initial={name:v.find('p:initialValue/p:simpleValue',N).get('value')=='TRUE' for name,v in vars.items() if v.find('p:type/p:BOOL',N) is not None}
def tag(e):return E.QName(e).localname
elements=[e for e in ld if isinstance(e.tag,str)];by_id={int(e.get('localId')):e for e in elements};assert len(elements)==len(by_id)
for e in elements:
 for ref in e.xpath('.//p:connection/@refLocalId',namespaces=N):assert int(ref) in by_id
for c in ld.xpath('./p:contact | ./p:coil',namespaces=N):assert c.findtext('p:variable',namespaces=N) in initial
coils=ld.findall('p:coil',N);blocks=ld.findall('p:block',N);assert len(coils)==28 and len(blocks)==3 and len({c.findtext('p:variable',namespaces=N) for c in coils})==28
assert all(b.get('typeName')=='TON' and b.get('instanceName') in vars and vars[b.get('instanceName')].find('p:type/p:derived',N).get('name')=='TON' for b in blocks)
assert len(ld.xpath('./p:vendorElement',namespaces=N))==28;assert not re.search(rb'%[IQM][XWDB]?\d',raw,re.I);assert not doc.xpath('//p:instances/p:configurations/*',namespaces=N)
# Actual XML DAG walker. Each input pin ORs upstream branch connections.
class XMLScan:
 def __init__(self):self.v=initial.copy();self.timer={};self.ms=0
 def step(self,inputs):
  self.v.update(inputs);done={}
  def pin(cp):return any(value(int(c.get('refLocalId')),c.get('formalParameter')) for c in cp.findall('p:connection',N))
  def value(i,param=None):
   e=by_id[i];t=tag(e)
   if t=='leftPowerRail':return True
   if t=='contact':
    v=self.v[e.findtext('p:variable',namespaces=N)];return pin(e.find('p:connectionPointIn',N)) and (not v if e.get('negated')=='true' else v)
   if t=='inVariable':return int(re.fullmatch(r'T#(\d+)ms',e.findtext('p:expression',namespaces=N)).group(1))
   if t=='block':
    if i not in done:
     a={x.get('formalParameter'):x.find('p:connectionPointIn',N) for x in e.findall('p:inputVariables/p:variable',N)}
     en=pin(a['IN']);pt=value(int(a['PT'].find('p:connection',N).get('refLocalId')));old=self.timer.get(i)
     # TON rising edge begins at elapsed 0; subsequent 20 ms cyclic scans advance.
     et=0 if not en or old is None or not old[0] else min(pt,old[1]+20);self.timer[i]=(en,et);done[i]={'Q':en and et>=pt,'ET':et}
    assert param in done[i];return done[i][param]
   raise AssertionError((i,t,param))
  for c in coils:self.v[c.findtext('p:variable',namespaces=N)]=pin(c.find('p:connectionPointIn',N))
  assert len(done)==3,'each Standard TON evaluated once in each scan';self.ms+=20;return self.v.copy()
# Independently authored reference state machine using absolute time, not XML/DNF.
class Reference:
 def __init__(self):self.ms=0;self.s=initial.copy();self.started={}
 def step(self,i):
  s=self.s;s.update(i);now=self.ms
  def delay(key,on,pt):
   if not on:self.started.pop(key,None);return False
   if key not in self.started:self.started[key]=now
   return now-self.started[key]>=pt
  se=s['xStartCmd'] and not s['xPrevStart'];ae=s['xAckCmd'] and not s['xPrevAck'];re=s['xResetCmd'] and not s['xPrevReset'];permit=s['xPowerOK'] and s['xEStopOK'] and s['xThermalOK'];oldcmd=s['xCmd'];armed=s['xStartArmed'];oldfault=s['xFaultLatch'];oldack=s['xAckLatch'];oldrun=s['xRunLatch']
  model=delay('model',oldcmd and s['xPowerOK'] and not s['xSimNoPickup'],100);fb=model or s['xSimWeld'];pu=delay('pickup',oldcmd and not fb,500);wd=delay('drop',not oldcmd and fb,300)
  causes={'xTripEStop':not s['xEStopOK'],'xTripThermal':not s['xThermalOK'],'xTripPickup':pu,'xTripWeld':wd};demand=any(causes.values());new=any(on and not s[k] for k,on in causes.items())
  reset=re and oldfault and oldack and permit and not(demand or fb or s['xStartCmd'] or s['xStopCmd'] or oldcmd)
  for k,on in causes.items():s[k]=False if reset else s[k] or on
  fault=False if reset else oldfault or demand;ack=(oldack or (ae and fault)) and fault and not(reset or new)
  start=se and armed and permit and not(fault or s['xStopCmd'] or s['xResetCmd'] or fb);run=(oldrun or start) and permit and not(fault or s['xStopCmd'] or s['xResetCmd']);cmd=run and permit and not(fault or s['xStopCmd'] or s['xResetCmd']);arm=permit and not(s['xStopCmd'] or s['xResetCmd'] or fault or s['xStartCmd'])
  s.update(xStartEdge=se,xAckEdge=ae,xResetEdge=re,xPermit=permit,xPickupModelQ=model,xFeedback=fb,xPickupTimeout=pu,xWeldTimeout=wd,xFaultDemand=demand,xNewFault=new,xResetAccepted=reset,xFaultLatch=fault,xAckLatch=ack,xStartPulse=start,xRunLatch=run,xCmd=cmd,xStartArmed=arm,xReady=arm and permit and not(fault or fb or cmd or s['xStopCmd'] or s['xResetCmd']),xRunning=cmd and fb,xAwaitFeedback=cmd and not fb,xAlarmUnacked=fault and not ack,xPrevStart=s['xStartCmd'],xPrevReset=s['xResetCmd'],xPrevAck=s['xAckCmd'])
  self.ms+=20;return s.copy()
input_names=['xStartCmd','xStopCmd','xResetCmd','xAckCmd','xPowerOK','xEStopOK','xThermalOK','xSimNoPickup','xSimWeld']
rows=[];cases=[];comparisons=0;assertions=0
class Rig:
 def __init__(self,case):self.name=case;self.a=XMLScan();self.b=Reference();self.i={k:initial[k] for k in input_names};self.v=initial
 def step(self,n=1,**changes):
  global comparisons,assertions
  self.i.update(changes)
  for _ in range(n):
   self.v=self.a.step(self.i);ref=self.b.step(self.i);assert self.v==ref,(self.name,self.a.ms,{k:(v,ref[k]) for k,v in self.v.items() if v!=ref[k]});comparisons+=1
   assert not self.v['xCmd'] or (self.i['xPowerOK'] and self.i['xEStopOK'] and self.i['xThermalOK'] and not self.i['xStopCmd'] and not self.i['xResetCmd'] and not self.v['xFaultLatch']);assertions+=1
   if self.name!='random':rows.append(dict(case=self.name,scan_ms=self.a.ms-20,**{k:int(v) for k,v in self.v.items()}))
  return self.v
 def expect(self,**expected):
  global assertions
  for k,v in expected.items():assert self.v[k]==v,(self.name,self.a.ms,k,self.v[k],v);assertions+=1
 def run(self):self.step(xPowerOK=True);self.step(xStartCmd=True);self.step(n=7,xStartCmd=False);self.expect(xCmd=True,xRunning=True)
 def ack(self):self.step(xAckCmd=True);self.step(xAckCmd=False)
 def reset(self):self.step(xResetCmd=True);self.step(xResetCmd=False)
def case(name,fn):r=Rig(name);fn(r);cases.append({'name':name,'status':'PASS','scans':r.a.ms//20})
def cold(r):r.step(n=8,xPowerOK=True,xStartCmd=True);r.expect(xCmd=False);r.step(xStartCmd=False);r.expect(xReady=True);r.step(xStartCmd=True);r.expect(xCmd=True,xAwaitFeedback=True);r.step(7,xStartCmd=False);r.expect(xRunning=True)
case('Cold boot held Start; release and fresh edge; normal pickup',cold)
def stop(r):r.run();r.step(xStartCmd=True,xStopCmd=True);r.expect(xCmd=False,xRunLatch=False);r.step(30,xStopCmd=False);r.expect(xCmd=False);r.step(xStartCmd=False);r.step(xStartCmd=True);r.expect(xCmd=True)
case('Simultaneous Start/Stop; held Start cannot restart',stop)
def thermal(r):r.run();r.step(xThermalOK=False);r.expect(xCmd=False,xFaultLatch=True,xTripThermal=True,xAlarmUnacked=True);r.step(xResetCmd=True);r.expect(xFaultLatch=True);r.step(xResetCmd=False);r.ack();r.expect(xAckLatch=True,xFaultLatch=True,xAlarmUnacked=False);r.reset();r.expect(xFaultLatch=True);r.step(xThermalOK=True);r.reset();r.expect(xFaultLatch=False,xCmd=False,xTripThermal=False);r.step();r.step(xStartCmd=True);r.expect(xCmd=True)
case('Thermal trip, ACK not reset, unsafe reset denied, healthy restart',thermal)
def estop(r):r.run();r.step(xEStopOK=False);r.expect(xCmd=False,xTripEStop=True);r.ack();r.step(xEStopOK=True,xStartCmd=True);r.reset();r.expect(xFaultLatch=True,xCmd=False);r.step(xStartCmd=False);r.reset();r.expect(xFaultLatch=False,xCmd=False)
case('Emergency-stop trip and reset requires released Start',estop)
def power(r):r.run();r.step(xPowerOK=False,xStartCmd=True);r.expect(xCmd=False,xFaultLatch=False);r.step(20,xPowerOK=True);r.expect(xCmd=False);r.step(xStartCmd=False);r.step(xStartCmd=True);r.expect(xCmd=True)
case('Power recovery anti-restart with held Start',power)
def pickup(r):r.step(xPowerOK=True,xSimNoPickup=True);r.step(xStartCmd=True);r.step(25,xStartCmd=False);r.expect(xCmd=True,xPickupTimeout=False);r.step();r.expect(xPickupTimeout=True,xTripPickup=True,xFaultLatch=True,xCmd=False);r.step();r.expect(xPickupTimeout=False,xTripPickup=True);r.ack();r.step(xSimNoPickup=False);r.reset();r.expect(xCmd=False,xFaultLatch=False)
case('Failed pickup timer exactly 500ms after first supervised scan',pickup)
def weld(r):r.run();r.step(xSimWeld=True,xStopCmd=True);r.expect(xCmd=False,xFeedback=True);r.step(15,xStopCmd=False);r.expect(xWeldTimeout=False);r.step();r.expect(xWeldTimeout=True,xTripWeld=True,xFaultLatch=True,xCmd=False);r.ack();r.reset();r.expect(xFaultLatch=True);r.step(xSimWeld=False);r.reset();r.expect(xFaultLatch=False,xTripWeld=False,xCmd=False)
case('Dropout weld timeout 300ms; reset barred until feedback opens',weld)
def preweld(r):r.step(xPowerOK=True,xSimWeld=True);r.step(xStartCmd=True);r.expect(xCmd=False);r.step(16,xStartCmd=False);r.expect(xTripWeld=True,xFaultLatch=True)
case('Already closed feedback blocks start before dropout timer expires',preweld)
def cause(r):r.run();r.step(xThermalOK=False);r.ack();r.expect(xAckLatch=True);r.step(xEStopOK=False);r.expect(xAckLatch=False,xAlarmUnacked=True,xTripEStop=True,xTripThermal=True);r.ack();r.expect(xAckLatch=True)
case('Second fault cause invalidates prior ACK',cause)
def heldreset(r):r.run();r.step(xThermalOK=False);r.ack();r.step(xResetCmd=True);r.step(4,xThermalOK=True);r.expect(xFaultLatch=True);r.step(xResetCmd=False);r.reset();r.expect(xFaultLatch=False,xCmd=False)
case('Held reset does not clear on permissive return',heldreset)
def simultaneous(r):r.run();r.step(xThermalOK=False);r.step(xThermalOK=True);r.step(xAckCmd=True,xResetCmd=True);r.expect(xFaultLatch=True,xAckLatch=True);r.step(xAckCmd=False,xResetCmd=False);r.reset();r.expect(xFaultLatch=False,xCmd=False)
case('Simultaneous ACK/RESET needs separate reset edge',simultaneous)
def recovered(r):r.run();r.step(xSimNoPickup=True);r.step(10);r.step(xSimNoPickup=False);r.step(10);r.expect(xCmd=True,xFaultLatch=False,xRunning=True)
case('Feedback transient shorter than supervision clears timer',recovered)
# Exhaustive one-scan state/inputs with 512 combinations from fresh state.
for bits in itertools.product([False,True],repeat=len(input_names)):
 rr=Rig('random');rr.step(**dict(zip(input_names,bits)));rr.expect(xCmd=False)
# Deterministic stochastic sequences with persistent commands/permissives and periodic cold restart.
rng=random.Random(20271231)
for episode in range(100):
 rr=Rig('random');rr.step(xPowerOK=True)
 for scan in range(240):
  change={k:not rr.i[k] for k in input_names if rng.random()<(.045 if k in ['xStartCmd','xStopCmd','xAckCmd','xResetCmd'] else .012)}
  rr.step(**change)
with (ROOT/'Directed_Test_Trace.csv').open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
summary={'scope':'Actual generated PLCopen LD graph interpreted scan-by-scan versus independent Python reference and official XSD validation. No native CODESYS compile, import, runtime, actual HMI, electrical protection or hardware verification. Reference sample period 20 ms.','schema_pass':True,'schema_sha256':hashlib.sha256(schema_raw).hexdigest(),'xml_sha256':hashlib.sha256(raw).hexdigest(),'pou_count':1,'ld_networks':len(coils),'timer_blocks':len(blocks),'declared_variables':len(vars),'unique_coil_writers':28,'directed_cases':cases,'directed_pass':len(cases),'exhaustive_cold_inputs':512,'random_episodes':100,'random_scans':24100,'actual_xml_reference_scan_comparisons':comparisons,'assertions':assertions,'all_pass':True}
(ROOT/'QA_Results.json').write_text(json.dumps(summary,indent=2));print(json.dumps(summary,indent=2))
