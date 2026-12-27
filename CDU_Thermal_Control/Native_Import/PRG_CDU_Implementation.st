xStartEdge := xStart AND NOT xStartOld;
xResetEdge := xReset AND NOT xResetOld;
xStartOld := xStart;
xResetOld := xReset;
rLoadKW := LIMIT(0.0, rLoadRequestKW, 200.0);
tStale(IN := xStaleSim, PT := T#2S);
fbPermit(xStart := xStart, xStop := xStop, xReset := xReset, xEStop := xEStopSim, xLeak := xLeakSim, xStale := tStale.Q);
xPermit := fbPermit.xPermit;
(* Plant model, outputs from prior scan. *)
rTargetA := 0.0; rTargetB := 0.0;
IF xCmdA AND NOT xFailA THEN rTargetA := 18.0*rSpeedPct/100.0; END_IF;
IF xCmdB AND NOT xFailB THEN rTargetB := 18.0*rSpeedPct/100.0; END_IF;
rFlowA := rFlowA + 0.1*(rTargetA-rFlowA)/0.8;
rFlowB := rFlowB + 0.1*(rTargetB-rFlowB)/0.8;
rFlowTotal := rFlowA+rFlowB;
xProvenA := (rFlowA >= 5.0) AND NOT xFailA;
xProvenB := (rFlowB >= 5.0) AND NOT xFailB;
(* Water-like surrogate: rho=1000 kg/m3, cp=4.18 kJ/(kg.K), C=800 kJ/K. *)
rRemovedKW := LIMIT(0.0, 1000.0*rFlowTotal/3600.0*4.18*
                       MAX(0.0,rCoolantC-rFacilitySupplyC), 220.0);
rCoolantC := rCoolantC + 0.1*(rLoadKW-rRemovedKW-1.5*(rCoolantC-rFacilitySupplyC))/800.0;
(* Heating is intentionally continuous even after pump stop, like IT load remains.
   Passive cooling 1.5 kW/K is an explicit illustrative model assumption.
   No real equipment connected. Thermal trip reset requires modeled temperature <= 42C. *)
tProof(IN := (iState=10) OR (iState=30), PT := T#5S);
tLowFlow(IN := (iState=20) AND (rFlowTotal<5.0), PT := T#2S);
xLowFlow := tLowFlow.Q;
tLagOn(IN := (iState=20) AND (rSpeedPct>85.0), PT := T#3S);
tLagOff(IN := (iState=20) AND (rSpeedPct<50.0), PT := T#8S);
IF tLagOn.Q THEN xLag:=TRUE; END_IF;
IF tLagOff.Q OR (iState<>20) THEN xLag:=FALSE; END_IF;
IF xEStopSim THEN xTrip:=TRUE; iAlarm:=101;
ELSIF xLeakSim THEN xTrip:=TRUE; iAlarm:=102;
ELSIF tStale.Q THEN xTrip:=TRUE; iAlarm:=103;
ELSIF rCoolantC>45.0 THEN xTrip:=TRUE; iAlarm:=104;
ELSIF ((iState<>0) OR xStartEdge) AND xFailA AND xFailB THEN xTrip:=TRUE; iAlarm:=105;
ELSIF tProof.Q THEN xTrip:=TRUE; iAlarm:=106;
ELSIF xLowFlow THEN xTrip:=TRUE; iAlarm:=107;
END_IF;
IF xTrip THEN
    iState:=90;
    IF xResetEdge AND fbPermit.xResetAllowed AND (rCoolantC<=42.0) AND NOT(xFailA AND xFailB) THEN
        xTrip:=FALSE; iAlarm:=0; iState:=0; xRecovered:=FALSE;
    END_IF;
ELSIF xStop THEN
    iState:=0; xRecovered:=FALSE;
ELSE
    CASE iState OF
    0:
        IF xStartEdge AND fbPermit.xStartAllowed AND NOT (xFailA AND xFailB) THEN
            xLeadB:=NOT xLeadB;
            IF xFailA THEN xLeadB:=TRUE; END_IF;
            IF xFailB THEN xLeadB:=FALSE; END_IF;
            iStartCount:=iStartCount+1;
            iState:=10;
            xRecovered:=FALSE;
        END_IF;
    10:
        IF (xLeadB AND xProvenB) OR (NOT xLeadB AND xProvenA) THEN
            iState:=20;
        END_IF;
    20:
        IF (xLeadB AND xFailB) OR (NOT xLeadB AND xFailA) THEN
            xLeadB:=NOT xLeadB;
            iState:=30;
            xRecovered:=FALSE;
        END_IF;
    30:
        IF (xLeadB AND xProvenB) OR (NOT xLeadB AND xProvenA) THEN
            iState:=20;
            xRecovered:=TRUE;
        END_IF;
    ELSE iState:=0;
    END_CASE;
END_IF;
rError:=rCoolantC-rTargetC;
IF iState=20 THEN
    rSpeedPct:=LIMIT(35.0,60.0+12.0*rError+rIntegral,100.0);
    (* Conditional integration prevents windup. *)
    IF ((rSpeedPct>35.0) AND (rSpeedPct<100.0)) OR
       ((rSpeedPct>=100.0) AND (rError<0.0)) OR
       ((rSpeedPct<=35.0) AND (rError>0.0)) THEN
        rIntegral:=LIMIT(-60.0,rIntegral+0.5*rError*0.1,40.0);
    END_IF;
ELSIF (iState=10) OR (iState=30) THEN
    rSpeedPct:=65.0;
ELSE
    rSpeedPct:=0.0; rIntegral:=0.0;
END_IF;
xCmdA := xPermit AND NOT xTrip AND NOT xFailA AND
    ((iState=10) OR (iState=20) OR (iState=30)) AND (NOT xLeadB OR xLag);
xCmdB := xPermit AND NOT xTrip AND NOT xFailB AND
    ((iState=10) OR (iState=20) OR (iState=30)) AND (xLeadB OR xLag);
(* Simplified pump affinity estimate, 8 kW per virtual pump at full speed. *)
rPumpKW:=0.0;
IF xCmdA THEN rPumpKW:= rPumpKW + 8.0*rSpeedPct*rSpeedPct*rSpeedPct/1000000.0; END_IF;
IF xCmdB THEN rPumpKW:= rPumpKW + 8.0*rSpeedPct*rSpeedPct*rSpeedPct/1000000.0; END_IF;
rFacilityKW:=rLoadKW+rPumpKW+5.0;
rITEnergyKWh:=rITEnergyKWh+rLoadKW*0.1/3600.0;
rFacilityEnergyKWh:=rFacilityEnergyKWh+rFacilityKW*0.1/3600.0;
xRatioValid:=rITEnergyKWh>0.0;
IF xRatioValid THEN rWindowRatio:=rFacilityEnergyKWh/rITEnergyKWh;
ELSE rWindowRatio:=0.0; END_IF;
