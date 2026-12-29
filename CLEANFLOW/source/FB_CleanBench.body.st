IF xResetTests THEN
    xDone:=FALSE; iPassed:=0; iFailed:=0; xAllPass:=FALSE;
    dut(xStart:=FALSE, xStop:=FALSE, xReset:=TRUE, xWashRequest:=FALSE, xPumpFault:=FALSE, xQualitySensorFault:=FALSE, rRawNTU:=5.0, rInitialReserveL:=1000.0, rDemandLps:=2.0, rMakeupLps:=0.0);
ELSIF xRunTests AND NOT xDone THEN
    iPassed:=0; iFailed:=0;
    (* 1. Reset leaves all process actuators off *)
    dut(xStart:=FALSE, xStop:=FALSE, xReset:=TRUE, xWashRequest:=FALSE, xPumpFault:=FALSE, xQualitySensorFault:=FALSE, rRawNTU:=5.0, rInitialReserveL:=1000.0, rDemandLps:=2.0, rMakeupLps:=0.0);
    dut(xStart:=FALSE, xStop:=FALSE, xReset:=FALSE, xWashRequest:=FALSE, xPumpFault:=FALSE, xQualitySensorFault:=FALSE, rRawNTU:=5.0, rInitialReserveL:=1000.0, rDemandLps:=2.0, rMakeupLps:=0.0);
    IF NOT dut.xRun AND NOT dut.xFeedPump AND NOT dut.xProductValve AND NOT dut.xBackwashValve THEN iPassed:=iPassed+1; ELSE iFailed:=iFailed+1; END_IF;
    (* 2. Clean raw water and space permit filtration *)
    dut(xStart:=FALSE, xStop:=FALSE, xReset:=TRUE, xWashRequest:=FALSE, xPumpFault:=FALSE, xQualitySensorFault:=FALSE, rRawNTU:=5.0, rInitialReserveL:=1000.0, rDemandLps:=2.0, rMakeupLps:=0.0);
    dut(xStart:=TRUE, xStop:=FALSE, xReset:=FALSE, xWashRequest:=FALSE, xPumpFault:=FALSE, xQualitySensorFault:=FALSE, rRawNTU:=5.0, rInitialReserveL:=1000.0, rDemandLps:=2.0, rMakeupLps:=0.0);
    IF dut.xFeedPump AND dut.xProductValve AND (dut.rProductLps>0.0) AND NOT dut.xRejectValve THEN iPassed:=iPassed+1; ELSE iFailed:=iFailed+1; END_IF;
    (* 3. High turbidity is diverted not admitted *)
    dut(xStart:=FALSE, xStop:=FALSE, xReset:=TRUE, xWashRequest:=FALSE, xPumpFault:=FALSE, xQualitySensorFault:=FALSE, rRawNTU:=5.0, rInitialReserveL:=1000.0, rDemandLps:=2.0, rMakeupLps:=0.0);
    dut(xStart:=TRUE, xStop:=FALSE, xReset:=FALSE, xWashRequest:=FALSE, xPumpFault:=FALSE, xQualitySensorFault:=FALSE, rRawNTU:=25.0, rInitialReserveL:=1000.0, rDemandLps:=2.0, rMakeupLps:=0.0);
    IF dut.xRejectValve AND NOT dut.xProductValve AND (dut.rProductLps=0.0) AND (dut.rWasteLps>0.0) THEN iPassed:=iPassed+1; ELSE iFailed:=iFailed+1; END_IF;
    (* 4. Filter loading increases virtual differential pressure *)
    dut(xStart:=FALSE, xStop:=FALSE, xReset:=TRUE, xWashRequest:=FALSE, xPumpFault:=FALSE, xQualitySensorFault:=FALSE, rRawNTU:=5.0, rInitialReserveL:=1000.0, rDemandLps:=2.0, rMakeupLps:=0.0);
    dut(xStart:=TRUE, xStop:=FALSE, xReset:=FALSE, xWashRequest:=FALSE, xPumpFault:=FALSE, xQualitySensorFault:=FALSE, rRawNTU:=5.0, rInitialReserveL:=1000.0, rDemandLps:=2.0, rMakeupLps:=0.0);
    FOR j:=1 TO 20 DO
        dut(xStart:=FALSE, xStop:=FALSE, xReset:=FALSE, xWashRequest:=FALSE, xPumpFault:=FALSE, xQualitySensorFault:=FALSE, rRawNTU:=5.0, rInitialReserveL:=1000.0, rDemandLps:=2.0, rMakeupLps:=0.0);
    END_FOR;
    IF (dut.rDPBar>0.15) AND (dut.rFouling>0.1) THEN iPassed:=iPassed+1; ELSE iFailed:=iFailed+1; END_IF;
    (* 5. Manual wash exclusively consumes reserve *)
    dut(xStart:=FALSE, xStop:=FALSE, xReset:=TRUE, xWashRequest:=FALSE, xPumpFault:=FALSE, xQualitySensorFault:=FALSE, rRawNTU:=5.0, rInitialReserveL:=1000.0, rDemandLps:=2.0, rMakeupLps:=0.0);
    dut(xStart:=TRUE, xStop:=FALSE, xReset:=FALSE, xWashRequest:=FALSE, xPumpFault:=FALSE, xQualitySensorFault:=FALSE, rRawNTU:=5.0, rInitialReserveL:=1000.0, rDemandLps:=2.0, rMakeupLps:=0.0);
    dut(xStart:=FALSE, xStop:=FALSE, xReset:=FALSE, xWashRequest:=TRUE, xPumpFault:=FALSE, xQualitySensorFault:=FALSE, rRawNTU:=5.0, rInitialReserveL:=1000.0, rDemandLps:=2.0, rMakeupLps:=0.0);
    IF dut.xBackwashValve AND NOT dut.xFeedPump AND NOT dut.xProductValve AND (dut.rWashTotalL>0.0) THEN iPassed:=iPassed+1; ELSE iFailed:=iFailed+1; END_IF;
    (* 6. Wash and rinse ordered before service *)
    dut(xStart:=FALSE, xStop:=FALSE, xReset:=TRUE, xWashRequest:=FALSE, xPumpFault:=FALSE, xQualitySensorFault:=FALSE, rRawNTU:=5.0, rInitialReserveL:=1000.0, rDemandLps:=2.0, rMakeupLps:=0.0);
    dut(xStart:=TRUE, xStop:=FALSE, xReset:=FALSE, xWashRequest:=FALSE, xPumpFault:=FALSE, xQualitySensorFault:=FALSE, rRawNTU:=5.0, rInitialReserveL:=1000.0, rDemandLps:=2.0, rMakeupLps:=0.0);
    dut(xStart:=FALSE, xStop:=FALSE, xReset:=FALSE, xWashRequest:=TRUE, xPumpFault:=FALSE, xQualitySensorFault:=FALSE, rRawNTU:=5.0, rInitialReserveL:=1000.0, rDemandLps:=2.0, rMakeupLps:=0.0);
    FOR j:=1 TO 7 DO
        dut(xStart:=FALSE, xStop:=FALSE, xReset:=FALSE, xWashRequest:=FALSE, xPumpFault:=FALSE, xQualitySensorFault:=FALSE, rRawNTU:=5.0, rInitialReserveL:=1000.0, rDemandLps:=2.0, rMakeupLps:=0.0);
    END_FOR;
    IF (dut.iState=30) AND NOT dut.xProductValve THEN iPassed:=iPassed+1; ELSE iFailed:=iFailed+1; END_IF;
    (* 7. Full wash and rinse restore service *)
    dut(xStart:=FALSE, xStop:=FALSE, xReset:=TRUE, xWashRequest:=FALSE, xPumpFault:=FALSE, xQualitySensorFault:=FALSE, rRawNTU:=5.0, rInitialReserveL:=1000.0, rDemandLps:=2.0, rMakeupLps:=0.0);
    dut(xStart:=TRUE, xStop:=FALSE, xReset:=FALSE, xWashRequest:=FALSE, xPumpFault:=FALSE, xQualitySensorFault:=FALSE, rRawNTU:=5.0, rInitialReserveL:=1000.0, rDemandLps:=2.0, rMakeupLps:=0.0);
    dut(xStart:=FALSE, xStop:=FALSE, xReset:=FALSE, xWashRequest:=TRUE, xPumpFault:=FALSE, xQualitySensorFault:=FALSE, rRawNTU:=5.0, rInitialReserveL:=1000.0, rDemandLps:=2.0, rMakeupLps:=0.0);
    FOR j:=1 TO 13 DO
        dut(xStart:=FALSE, xStop:=FALSE, xReset:=FALSE, xWashRequest:=FALSE, xPumpFault:=FALSE, xQualitySensorFault:=FALSE, rRawNTU:=5.0, rInitialReserveL:=1000.0, rDemandLps:=2.0, rMakeupLps:=0.0);
    END_FOR;
    IF (dut.iState=10) AND (dut.iWashCycles=1) AND (dut.rWashTotalL>=219.0) AND (ABS(dut.rBalanceErrorL)<0.01) THEN iPassed:=iPassed+1; ELSE iFailed:=iFailed+1; END_IF;
    (* 8. Insufficient reserve enters hold *)
    dut(xStart:=FALSE, xStop:=FALSE, xReset:=TRUE, xWashRequest:=FALSE, xPumpFault:=FALSE, xQualitySensorFault:=FALSE, rRawNTU:=5.0, rInitialReserveL:=1000.0, rDemandLps:=2.0, rMakeupLps:=0.0);
    dut(xStart:=FALSE, xStop:=FALSE, xReset:=TRUE, xWashRequest:=FALSE, xPumpFault:=FALSE, xQualitySensorFault:=FALSE, rRawNTU:=5.0, rInitialReserveL:=50.0, rDemandLps:=2.0, rMakeupLps:=0.0);
    dut(xStart:=TRUE, xStop:=FALSE, xReset:=FALSE, xWashRequest:=FALSE, xPumpFault:=FALSE, xQualitySensorFault:=FALSE, rRawNTU:=5.0, rInitialReserveL:=1000.0, rDemandLps:=2.0, rMakeupLps:=0.0);
    dut(xStart:=FALSE, xStop:=FALSE, xReset:=FALSE, xWashRequest:=TRUE, xPumpFault:=FALSE, xQualitySensorFault:=FALSE, rRawNTU:=5.0, rInitialReserveL:=1000.0, rDemandLps:=2.0, rMakeupLps:=0.0);
    IF (dut.iState=40) AND dut.xLowReserve AND NOT dut.xBackwashValve AND NOT dut.xProductValve THEN iPassed:=iPassed+1; ELSE iFailed:=iFailed+1; END_IF;
    (* 9. Quality sensor trip closes virtual outputs *)
    dut(xStart:=FALSE, xStop:=FALSE, xReset:=TRUE, xWashRequest:=FALSE, xPumpFault:=FALSE, xQualitySensorFault:=FALSE, rRawNTU:=5.0, rInitialReserveL:=1000.0, rDemandLps:=2.0, rMakeupLps:=0.0);
    dut(xStart:=TRUE, xStop:=FALSE, xReset:=FALSE, xWashRequest:=FALSE, xPumpFault:=FALSE, xQualitySensorFault:=FALSE, rRawNTU:=5.0, rInitialReserveL:=1000.0, rDemandLps:=2.0, rMakeupLps:=0.0);
    dut(xStart:=FALSE, xStop:=FALSE, xReset:=FALSE, xWashRequest:=FALSE, xPumpFault:=FALSE, xQualitySensorFault:=TRUE, rRawNTU:=5.0, rInitialReserveL:=1000.0, rDemandLps:=2.0, rMakeupLps:=0.0);
    IF NOT dut.xRun AND NOT dut.xFeedPump AND NOT dut.xProductValve AND dut.xAlarm THEN iPassed:=iPassed+1; ELSE iFailed:=iFailed+1; END_IF;
    (* 10. Stop during wash excludes every process path *)
    dut(xStart:=FALSE, xStop:=FALSE, xReset:=TRUE, xWashRequest:=FALSE, xPumpFault:=FALSE, xQualitySensorFault:=FALSE, rRawNTU:=5.0, rInitialReserveL:=1000.0, rDemandLps:=2.0, rMakeupLps:=0.0);
    dut(xStart:=TRUE, xStop:=FALSE, xReset:=FALSE, xWashRequest:=FALSE, xPumpFault:=FALSE, xQualitySensorFault:=FALSE, rRawNTU:=5.0, rInitialReserveL:=1000.0, rDemandLps:=2.0, rMakeupLps:=0.0);
    dut(xStart:=FALSE, xStop:=FALSE, xReset:=FALSE, xWashRequest:=TRUE, xPumpFault:=FALSE, xQualitySensorFault:=FALSE, rRawNTU:=5.0, rInitialReserveL:=1000.0, rDemandLps:=2.0, rMakeupLps:=0.0);
    dut(xStart:=FALSE, xStop:=TRUE, xReset:=FALSE, xWashRequest:=FALSE, xPumpFault:=FALSE, xQualitySensorFault:=FALSE, rRawNTU:=5.0, rInitialReserveL:=1000.0, rDemandLps:=2.0, rMakeupLps:=0.0);
    IF NOT dut.xRun AND NOT dut.xBackwashValve AND NOT dut.xRinseValve AND NOT dut.xWasteValve THEN iPassed:=iPassed+1; ELSE iFailed:=iFailed+1; END_IF;
    (* 11. Exact reservoir mass balance under source and demand *)
    dut(xStart:=FALSE, xStop:=FALSE, xReset:=TRUE, xWashRequest:=FALSE, xPumpFault:=FALSE, xQualitySensorFault:=FALSE, rRawNTU:=5.0, rInitialReserveL:=1000.0, rDemandLps:=2.0, rMakeupLps:=0.0);
    dut(xStart:=TRUE, xStop:=FALSE, xReset:=FALSE, xWashRequest:=FALSE, xPumpFault:=FALSE, xQualitySensorFault:=FALSE, rRawNTU:=5.0, rInitialReserveL:=1000.0, rDemandLps:=2.0, rMakeupLps:=0.0);
    FOR j:=1 TO 10 DO
        dut(xStart:=FALSE, xStop:=FALSE, xReset:=FALSE, xWashRequest:=FALSE, xPumpFault:=FALSE, xQualitySensorFault:=FALSE, rRawNTU:=5.0, rInitialReserveL:=1000.0, rDemandLps:=9.0, rMakeupLps:=5.0);
    END_FOR;
    IF (ABS(dut.rBalanceErrorL)<0.01) AND (dut.rTankL>=0.0) AND (dut.rTankL<=2000.0) THEN iPassed:=iPassed+1; ELSE iFailed:=iFailed+1; END_IF;
    xDone:=TRUE; xAllPass:=(iPassed=11) AND (iFailed=0);
END_IF;
