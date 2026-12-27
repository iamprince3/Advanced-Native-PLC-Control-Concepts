PROGRAM PRG_CDU
VAR
    xStart, xStop, xReset, xEStopSim, xLeakSim, xStaleSim : BOOL;
    xFailA, xFailB : BOOL;
    rLoadRequestKW : REAL := 120.0;
    xStartOld, xStartEdge, xResetOld, xResetEdge : BOOL;
    xPermit, xTrip, xLeadB, xCmdA, xCmdB : BOOL;
    xProvenA, xProvenB, xRecovered, xLag : BOOL;
    xLowFlow : BOOL;
    iState : INT;
    iAlarm : INT;
    iStartCount : UDINT;
    rCoolantC : REAL := 29.0;
    rFacilitySupplyC : REAL := 22.0;
    rTargetC : REAL := 30.0;
    rLoadKW, rSpeedPct, rError, rIntegral : REAL;
    rFlowA, rFlowB, rFlowTotal, rTargetA, rTargetB : REAL;
    rRemovedKW, rPumpKW, rFacilityKW, rITEnergyKWh, rFacilityEnergyKWh : REAL;
    rWindowRatio : REAL;
    xRatioValid : BOOL;
    tStale, tProof, tLowFlow, tLagOn, tLagOff : TON;
    fbPermit : FB_CDU_Permit;
END_VAR
