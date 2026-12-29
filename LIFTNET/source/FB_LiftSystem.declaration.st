FUNCTION_BLOCK FB_LiftSystem
VAR_INPUT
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
END_VAR
VAR_OUTPUT
    xRun : BOOL;
    xAlarm : BOOL;
    xUp1 : BOOL;
    xDown1 : BOOL;
    xDoor1 : BOOL;
    xUp2 : BOOL;
    xDown2 : BOOL;
    xDoor2 : BOOL;
    xQueueInvariant : BOOL;
    iFloor1 : INT;
    iFloor2 : INT;
    iPhase1 : INT;
    iPhase2 : INT;
    iQueueCount : INT;
    iActive : INT;
    iAccepted : DINT;
    iRejected : DINT;
    iCompleted : DINT;
END_VAR
VAR
    control : FB_LiftLD;
    xInitialized : BOOL;
    xPrevStart : BOOL;
    xPrevSubmit : BOOL;
    xStartPulse : BOOL;
    xSubmitPulse : BOOL;
    xTrip : BOOL;
    xFaultAny : BOOL;
    xReqUp1 : BOOL;
    xReqDown1 : BOOL;
    xReqDoor1 : BOOL;
    xClosed1 : BOOL;
    xReqUp2 : BOOL;
    xReqDown2 : BOOL;
    xReqDoor2 : BOOL;
    xClosed2 : BOOL;
    aFloor : ARRAY[1..2] OF INT;
    aPhase : ARRAY[1..2] OF INT;
    aOrigin : ARRAY[1..2] OF INT;
    aDest : ARRAY[1..2] OF INT;
    aDwell : ARRAY[1..2] OF INT;
    aFault : ARRAY[1..2] OF BOOL;
    aBlocked : ARRAY[1..2] OF BOOL;
    aUp : ARRAY[1..2] OF BOOL;
    aDown : ARRAY[1..2] OF BOOL;
    aDoor : ARRAY[1..2] OF BOOL;
    aQOrigin : ARRAY[1..8] OF INT;
    aQDest : ARRAY[1..8] OF INT;
    i : INT;
    j : INT;
    k : INT;
    best : INT;
    cost : INT;
    bestCost : INT;
    target : INT;
    lastCar : INT;
END_VAR
