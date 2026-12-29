FUNCTION_BLOCK FB_LiftBench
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
    dut : FB_LiftSystem;
    j : INT;
END_VAR
