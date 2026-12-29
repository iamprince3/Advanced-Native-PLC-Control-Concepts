FUNCTION_BLOCK FB_ChargeSystem
VAR_INPUT
    xStart : BOOL;
    xStop : BOOL;
    xReset : BOOL;
    xEmergency : BOOL;
    xGridAvailable : BOOL := TRUE;
    xPlug1 : BOOL := TRUE;
    xPlug2 : BOOL := TRUE;
    xPlug3 : BOOL := TRUE;
    xPlug4 : BOOL := TRUE;
    xPilot1 : BOOL := TRUE;
    xPilot2 : BOOL := TRUE;
    xPilot3 : BOOL := TRUE;
    xPilot4 : BOOL := TRUE;
    xFault1 : BOOL;
    xFault2 : BOOL;
    xFault3 : BOOL;
    xFault4 : BOOL;
    iSiteLimitKW : INT := 66;
    iBaseLoadKW : INT := 10;
    rInitialSOC1 : REAL := 20.0;
    rInitialSOC2 : REAL := 25.0;
    rInitialSOC3 : REAL := 30.0;
    rInitialSOC4 : REAL := 35.0;
END_VAR
VAR_OUTPUT
    xRun : BOOL;
    xAlarm : BOOL;
    xEnable1 : BOOL;
    xEnable2 : BOOL;
    xEnable3 : BOOL;
    xEnable4 : BOOL;
    xLimitOK : BOOL;
    xBalanceOK : BOOL;
    xSiteOverBase : BOOL;
    iAvailableKW : INT;
    rSOC1 : REAL;
    rSOC2 : REAL;
    rSOC3 : REAL;
    rSOC4 : REAL;
    rPower1 : REAL;
    rPower2 : REAL;
    rPower3 : REAL;
    rPower4 : REAL;
    rPowerTotalKW : REAL;
    rEnergyKWh : REAL;
    rBalanceErrorKWh : REAL;
END_VAR
VAR
    control : FB_ChargeLD;
    xInitialized : BOOL;
    xPrevStart : BOOL;
    xStartPulse : BOOL;
    xTrip : BOOL;
    xFaultAny : BOOL;
    xNeed1 : BOOL;
    xNeed2 : BOOL;
    xNeed3 : BOOL;
    xNeed4 : BOOL;
    aSOC : ARRAY[1..4] OF REAL;
    aCap : ARRAY[1..4] OF REAL;
    aP : ARRAY[1..4] OF REAL;
    aEnable : ARRAY[1..4] OF BOOL;
    aAlloc : ARRAY[1..4] OF INT;
    i : INT;
    j : INT;
    k : INT;
    iRotate : INT;
    iUsed : INT;
    iLimit : INT;
    iBase : INT;
    rPrev : REAL;
    rAdded : REAL;
END_VAR
