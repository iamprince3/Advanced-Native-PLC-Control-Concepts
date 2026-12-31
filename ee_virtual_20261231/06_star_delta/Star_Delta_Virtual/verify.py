"""Independent tests: interpret actual PLCopen ladder graph and compare separate explicit oracle.
Virtual 20ms test increments; NOT native CODESYS execution, NOT hardware validation."""
import random,csv,json
from pathlib import Path
from lxml import etree as E
ROOT=Path(__file__).parent
DT=20
class Ladder:
 def __init__(self,path):
  root=E.parse(str(path));n=root.getroot().nsmap[None];self.q=lambda t:f'{{{n}}}{t}'
  q=self.q;self.v={};self.elapsed={}
  for v in root.findall('.//'+q('localVars')+'/'+q('variable')):
   name=v.get('name')
   if v.find(q('type')+'/'+q('derived')) is not None:self.v[name+'.Q']=False;self.elapsed[name]=0
   else:self.v[name]=v.find(q('initialValue')+'/'+q('simpleValue')).get('value')=='TRUE'
  self.nodes=list(root.find('.//'+q('LD')));self.lookup={n.get('localId'):n for n in self.nodes if n.get('localId')}
 def scan(self,inputs):
  self.v.update(inputs);q=self.q;sig={}
  def value(c):return any(sig[x.get('refLocalId')] for x in c.findall(q('connection')))
  for n in self.nodes:
   k=E.QName(n).localname if isinstance(n.tag,str) else '';i=n.get('localId')
   if k=='leftPowerRail':sig[i]=True
   elif k=='contact':sig[i]=value(n.find(q('connectionPointIn'))) and (self.v[n.findtext(q('variable'))]!=(n.get('negated')=='true'))
   elif k=='coil':self.v[n.findtext(q('variable'))]=sig[i]=value(n.find(q('connectionPointIn')))
   elif k=='inVariable':sig[i]=int(n.findtext(q('expression')).removeprefix('T#').removesuffix('ms'))
   elif k=='block':
    assert n.get('typeName')=='TON';name=n.get('instanceName');params={v.get('formalParameter'):v for v in n.find(q('inputVariables'))}
    active=value(params['IN'].find(q('connectionPointIn')));ptnode=params['PT'].find(q('connectionPointIn')+'/'+q('connection')).get('refLocalId');pt=sig[ptnode]
    self.elapsed[name]=min(pt,self.elapsed[name]+DT) if active else 0;self.v[name+'.Q']=self.elapsed[name]>=pt
  return self.v.copy()
class Oracle:
 def __init__(self):
  self.qm=self.qs=self.qd=self.run=self.fault=self.armed=self.transfer=self.delta=False
  self.et_s=self.et_d=0
 def scan(self,u):
  main=(self.qm and not u['Sim_FailMain']) or u['Sim_WeldMain']
  star=(self.qs and not u['Sim_FailStar']) or u['Sim_WeldStar']
  delta=(self.qd and not u['Sim_FailDelta']) or u['Sim_WeldDelta']
  off=not any([self.qm,self.qs,self.qd,main,star,delta])
  healthy=all(u[k] for k in ['EStop_OK','Overload_OK','Overcurrent_OK','PhasePresence_OK','PhaseSequence_OK'])
  bad=not healthy or (main!=self.qm) or (star!=self.qs) or (delta!=self.qd) or (star and delta) or (self.qs and self.qd)
  reset=u['Reset_PB'] and not u['Start_PB'] and not u['Stop_PB'] and healthy and not bad and off and not self.run
  self.fault=bad or (self.fault and not reset)
  perm=healthy and not self.fault and not u['Stop_PB'] and not u['Reset_PB']
  accepted=perm and self.armed and u['Start_PB'] and off and not self.run
  self.run=perm and (self.run or accepted)
  self.armed=perm and not u['Start_PB'] and not self.run and off
  self.et_s=min(3000,self.et_s+DT) if self.run and perm and main and star and not delta else 0
  self.transfer=self.run and perm and (self.transfer or self.et_s>=3000)
  self.et_d=min(300,self.et_d+DT) if self.run and perm and self.transfer and main and not star and not delta else 0
  self.delta=self.run and perm and (self.delta or self.et_d>=300)
  old_qd=self.qd
  self.qm=self.run and perm and not self.fault
  self.qs=self.qm and perm and not self.transfer and not self.delta and not old_qd and not delta
  self.qd=self.qm and perm and self.transfer and self.delta and not self.qs and not star
  return {'Q_Main':self.qm,'Q_Star':self.qs,'Q_Delta':self.qd,'Fault':self.fault,'RunLatch':self.run,'StartArmed':self.armed,'TransferLatch':self.transfer,'DeltaLatch':self.delta,'FB_Main':main,'FB_Star':star,'FB_Delta':delta,'Trip':bad,'Permit':perm,'T_Star.Q':self.et_s>=3000,'T_Dead.Q':self.et_d>=300}
BASE={k:True for k in ['EStop_OK','Overload_OK','Overcurrent_OK','PhasePresence_OK','PhaseSequence_OK']}
BASE.update({k:False for k in ['Start_PB','Stop_PB','Reset_PB','Sim_WeldMain','Sim_WeldStar','Sim_WeldDelta','Sim_FailMain','Sim_FailStar','Sim_FailDelta']})
checks=0;comparisons=0;scans=0;cases=[]
def check(cond,label):
 global checks
 assert cond,label
 checks+=1
def fixture():
 return Ladder(ROOT/'plc/Star_Delta_PLCopen_v201.xml'),Ladder(ROOT/'plc/Star_Delta_CODESYS_Import_Candidate.xml'),Oracle()
def step(f,**kw):
 global comparisons,scans
 a,b,o=f;u=BASE|kw;x=a.scan(u);y=b.scan(u);ref=o.scan(u)
 assert x==y,'native candidate versus standard graph mismatch'
 for k,v in ref.items():
  assert x[k]==v,(k,x[k],v)
  comparisons+=2
 assert not(x['Q_Star'] and x['Q_Delta'])
 assert x['Q_Main'] or not(x['Q_Star'] or x['Q_Delta'])
 if not all(u[k] for k in ['EStop_OK','Overload_OK','Overcurrent_OK','PhasePresence_OK','PhaseSequence_OK']) or x['Fault'] or u['Stop_PB'] or u['Reset_PB']:
  assert not any(x[k] for k in ['Q_Main','Q_Star','Q_Delta'])
 comparisons+=3;scans+=1
 return x
def run_start(f):
 step(f);x=step(f,Start_PB=True);check(x['Q_Main'] and x['Q_Star'] and not x['Q_Delta'],'fresh start star')
 return x
def mark(name):cases.append(name);print('PASS',name)
if __name__=='__main__':
    f=fixture();x=step(f,Start_PB=True);check(not x['Q_Main'],'held start on boot');x=step(f,Start_PB=True);check(not x['Q_Main'],'held start still blocked');step(f);x=step(f,Start_PB=True);check(x['Q_Star'],'fresh edge');mark('Boot anti-restart')
    f=fixture();trace=[];x=step(f);trace.append((0,x.copy(),0,0));x=step(f,Start_PB=True);trace.append((20,x.copy(),0,0))
    for i in range(2,210):
     x=step(f);trace.append((i*DT,x.copy(),f[0].elapsed['T_Star'],f[0].elapsed['T_Dead']))
    star_off=next(t for t,x,_,_ in trace[2:] if x['Q_Main'] and not x['Q_Star']);delta_on=next(t for t,x,_,_ in trace if x['Q_Delta'])
    check(star_off>=3000,'star interval');check(delta_on-star_off>=300,'deadtime');check(trace[-1][1]['Q_Delta'],'delta stable');mark(f'Normal star-to-delta: star off {star_off}ms, delta on {delta_on}ms, dead interval {delta_on-star_off}ms')
    with (ROOT/'qa/normal_trace.csv').open('w') as out:
     w=csv.writer(out);w.writerow(['time_ms','Q_Main','Q_Star','Q_Delta','FB_Main','FB_Star','FB_Delta','Fault','Star_ET_ms','Dead_ET_ms'])
     for t,x,s,d in trace:w.writerow([t,*[int(x[k]) for k in ['Q_Main','Q_Star','Q_Delta','FB_Main','FB_Star','FB_Delta','Fault']],s,d])
    for stage,n in [('star',5),('dead',151),('delta',180)]:
     f=fixture();run_start(f)
     for _ in range(n):x=step(f)
     check({'star':x['Q_Star'],'dead':x['DeadActive'],'delta':x['Q_Delta']}[stage],f'entered {stage}')
     x=step(f,Stop_PB=True,Start_PB=True);check(not x['Q_Main'],'stop dominant')
     for _ in range(3):x=step(f,Start_PB=True)
     check(not x['Q_Main'],'held start after stop blocked')
     step(f);x=step(f,Start_PB=True);check(x['Q_Star'],'restart star');mark('Stop in '+stage+' and anti-restart')
    for key in ['EStop_OK','Overload_OK','Overcurrent_OK','PhasePresence_OK','PhaseSequence_OK']:
     f=fixture();run_start(f);x=step(f,**{key:False});check(x['Fault'] and not x['Q_Main'],'protection trip')
     for _ in range(2):x=step(f,Start_PB=True)
     check(x['Fault'] and not x['Q_Main'],'latched recovery')
     x=step(f,Reset_PB=True,Start_PB=True);check(x['Fault'],'reset while start held blocked')
     x=step(f,Reset_PB=True,**{key:False});check(x['Fault'],'unhealthy reset blocked')
     x=step(f,Reset_PB=True);check(not x['Fault'] and not x['Q_Main'],'safe reset no start')
     step(f);x=step(f,Start_PB=True);check(x['Q_Star'],'fresh start after reset');mark('Protection '+key+' and reset/anti-restart')
    for which in ['Main','Star','Delta']:
     f=fixture();run_start(f)
     if which=='Delta':
      for _ in range(180):step(f)
     x=step(f,**{'Sim_Fail'+which:True});check(x['Fault'] and not x['Q_Main'],'feedback fail close')
     mark(which+' missing contact feedback')
    for which in ['Main','Star','Delta']:
     f=fixture();step(f);x=step(f,**{'Sim_Weld'+which:True});check(x['Fault'] and not x['Q_Main'],'weld idle detected')
     x=step(f,Reset_PB=True,**{'Sim_Weld'+which:True});check(x['Fault'],'weld blocks reset')
     mark(which+' welded feedback with command off')
    f=fixture();run_start(f)
    for _ in range(180):x=step(f,Sim_WeldStar=True)
    check(x['Fault'] and not x['Q_Delta'],'star weld detected at transfer; delta blocked');mark('Star welded through transfer')
    f=fixture();x=step(f,Sim_WeldStar=True,Sim_WeldDelta=True);check(x['Conflict'] and x['Fault'] and not x['Q_Main'],'dual feedback conflict');mark('Both feedbacks true')
    f=fixture();run_start(f)
    for _ in range(5):step(f)
    x=step(f,Reset_PB=True);check(not x['Q_Main'],'reset does not run motor');mark('Reset while active stops')
    rng=random.Random(20261231);f=fixture()
    for i in range(12000):
     u={k:(rng.random()<.035 if not v else rng.random()>.025) for k,v in BASE.items()}
     step(f,**u)
    mark('12,000 deterministic randomized virtual scans, interlock invariants each scan')
    result={'directed_scenarios':len(cases)-1,'randomized_scans':12000,'total_virtual_scans':scans,'graph_reference_comparisons_and_invariants':comparisons,'directed_assertions':checks,'star_off_ms':star_off,'delta_on_ms':delta_on,'deadtime_ms':delta_on-star_off,'native_codesys':'NOT RUN','cases':cases}
    (ROOT/'qa/results.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
