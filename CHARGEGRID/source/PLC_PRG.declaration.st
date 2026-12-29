PROGRAM PLC_PRG
VAR
    system : FB_ChargeSystem;
    tests : FB_ChargeBench;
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
    xResetTests : BOOL;
    xRunTests : BOOL;
END_VAR
