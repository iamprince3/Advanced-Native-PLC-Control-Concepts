PROGRAM PLC_PRG
VAR
    system : FB_CleanSystem;
    tests : FB_CleanBench;
    xStart : BOOL;
    xStop : BOOL;
    xReset : BOOL;
    xWashRequest : BOOL;
    xPumpFault : BOOL;
    xQualitySensorFault : BOOL;
    rRawNTU : REAL := 5.0;
    rInitialReserveL : REAL := 1000.0;
    rDemandLps : REAL := 2.0;
    rMakeupLps : REAL := 0.0;
    xResetTests : BOOL;
    xRunTests : BOOL;
END_VAR
