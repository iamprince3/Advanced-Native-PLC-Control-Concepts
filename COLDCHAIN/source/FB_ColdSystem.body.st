
(* One model second per 100 ms PLC task; virtual process only. *)
xStartPulse:=xStart AND NOT xPrevStart;
xPrevStart:=xStart;
xDefrostPulse:=xDefrostRequest AND NOT xPrevDefrost; xPrevDefrost:=xDefrostRequest;
xTrip:=xSensorFault1 OR xSensorFault2 OR xSensorFault3;
xFaultAny:=xTrip OR xFaultC1 OR xFaultC2;
IF xReset OR NOT xInitialized THEN
    xInitialized:=TRUE; rAir1:=8.0; rAir2:=10.0; rAir3:=12.0;
    rProduct1:=6.0; rProduct2:=8.0; rProduct3:=10.0;
    rFrostPct:=0.0; rEnergyKWh:=0.0;
    iOff1:=10; iOff2:=10; iRunSeconds1:=0; iRunSeconds2:=0;
    iLead:=1; iDefrostSeconds:=0; xDefrost:=FALSE;
    xDemand1:=FALSE; xDemand2:=FALSE; xDemand3:=FALSE;
    xWasC1:=FALSE; xWasC2:=FALSE;
END_IF;
(* Hysteretic zone thermostats (setpoints 2,4,6 degC). *)
IF rAir1>2.5 THEN xDemand1:=TRUE; ELSIF rAir1<1.5 THEN xDemand1:=FALSE; END_IF;
IF rAir2>4.5 THEN xDemand2:=TRUE; ELSIF rAir2<3.5 THEN xDemand2:=FALSE; END_IF;
IF rAir3>6.5 THEN xDemand3:=TRUE; ELSIF rAir3<5.5 THEN xDemand3:=FALSE; END_IF;
iDemandCount:=0;
IF xDemand1 THEN iDemandCount:=iDemandCount+1; END_IF;
IF xDemand2 THEN iDemandCount:=iDemandCount+1; END_IF;
IF xDemand3 THEN iDemandCount:=iDemandCount+1; END_IF;
IF NOT xWasC1 AND NOT xWasC2 AND NOT xDefrost THEN
    IF iRunSeconds1<=iRunSeconds2 THEN iLead:=1; ELSE iLead:=2; END_IF;
END_IF;
IF NOT xReset AND control.xRun AND xAuto AND (xDefrostPulse OR rFrostPct>=80.0) AND NOT xDefrost THEN
    xDefrost:=TRUE; iDefrostSeconds:=0;
END_IF;
xCooling1:=(iDemandCount>0) AND (xWasC1 OR iOff1>=10) AND ((iLead=1) OR xFaultC2 OR (iDemandCount>=2) OR (iOff2<10));
xCooling2:=(iDemandCount>0) AND (xWasC2 OR iOff2>=10) AND ((iLead=2) OR xFaultC1 OR (iDemandCount>=2) OR (iOff1<10));
control(xStartPulse:=xStartPulse,xStop:=xStop,xReset:=xReset,xTrip:=xTrip,xFaultAny:=xFaultAny,
    xAuto:=xAuto,xCooling1:=xCooling1,xCooling2:=xCooling2,xFaultC1:=xFaultC1,xFaultC2:=xFaultC2,
    xDefrost:=xDefrost,xDemand1:=xDemand1,xDemand2:=xDemand2,xDemand3:=xDemand3);
xRun:=control.xRun; xAlarm:=control.xAlarmLatch; xCompressor1:=control.xCompressor1;
xCompressor2:=control.xCompressor2; xHeater:=control.xHeater; xFan1:=control.xFan1; xFan2:=control.xFan2; xFan3:=control.xFan3;
IF NOT xRun THEN xDefrost:=FALSE; iDefrostSeconds:=0; END_IF;
rPowerKW:=0.0; rCooling:=0.0;
IF NOT xReset THEN
    IF xCompressor1 THEN
        iRunSeconds1:=MIN(DINT#100000000,iRunSeconds1+1);iOff1:=0;rPowerKW:=rPowerKW+3.0;rCooling:=rCooling+1.0;
    ELSE iOff1:=MIN(10,iOff1+1); END_IF;
    IF xCompressor2 THEN
        iRunSeconds2:=MIN(DINT#100000000,iRunSeconds2+1);iOff2:=0;rPowerKW:=rPowerKW+3.0;rCooling:=rCooling+1.0;
    ELSE iOff2:=MIN(10,iOff2+1); END_IF;
    IF xHeater THEN
        rPowerKW:=rPowerKW+5.0;iDefrostSeconds:=iDefrostSeconds+1;
        rFrostPct:=MAX(0.0,rFrostPct-12.0);
        IF iDefrostSeconds>=8 THEN xDefrost:=FALSE; END_IF;
    ELSE
        IF xCompressor1 OR xCompressor2 THEN rFrostPct:=MIN(100.0,rFrostPct+0.2*rCooling); END_IF;
    END_IF;
    rA:=LIMIT(-10.0,rAmbient,40.0);
    (* Lumped virtual thermal model: ambient leakage, fan cooling, product lag. *)
    rAir1:=rAir1+0.004*(rA-rAir1);
    rAir2:=rAir2+0.004*(rA-rAir2);
    rAir3:=rAir3+0.004*(rA-rAir3);
    IF xDoor1 THEN rAir1:=rAir1+0.016*(rA-rAir1); END_IF;
    IF xDoor2 THEN rAir2:=rAir2+0.016*(rA-rAir2); END_IF;
    IF xDoor3 THEN rAir3:=rAir3+0.016*(rA-rAir3); END_IF;
    IF xFan1 THEN rAir1:=rAir1-0.15*rCooling;rPowerKW:=rPowerKW+0.15; END_IF;
    IF xFan2 THEN rAir2:=rAir2-0.15*rCooling;rPowerKW:=rPowerKW+0.15; END_IF;
    IF xFan3 THEN rAir3:=rAir3-0.15*rCooling;rPowerKW:=rPowerKW+0.15; END_IF;
    IF xHeater THEN rAir1:=rAir1+0.10;rAir2:=rAir2+0.10;rAir3:=rAir3+0.10; END_IF;
    rAir1:=LIMIT(-10.0,rAir1,45.0);rAir2:=LIMIT(-10.0,rAir2,45.0);rAir3:=LIMIT(-10.0,rAir3,45.0);
    rProduct1:=rProduct1+0.008*(rAir1-rProduct1);rProduct2:=rProduct2+0.008*(rAir2-rProduct2);rProduct3:=rProduct3+0.008*(rAir3-rProduct3);
    rEnergyKWh:=MIN(1000000.0,rEnergyKWh+rPowerKW/3600.0);
END_IF;
xWasC1:=xCompressor1;xWasC2:=xCompressor2;
xHighTemp:=(rProduct1>8.0) OR (rProduct2>10.0) OR (rProduct3>12.0);
IF NOT xRun THEN iState:=0; ELSIF xHeater THEN iState:=20; ELSE iState:=10; END_IF;
