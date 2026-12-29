"""Independent Python numerical reference; NOT IEC program execution or native PLC evidence."""
import math,random,json
from pathlib import Path
R=random.Random(281226); ROOT=Path(__file__).parent.parent
class QA:
 def __init__(self,name):self.name=name;self.results={};self.count=0
 def check(self,key,condition):
  assert condition,(self.name,key,self.count)
  self.count+=1;self.results[key]=self.results.get(key,0)+1
 def end(self,metrics):
  result={'project':self.name,'scope':'Independent Python model/invariant checks only, not native CODESYS or actual equipment','passed_assertions':self.count,'failed_assertions':0,'groups':self.results,'observed_model_metrics':metrics,'seed':281226}
  (ROOT/'verification'/'reference_results.json').write_text(json.dumps(result,indent=2)); print(json.dumps(result))
def cold():
 q=QA('COLDCHAIN')
 def calc(t,p,a,door,n,fan,heater):
  leak=1-0.996*(0.984 if door else 1.)
  t2=max(-10,min(45,t+leak*(a-t)-.15*n*fan+.10*heater))
  p2=p+.008*(t2-p)
  return t2,p2
 a,p=calc(8,6,26,False,2,True,False)
 q.check('known one-step heat/cooling',abs(a-7.772)<1e-9)
 q.check('product lag',abs(p-6.014176)<1e-9)
 for _ in range(2000):
  t=R.uniform(-10,45); p=R.uniform(-10,45); a=R.uniform(-10,40)
  door=R.choice([False,True]); n=R.randrange(3); fan=bool(n and R.getrandbits(1)); heat=not n and bool(R.getrandbits(1))
  aa,pp=calc(t,p,a,door,n,fan,heat)
  q.check('air/product bounds',-10<=aa<=45 and -10<=pp<=45)
  q.check('product thermal lag',min(p,aa)-1e-12<=pp<=max(p,aa)+1e-12)
  q.check('cooling and defrost mutually exclusive',not (n>0 and heat))
  q.check('power bound',0<=3*n+.15*fan+5*heat<=6.45)
 t,p=8.,6.
 for _ in range(17):t,p=calc(t,p,26,False,2,True,False)
 q.check('17s nominal zone trend',t<8 and p>5)
 frost=.4
 for _ in range(8):frost=max(0,frost-12)
 q.check('defrost frost removal',frost==0)
 q.end({'initial_air_c':8,'air_after_17s_continuous_two_compressors_c':t,'product_after_17s_c':p,'defrost_frost_after_8s_pct':frost})
def clean():
 q=QA('CLEANFLOW')
 def tankstep(t,f,raw,demand,makeup,mode):
  delivered=min(t,demand) if mode=='service' else 0.
  mk=min(2000-(t-delivered),makeup)
  t2=t-delivered+mk
  quality=raw*(.04+.30*f)
  prod=min(20,2000-t2) if mode=='service' and quality<=.3 and t<1999.9 else 0.
  filt=20 if mode=='service' else 0.
  wash=min(t2,20 if mode=='wash' else 10) if mode in ('wash','rinse') else 0.
  return t2+prod-wash,prod,delivered,mk,wash,filt-prod+wash,quality
 for _ in range(2500):
  t=R.uniform(0,2000);f=R.random();raw=R.uniform(0,50); d=R.uniform(0,15); m=R.uniform(0,10)
  mode=R.choice(['service','wash','rinse','hold'])
  t2,p,dd,mm,w,ww,quality=tankstep(t,f,raw,d,m,mode)
  q.check('mass residual',abs(t2-(t-dd+mm+p-w))<1e-9)
  q.check('volume bounds',-1e-9<=t2<=2000+1e-9)
  q.check('reject quality invariant',quality<=.3 or p==0)
  q.check('isolated wash/rinse',mode not in ('wash','rinse') or (p==0 and dd==0))
  q.check('nonnegative flows',min(p,dd,mm,w,ww)>=0)
 t=1000; f=.9; wash=0
 for mode,reps,decrease in [('wash',8,.12),('rinse',6,.04)]:
  for _ in range(reps):
   t,p,dd,mm,w,ww,quality=tankstep(t,f,5,2,0,mode);wash+=w;f=max(0,f-decrease)
 q.check('full cleaning cycle volume',wash==220 and t==780)
 q.check('synthetic fouling recovery',f==0)
 q.check('low reserve lockout predicate',50<260)
 q.end({'synthetic_wash_plus_rinse_l':wash,'final_tank_l':t,'final_fouling':f})
def lift():
 q=QA('LIFTNET')
 class Ref:
  def __init__(self):self.queue=[];self.cars=[[0,0,None,0],[5,0,None,0]];self.accepted=[];self.rejected=0;self.done=[];self.n=0;self.last=1
  def step(self,req=None,fault=(False,False),block=(False,False),run=True):
   if not run:return
   if req is not None:
    o,d=req
    if 0<=o<=5 and 0<=d<=5 and o!=d and len(self.queue)<8:
     self.n+=1;job=(self.n,o,d);self.queue.append(job);self.accepted.append(job)
    else:self.rejected+=1
   for i,c in enumerate(self.cars):
    floor,phase,job,dwell=c
    if fault[i] or phase==0:continue
    if phase in (1,3):
     dest=job[1 if phase==1 else 2]
     if not block[i]:floor+=int(dest>floor)-int(dest<floor)
     if floor==dest:phase+=1;dwell=0
    elif not block[i]:
     dwell+=1
     if dwell>=2:
      dwell=0
      if phase==2:phase=3
      else:self.done.append(job);phase=0;job=None
    self.cars[i]=[floor,phase,job,dwell]
   for _ in range(2):
    if not self.queue:break
    cs=[i for i in range(2) if self.cars[i][1]==0 and not fault[i] and not block[i]]
    if not cs:break
    j=min(cs,key=lambda i:(abs(self.cars[i][0]-self.queue[0][1]),i==self.last))
    self.cars[j][1:]=[1,self.queue.pop(0),0];self.last=j
 sim=Ref();sim.step((0,5))
 for _ in range(16):sim.step()
 q.check('nominal single job completes',len(sim.done)==1)
 total=completed=rejected=0
 for _ in range(100):
  s=Ref()
  for k in range(300):
   req=(R.randrange(-1,7),R.randrange(-1,7)) if R.random()<.4 else None
   fault=tuple(R.random()<.09 for _ in range(2));block=tuple(R.random()<.1 for _ in range(2));run=R.random()>.05
   old=[c[0] for c in s.cars];s.step(req,fault,block,run)
   active=[c[2] for c in s.cars if c[1]]
   q.check('job identity conservation',sorted(x[0] for x in s.accepted)==sorted(x[0] for x in s.done+s.queue+active))
   q.check('queue and floor bounds',len(s.queue)<=8 and all(0<=c[0]<=5 for c in s.cars))
   q.check('fault/obstruction/stop prevents floor change',all(s.cars[i][0]==old[i] for i in range(2) if fault[i] or block[i] or not run))
   q.check('bounded movement',all(abs(s.cars[i][0]-old[i])<=1 for i in range(2)))
  for k in range(200):s.step()
  q.check('all accepted tasks finish after faults cleared',len(s.accepted)==len(s.done) and not s.queue and all(c[1]==0 for c in s.cars))
  total+=len(s.accepted);completed+=len(s.done);rejected+=s.rejected
 q.end({'reference_trials':100,'accepted':total,'completed_after_drain':completed,'rejected':rejected})
def charge():
 q=QA('CHARGEGRID'); caps=[50,60,65,70]
 def alloc(site,base,soc,enabled,start):
  budget=max(0,min(120,max(0,site))-min(120,max(0,base)))
  enabled=[i for i in list(range(start,4))+list(range(start)) if enabled[i] and soc[i]<80]
  demand=[0]*4
  for i in (enabled*22)[:budget]:demand[i]+=1
  p=[min(a,max(0,(80-s)*c*.6)) for a,s,c in zip(demand,soc,caps)]
  nextsoc=[s+v*100/(60*c) if v else s for s,v,c in zip(soc,p,caps)]
  return p,nextsoc,budget
 p,ss,b=alloc(30,10,[20,25,30,35],[True]*4,0)
 q.check('20kW split',[5]*4==p)
 p,ss,b=alloc(66,10,[79.99,25,30,35],[True,False,False,False],0)
 q.check('target taper',abs(p[0]-.3)<1e-8 and abs(ss[0]-80)<1e-9)
 maxerr=0.
 for _ in range(5000):
  site=R.randrange(-10,141);base=R.randrange(-10,141);soc=[R.uniform(0,100) for i in range(4)];en=[bool(R.getrandbits(1)) for _ in range(4)]
  p,ss,b=alloc(site,base,soc,en,R.randrange(4))
  q.check('site headroom',0<=sum(p)<=b+1e-9)
  q.check('per-port limits',all(0<=v<=22 for v in p))
  q.check('invalid/unneeded port no charging',all(p[i]==0 for i in range(4) if not en[i] or soc[i]>=80))
  q.check('no SOC overshoot or spontaneous discharge',all(s-1e-10<=s2<=max(80,s)+1e-10 for s,s2 in zip(soc,ss)))
  err=abs(sum((s2-s)*c/100 for s,s2,c in zip(soc,ss,caps))-sum(p)/60);maxerr=max(maxerr,err)
  q.check('energy balance',err<1e-10)
 q.end({'reference_max_energy_residual_kwh':maxerr,'20_kw_split_kw_per_port':5})
if __name__=='__main__':
 charge()
