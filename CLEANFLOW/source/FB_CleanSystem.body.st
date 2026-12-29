
(* 1 model second per 100 ms PLC task. Flow rates L/s = volume per step L. *)
xStartPulse:=xStart AND NOT xPrevStart; xPrevStart:=xStart;
xWashPulse:=xWashRequest AND NOT xPrevWash; xPrevWash:=xWashRequest;
xTrip:=xPumpFault OR xQualitySensorFault;
IF xReset OR NOT xInitialized THEN
    rTankL:=LIMIT(0.0,rInitialReserveL,2000.0);rFouling:=0.0;iState:=0;iStep:=0;iWashCycles:=0;
    rProductTotalL:=0.0;rRejectTotalL:=0.0;rWashTotalL:=0.0;rBalanceErrorL:=0.0;
    xInitialized:=TRUE;
END_IF;
rRaw:=LIMIT(0.0,rRawNTU,50.0);
rDPBar:=0.15+0.70*rFouling;
rEffluentNTU:=rRaw*(0.04+0.30*rFouling);
xQualityOK:=(rEffluentNTU<=0.30) AND NOT xQualitySensorFault;
xTankRoom:=rTankL<1999.9;
xReservePerStep:=rTankL>=20.0;
xLowReserve:=FALSE;
IF NOT xReset AND NOT xStop AND NOT xTrip THEN
    IF (iState=0) AND (control.xRun OR xStartPulse) THEN iState:=10;iStep:=0; END_IF;
    IF (iState=10) AND (xWashPulse OR (rDPBar>=0.75)) THEN
        IF rTankL>=260.0 THEN iState:=20;iStep:=0; ELSE iState:=40;iStep:=0; END_IF;
    END_IF;
    IF iState=40 THEN
        xLowReserve:=rTankL<260.0;
        IF NOT xLowReserve THEN iState:=20;iStep:=0; END_IF;
    END_IF;
    IF ((iState=20) OR (iState=30)) AND NOT xReservePerStep THEN iState:=40;iStep:=0;xLowReserve:=TRUE; END_IF;
END_IF;
xService:=iState=10;xWashing:=iState=20;xRinsing:=iState=30;
xFaultAny:=xTrip OR ((control.xRun OR xStartPulse) AND xService AND NOT xQualityOK) OR xLowReserve;
control(xStartPulse:=xStartPulse,xStop:=xStop,xReset:=xReset,xTrip:=xTrip,xFaultAny:=xFaultAny,
    xService:=xService,xWashing:=xWashing,xRinsing:=xRinsing,xQualityOK:=xQualityOK,xTankRoom:=xTankRoom,xReservePerStep:=xReservePerStep);
xRun:=control.xRun;xAlarm:=control.xAlarmLatch;
xFeedPump:=control.xFeedPump;xProductValve:=control.xProductValve;xRejectValve:=control.xRejectValve;
xBackwashValve:=control.xBackwashValve;xRinseValve:=control.xRinseValve;xWasteValve:=control.xWasteValve;
IF NOT xRun THEN iState:=0;iStep:=0;END_IF;
rFilteredLps:=0.0;rProductLps:=0.0;rWasteLps:=0.0;rDeliveredLps:=0.0;rMakeupAppliedLps:=0.0;rWashOut:=0.0;rRinseOut:=0.0;rBalanceErrorL:=0.0;
IF NOT xReset THEN
    rBefore:=rTankL;
    (* Virtual consumer draw and external maintenance makeup. During wash/rinse,
       filtration is stopped and demand is paused to preserve virtual reserve. *)
    IF xRun AND (iState=10) THEN rDeliveredLps:=MIN(rTankL,LIMIT(0.0,rDemandLps,15.0)); END_IF;
    rTankL:=rTankL-rDeliveredLps;
    rMakeupAppliedLps:=MIN(2000.0-rTankL,LIMIT(0.0,rMakeupLps,10.0));rTankL:=rTankL+rMakeupAppliedLps;
    IF xFeedPump THEN
        rFilteredLps:=20.0;
        IF xProductValve THEN rProductLps:=MIN(rFilteredLps,2000.0-rTankL);END_IF;
        rTankL:=rTankL+rProductLps;
        rRejectTotalL:=MIN(100000000.0,rRejectTotalL+rFilteredLps-rProductLps);
        rProductTotalL:=MIN(100000000.0,rProductTotalL+rProductLps);
        rFouling:=MIN(1.0,rFouling+0.002*rRaw);
    END_IF;
    IF xBackwashValve THEN
        rWashOut:=MIN(20.0,rTankL);rTankL:=rTankL-rWashOut;
        rFouling:=MAX(0.0,rFouling-0.12);iStep:=iStep+1;
        IF iStep>=8 THEN iState:=30;iStep:=0;END_IF;
    END_IF;
    IF xRinseValve THEN
        rRinseOut:=MIN(10.0,rTankL);rTankL:=rTankL-rRinseOut;
        rFouling:=MAX(0.0,rFouling-0.04);iStep:=iStep+1;
        IF iStep>=6 THEN iState:=10;iStep:=0;iWashCycles:=MIN(DINT#100000000,iWashCycles+1);END_IF;
    END_IF;
    rWasteLps:=rFilteredLps-rProductLps+rWashOut+rRinseOut;
    rWashTotalL:=MIN(100000000.0,rWashTotalL+rWashOut+rRinseOut);
    rBalanceErrorL:=rTankL-(rBefore-rDeliveredLps+rMakeupAppliedLps+rProductLps-rWashOut-rRinseOut);
END_IF;
