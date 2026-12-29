FUNCTION_BLOCK FB_ChargeLD
VAR_INPUT
    xFault1 : BOOL;
    xFault2 : BOOL;
    xFault3 : BOOL;
    xFault4 : BOOL;
    xFaultAny : BOOL;
    xNeed1 : BOOL;
    xNeed2 : BOOL;
    xNeed3 : BOOL;
    xNeed4 : BOOL;
    xPilot1 : BOOL;
    xPilot2 : BOOL;
    xPilot3 : BOOL;
    xPilot4 : BOOL;
    xPlug1 : BOOL;
    xPlug2 : BOOL;
    xPlug3 : BOOL;
    xPlug4 : BOOL;
    xReset : BOOL;
    xStartPulse : BOOL;
    xStop : BOOL;
    xTrip : BOOL;
END_VAR
VAR_OUTPUT
    xRun : BOOL;
    xAlarmLatch : BOOL;
    xEnable1 : BOOL;
    xEnable2 : BOOL;
    xEnable3 : BOOL;
    xEnable4 : BOOL;
END_VAR
