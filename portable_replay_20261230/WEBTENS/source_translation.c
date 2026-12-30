#include <stdio.h>
#include <math.h>
typedef struct {
int xStart;
int xStop;
int xReset;
int xGuardOK;
int xSensorValid;
int xProcessReady;
float rSensorA;
float rSensorB;
int xFault;
int xOutput1;
int xOutput2;
float rDemandPct;
int xComplete;
int iState;
int iTicks;
int xStartPrev;
int xResetPrev;
int xStartEdge;
int xResetEdge;
} State;
void step(State*s){
s->xStartEdge = s->xStart && ! s->xStartPrev;
s->xStartPrev = s->xStart;
s->xResetEdge = s->xReset && ! s->xResetPrev;
s->xResetPrev = s->xReset;
if(! s->xSensorValid || ! ( ( s->rSensorA >= 0.0 ) && ( s->rSensorA <= 180.0 ) && ( s->rSensorB >= 0.0 ) && ( s->rSensorB <= 120.0 ) ) || ! s->xGuardOK || ( s->rSensorA > 140.0 )){
s->xFault = 1;
}
if(s->xFault){
s->iState = 0;
s->iTicks = 0;
if(s->xResetEdge && ! s->xStart && s->xGuardOK && s->xSensorValid && ( s->rSensorA >= 0.0 ) && ( s->rSensorA <= 180.0 ) && ( s->rSensorB >= 0.0 ) && ( s->rSensorB <= 120.0 ) && ! ( ( s->rSensorA > 140.0 ) )){
s->xFault = 0;
}
}
else if(s->xStop){
s->iState = 0;
s->iTicks = 0;
}
else if(( s->iState == 0 ) || ( s->iState == 90 )){
if(s->xStartEdge && s->xProcessReady){
s->iState = 10;
s->iTicks = 0;
}
}
else {
if(s->iTicks < 1000000){
s->iTicks = s->iTicks + 1;
}
switch(s->iState){
case 10:
if(( s->rSensorA >= 25.0 ) && ( s->rSensorB <= 15.0 ) && ( s->iTicks >= 15 )){
s->iState = 20;
s->iTicks = 0;
}
else if(s->iTicks >= 200){
s->xFault = 1;
s->iState = 0;
s->iTicks = 0;
}
break;
case 20:
if(( s->rSensorA >= 45.0 ) && ( s->rSensorA <= 85.0 ) && ( s->rSensorB >= 25.0 ) && ( s->iTicks >= 15 )){
s->iState = 30;
s->iTicks = 0;
}
else if(s->iTicks >= 200){
s->xFault = 1;
s->iState = 0;
s->iTicks = 0;
}
break;
case 30:
if(( s->rSensorB >= 65.0 ) && ( s->rSensorA >= 45.0 ) && ( s->rSensorA <= 90.0 ) && ( s->iTicks >= 50 )){
s->iState = 40;
s->iTicks = 0;
}
else if(s->iTicks >= 200){
s->xFault = 1;
s->iState = 0;
s->iTicks = 0;
}
break;
case 40:
if(( s->rSensorB <= 5.0 ) && ( s->iTicks >= 15 )){
s->iState = 90;
s->iTicks = 0;
}
else if(s->iTicks >= 200){
s->xFault = 1;
s->iState = 0;
s->iTicks = 0;
}
break;
default:
s->xFault = 1;
s->iState = 0;
s->iTicks = 0;
break;
}
}
s->xOutput1 = 0;
s->xOutput2 = 0;
s->rDemandPct = 0.0;
if(! s->xFault && s->xGuardOK && ! s->xStop){
switch(s->iState){
case 10:
s->xOutput1 = 1;
s->xOutput2 = 1;
s->rDemandPct = 15.0;
break;
case 20:
s->xOutput1 = 1;
s->xOutput2 = 1;
s->rDemandPct = 35.0;
break;
case 30:
s->xOutput1 = 1;
s->xOutput2 = 1;
s->rDemandPct = 75.0;
break;
case 40:
s->xOutput1 = 1;
s->xOutput2 = 1;
s->rDemandPct = 10.0;
break;
}
}
s->xComplete = ( s->iState == 90 );
}
int main(){State st={0};int n=0;while(scanf("%d %d %d %d %d %d %f %f",&st.xStart,&st.xStop,&st.xReset,&st.xGuardOK,&st.xSensorValid,&st.xProcessReady,&st.rSensorA,&st.rSensorB)==8){step(&st);printf("%d %d %d %d %.4f %d\n",st.iState,st.xFault,st.xOutput1,st.xOutput2,st.rDemandPct,st.xComplete);n++;}return n?0:1;}
