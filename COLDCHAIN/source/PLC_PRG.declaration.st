PROGRAM PLC_PRG
VAR
    system : FB_ColdSystem;
    tests : FB_ColdBench;
    xStart : BOOL;
    xStop : BOOL;
    xReset : BOOL;
    xAuto : BOOL := TRUE;
    xDoor1 : BOOL;
    xDoor2 : BOOL;
    xDoor3 : BOOL;
    xFaultC1 : BOOL;
    xFaultC2 : BOOL;
    xSensorFault1 : BOOL;
    xSensorFault2 : BOOL;
    xSensorFault3 : BOOL;
    xDefrostRequest : BOOL;
    rAmbient : REAL := 26.0;
    xResetTests : BOOL;
    xRunTests : BOOL;
END_VAR
