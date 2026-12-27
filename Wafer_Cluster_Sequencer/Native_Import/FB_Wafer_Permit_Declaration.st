FUNCTION_BLOCK FB_Wafer_Permit
VAR_INPUT
    xStart : BOOL;
    xStop : BOOL;
    xReset : BOOL;
    xEStop : BOOL;
    xRobotFault : BOOL;
END_VAR
VAR_OUTPUT
    xPermit : BOOL;
    xStartAllowed : BOOL;
    xResetAllowed : BOOL;
END_VAR
