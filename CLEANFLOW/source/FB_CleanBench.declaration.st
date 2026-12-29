FUNCTION_BLOCK FB_CleanBench
VAR_INPUT
    xResetTests : BOOL;
    xRunTests : BOOL;
END_VAR
VAR_OUTPUT
    xDone : BOOL;
    xAllPass : BOOL;
    iPassed : INT;
    iFailed : INT;
END_VAR
VAR
    dut : FB_CleanSystem;
    j : INT;
END_VAR
