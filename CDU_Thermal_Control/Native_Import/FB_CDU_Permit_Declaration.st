FUNCTION_BLOCK FB_CDU_Permit
VAR_INPUT
    xStart : BOOL;
    xStop : BOOL;
    xReset : BOOL;
    xEStop : BOOL;
    xLeak : BOOL;
    xStale : BOOL;
END_VAR
VAR_OUTPUT
    xPermit : BOOL;
    xStartAllowed : BOOL;
    xResetAllowed : BOOL;
END_VAR
