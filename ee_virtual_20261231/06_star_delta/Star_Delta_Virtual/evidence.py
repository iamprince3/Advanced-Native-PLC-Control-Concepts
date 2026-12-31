from pathlib import Path
from verify import fixture,step,DT
import csv,json
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
r=Path(__file__).parent
f=fixture();cols=['time_ms','Q_Main','Q_Star','Q_Delta','Fault','Overcurrent_OK','FB_Star','FB_Delta','Start_PB','Reset_PB']
rows=[]
for i in range(250):
 u={'Start_PB': i==1 or 215<=i<219 or i==231,'Overcurrent_OK':not(182<=i<192),'Reset_PB':i==210}
 x=step(f,**u);rows.append([i*DT]+[int(x[k] if k in x else u[k]) for k in cols[1:]])
with (r/'qa/protection_trace.csv').open('w') as o:w=csv.writer(o);w.writerow(cols);w.writerows(rows)
fig,axes=plt.subplots(2,1,figsize=(11,5.6),sharex=False)
normal=list(csv.DictReader((r/'qa/normal_trace.csv').open()))
for ax,data,labels,title in [(axes[0],normal,['Q_Main','Q_Star','Q_Delta'],'Normal start — source graph reference replay'),(axes[1],[dict(zip(cols,v)) for v in rows],['Q_Main','Q_Star','Q_Delta','Fault','Overcurrent_OK'],'Protection trip and manual recovery — source graph reference replay')]:
 t=[float(x['time_ms'])/1000 for x in data]
 for j,k in enumerate(labels):ax.step(t,[float(x[k])*.75+j*1.2 for x in data],where='post',linewidth=1.7,label=k)
 ax.set_yticks([j*1.2+.35 for j in range(len(labels))],labels);ax.grid(alpha=.2);ax.set_title(title,loc='left',fontsize=12,fontweight='bold');ax.set_xlabel('Virtual scan time (seconds; 20 ms step)')
axes[0].axvspan(3.02,3.32,color='#eab54c',alpha=.24,label='300 ms dead interval');axes[0].annotate('300 ms break',xy=(3.17,1.2),xytext=(2.25,2.1),arrowprops={'arrowstyle':'->'},fontsize=9)
axes[1].axvspan(3.64,3.84,color='#df5e56',alpha=.18);axes[1].annotate('Overcurrent simulated unhealthy',xy=(3.64,4.8),xytext=(1.4,5.2),arrowprops={'arrowstyle':'->'},fontsize=9)
fig.suptitle('STAR–DELTA  |  VIRTUAL TEST DATA — NOT CODESYS GUI',fontweight='bold',fontsize=14,color='#182c48');fig.tight_layout();fig.savefig(r/'docs/Star_Delta_Reference_Trace.png',dpi=160,bbox_inches='tight');plt.close(fig)
print('Protection trace rows:',len(rows))
