PROGRAM PLC_PRG
VAR
    system : FB_LiftSystem;
    tests : FB_LiftBench;
    xStart : BOOL;
    xStop : BOOL;
    xReset : BOOL;
    xEmergency : BOOL;
    xSubmit : BOOL;
    xFault1 : BOOL;
    xFault2 : BOOL;
    xObstruction1 : BOOL;
    xObstruction2 : BOOL;
    iOrigin : INT := 0;
    iDestination : INT := 5;
    xResetTests : BOOL;
    xRunTests : BOOL;
END_VAR
