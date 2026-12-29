FUNCTION_BLOCK FB_LiftLD
VAR_INPUT
    xClosed1 : BOOL;
    xClosed2 : BOOL;
    xFault1 : BOOL;
    xFault2 : BOOL;
    xFaultAny : BOOL;
    xObstruction1 : BOOL;
    xObstruction2 : BOOL;
    xReqDoor1 : BOOL;
    xReqDoor2 : BOOL;
    xReqDown1 : BOOL;
    xReqDown2 : BOOL;
    xReqUp1 : BOOL;
    xReqUp2 : BOOL;
    xReset : BOOL;
    xStartPulse : BOOL;
    xStop : BOOL;
    xTrip : BOOL;
END_VAR
VAR_OUTPUT
    xRun : BOOL;
    xAlarmLatch : BOOL;
    xUp1 : BOOL;
    xDown1 : BOOL;
    xDoor1 : BOOL;
    xUp2 : BOOL;
    xDown2 : BOOL;
    xDoor2 : BOOL;
END_VAR
