
(* Supervisory charging only; one virtual minute per 100ms PLC task. *)
xStartPulse:=xStart AND NOT xPrevStart; xPrevStart:=xStart;
xTrip:=xEmergency OR NOT xGridAvailable;
xFaultAny:=xTrip OR xFault1 OR xFault2 OR xFault3 OR xFault4 OR (xPlug1 AND NOT xPilot1) OR (xPlug2 AND NOT xPilot2) OR (xPlug3 AND NOT xPilot3) OR (xPlug4 AND NOT xPilot4);
IF xReset OR NOT xInitialized THEN
    xInitialized:=TRUE; aSOC[1]:=LIMIT(0.0,rInitialSOC1,100.0); aSOC[2]:=LIMIT(0.0,rInitialSOC2,100.0); aSOC[3]:=LIMIT(0.0,rInitialSOC3,100.0); aSOC[4]:=LIMIT(0.0,rInitialSOC4,100.0);
    aCap[1]:=50.0; aCap[2]:=60.0; aCap[3]:=65.0; aCap[4]:=70.0; iRotate:=1; rEnergyKWh:=0.0;
END_IF;
xNeed1:=aSOC[1]<80.0; xNeed2:=aSOC[2]<80.0; xNeed3:=aSOC[3]<80.0; xNeed4:=aSOC[4]<80.0;
control(xStartPulse:=xStartPulse,xStop:=xStop,xReset:=xReset,xTrip:=xTrip,xFaultAny:=xFaultAny,
    xPlug1:=xPlug1,xPilot1:=xPilot1,xFault1:=xFault1,xNeed1:=xNeed1,
    xPlug2:=xPlug2,xPilot2:=xPilot2,xFault2:=xFault2,xNeed2:=xNeed2,
    xPlug3:=xPlug3,xPilot3:=xPilot3,xFault3:=xFault3,xNeed3:=xNeed3,
    xPlug4:=xPlug4,xPilot4:=xPilot4,xFault4:=xFault4,xNeed4:=xNeed4);
xRun:=control.xRun; xAlarm:=control.xAlarmLatch;
xEnable1:=control.xEnable1; xEnable2:=control.xEnable2; xEnable3:=control.xEnable3; xEnable4:=control.xEnable4;
aEnable[1]:=xEnable1; aEnable[2]:=xEnable2; aEnable[3]:=xEnable3; aEnable[4]:=xEnable4;
iLimit:=LIMIT(0,iSiteLimitKW,120); iBase:=LIMIT(0,iBaseLoadKW,120); iAvailableKW:=MAX(0,iLimit-iBase); xSiteOverBase:=iBase>iLimit;
iUsed:=0; FOR i:=1 TO 4 DO aAlloc[i]:=0; END_FOR;
(* At most 88 allocation checks per scan. Every round gives each eligible port one kW. *)
FOR k:=1 TO 22 DO
    FOR j:=0 TO 3 DO
        i:=((iRotate+j-1) MOD 4)+1;
        IF aEnable[i] AND (iUsed<iAvailableKW) THEN aAlloc[i]:=aAlloc[i]+1; iUsed:=iUsed+1; END_IF;
    END_FOR;
END_FOR;
rPowerTotalKW:=0.0; rAdded:=0.0;
FOR i:=1 TO 4 DO
    rPrev:=aSOC[i];
    aP[i]:=MIN(INT_TO_REAL(aAlloc[i]),MAX(0.0,(80.0-aSOC[i])*aCap[i]*60.0/100.0));
    IF aP[i]>0.0 THEN aSOC[i]:=MIN(80.0,aSOC[i]+aP[i]*100.0/(60.0*aCap[i])); END_IF;
    rAdded:=rAdded+(aSOC[i]-rPrev)*aCap[i]/100.0;
    rPowerTotalKW:=rPowerTotalKW+aP[i];
END_FOR;
rEnergyKWh:=rEnergyKWh+rPowerTotalKW/60.0; rBalanceErrorKWh:=rAdded-rPowerTotalKW/60.0;
xLimitOK:=(rPowerTotalKW<=INT_TO_REAL(iAvailableKW)+0.0001); xBalanceOK:=ABS(rBalanceErrorKWh)<0.001;
IF xRun THEN iRotate:=(iRotate MOD 4)+1; END_IF;
rSOC1:=aSOC[1]; rSOC2:=aSOC[2]; rSOC3:=aSOC[3]; rSOC4:=aSOC[4];
rPower1:=aP[1]; rPower2:=aP[2]; rPower3:=aP[3]; rPower4:=aP[4];
