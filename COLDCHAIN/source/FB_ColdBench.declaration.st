FUNCTION_BLOCK FB_ColdBench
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
    dut : FB_ColdSystem;
    j : INT;
END_VAR
