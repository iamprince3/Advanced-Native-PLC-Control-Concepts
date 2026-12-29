IF xResetTests THEN
    xDone:=FALSE; iPassed:=0; iFailed:=0; xAllPass:=FALSE;
    dut(xStart:=FALSE, xStop:=FALSE, xReset:=TRUE, xEmergency:=FALSE, xSubmit:=FALSE, xFault1:=FALSE, xFault2:=FALSE, xObstruction1:=FALSE, xObstruction2:=FALSE, iOrigin:=0, iDestination:=5);
ELSIF xRunTests AND NOT xDone THEN
    iPassed:=0; iFailed:=0;
    (* 1. Reset has no jobs or motion *)
    dut(xStart:=FALSE, xStop:=FALSE, xReset:=TRUE, xEmergency:=FALSE, xSubmit:=FALSE, xFault1:=FALSE, xFault2:=FALSE, xObstruction1:=FALSE, xObstruction2:=FALSE, iOrigin:=0, iDestination:=5);
    dut(xStart:=FALSE, xStop:=FALSE, xReset:=FALSE, xEmergency:=FALSE, xSubmit:=FALSE, xFault1:=FALSE, xFault2:=FALSE, xObstruction1:=FALSE, xObstruction2:=FALSE, iOrigin:=0, iDestination:=5);
    IF dut.xQueueInvariant AND (dut.iAccepted=0) AND NOT dut.xRun THEN iPassed:=iPassed+1; ELSE iFailed:=iFailed+1; END_IF;
    (* 2. Start on virtual system *)
    dut(xStart:=FALSE, xStop:=FALSE, xReset:=TRUE, xEmergency:=FALSE, xSubmit:=FALSE, xFault1:=FALSE, xFault2:=FALSE, xObstruction1:=FALSE, xObstruction2:=FALSE, iOrigin:=0, iDestination:=5);
    dut(xStart:=TRUE, xStop:=FALSE, xReset:=FALSE, xEmergency:=FALSE, xSubmit:=FALSE, xFault1:=FALSE, xFault2:=FALSE, xObstruction1:=FALSE, xObstruction2:=FALSE, iOrigin:=0, iDestination:=5);
    IF dut.xRun THEN iPassed:=iPassed+1; ELSE iFailed:=iFailed+1; END_IF;
    (* 3. Valid request accepted and assigned *)
    dut(xStart:=FALSE, xStop:=FALSE, xReset:=TRUE, xEmergency:=FALSE, xSubmit:=FALSE, xFault1:=FALSE, xFault2:=FALSE, xObstruction1:=FALSE, xObstruction2:=FALSE, iOrigin:=0, iDestination:=5);
    dut(xStart:=TRUE, xStop:=FALSE, xReset:=FALSE, xEmergency:=FALSE, xSubmit:=FALSE, xFault1:=FALSE, xFault2:=FALSE, xObstruction1:=FALSE, xObstruction2:=FALSE, iOrigin:=0, iDestination:=5);
    dut(xStart:=FALSE, xStop:=FALSE, xReset:=FALSE, xEmergency:=FALSE, xSubmit:=TRUE, xFault1:=FALSE, xFault2:=FALSE, xObstruction1:=FALSE, xObstruction2:=FALSE, iOrigin:=0, iDestination:=4);
    IF (dut.iAccepted=1) AND (dut.iActive=1) AND (dut.iQueueCount=0) AND dut.xQueueInvariant THEN iPassed:=iPassed+1; ELSE iFailed:=iFailed+1; END_IF;
    (* 4. Reject same-floor call *)
    dut(xStart:=FALSE, xStop:=FALSE, xReset:=TRUE, xEmergency:=FALSE, xSubmit:=FALSE, xFault1:=FALSE, xFault2:=FALSE, xObstruction1:=FALSE, xObstruction2:=FALSE, iOrigin:=0, iDestination:=5);
    dut(xStart:=TRUE, xStop:=FALSE, xReset:=FALSE, xEmergency:=FALSE, xSubmit:=FALSE, xFault1:=FALSE, xFault2:=FALSE, xObstruction1:=FALSE, xObstruction2:=FALSE, iOrigin:=0, iDestination:=5);
    dut(xStart:=FALSE, xStop:=FALSE, xReset:=FALSE, xEmergency:=FALSE, xSubmit:=TRUE, xFault1:=FALSE, xFault2:=FALSE, xObstruction1:=FALSE, xObstruction2:=FALSE, iOrigin:=3, iDestination:=3);
    IF (dut.iRejected=1) AND (dut.iAccepted=0) THEN iPassed:=iPassed+1; ELSE iFailed:=iFailed+1; END_IF;
    (* 5. Finish full trip *)
    dut(xStart:=FALSE, xStop:=FALSE, xReset:=TRUE, xEmergency:=FALSE, xSubmit:=FALSE, xFault1:=FALSE, xFault2:=FALSE, xObstruction1:=FALSE, xObstruction2:=FALSE, iOrigin:=0, iDestination:=5);
    dut(xStart:=TRUE, xStop:=FALSE, xReset:=FALSE, xEmergency:=FALSE, xSubmit:=FALSE, xFault1:=FALSE, xFault2:=FALSE, xObstruction1:=FALSE, xObstruction2:=FALSE, iOrigin:=0, iDestination:=5);
    dut(xStart:=FALSE, xStop:=FALSE, xReset:=FALSE, xEmergency:=FALSE, xSubmit:=TRUE, xFault1:=FALSE, xFault2:=FALSE, xObstruction1:=FALSE, xObstruction2:=FALSE, iOrigin:=0, iDestination:=5);
    FOR j:=1 TO 16 DO
        dut(xStart:=FALSE, xStop:=FALSE, xReset:=FALSE, xEmergency:=FALSE, xSubmit:=FALSE, xFault1:=FALSE, xFault2:=FALSE, xObstruction1:=FALSE, xObstruction2:=FALSE, iOrigin:=0, iDestination:=5);
    END_FOR;
    IF (dut.iCompleted=1) AND (dut.iActive=0) AND dut.xQueueInvariant THEN iPassed:=iPassed+1; ELSE iFailed:=iFailed+1; END_IF;
    (* 6. Two cars dispatched independent calls *)
    dut(xStart:=FALSE, xStop:=FALSE, xReset:=TRUE, xEmergency:=FALSE, xSubmit:=FALSE, xFault1:=FALSE, xFault2:=FALSE, xObstruction1:=FALSE, xObstruction2:=FALSE, iOrigin:=0, iDestination:=5);
    dut(xStart:=TRUE, xStop:=FALSE, xReset:=FALSE, xEmergency:=FALSE, xSubmit:=FALSE, xFault1:=FALSE, xFault2:=FALSE, xObstruction1:=FALSE, xObstruction2:=FALSE, iOrigin:=0, iDestination:=5);
    dut(xStart:=FALSE, xStop:=FALSE, xReset:=FALSE, xEmergency:=FALSE, xSubmit:=TRUE, xFault1:=FALSE, xFault2:=FALSE, xObstruction1:=FALSE, xObstruction2:=FALSE, iOrigin:=0, iDestination:=5);
    dut(xStart:=FALSE, xStop:=FALSE, xReset:=FALSE, xEmergency:=FALSE, xSubmit:=FALSE, xFault1:=FALSE, xFault2:=FALSE, xObstruction1:=FALSE, xObstruction2:=FALSE, iOrigin:=0, iDestination:=5);
    dut(xStart:=FALSE, xStop:=FALSE, xReset:=FALSE, xEmergency:=FALSE, xSubmit:=TRUE, xFault1:=FALSE, xFault2:=FALSE, xObstruction1:=FALSE, xObstruction2:=FALSE, iOrigin:=5, iDestination:=0);
    IF (dut.iAccepted=2) AND (dut.iActive=2) AND dut.xQueueInvariant THEN iPassed:=iPassed+1; ELSE iFailed:=iFailed+1; END_IF;
    (* 7. Both cars fault, queue remains bounded *)
    dut(xStart:=FALSE, xStop:=FALSE, xReset:=TRUE, xEmergency:=FALSE, xSubmit:=FALSE, xFault1:=FALSE, xFault2:=FALSE, xObstruction1:=FALSE, xObstruction2:=FALSE, iOrigin:=0, iDestination:=5);
    dut(xStart:=TRUE, xStop:=FALSE, xReset:=FALSE, xEmergency:=FALSE, xSubmit:=FALSE, xFault1:=FALSE, xFault2:=FALSE, xObstruction1:=FALSE, xObstruction2:=FALSE, iOrigin:=0, iDestination:=5);
    dut(xStart:=FALSE, xStop:=FALSE, xReset:=FALSE, xEmergency:=FALSE, xSubmit:=TRUE, xFault1:=TRUE, xFault2:=TRUE, xObstruction1:=FALSE, xObstruction2:=FALSE, iOrigin:=0, iDestination:=5);
    dut(xStart:=FALSE, xStop:=FALSE, xReset:=FALSE, xEmergency:=FALSE, xSubmit:=FALSE, xFault1:=TRUE, xFault2:=TRUE, xObstruction1:=FALSE, xObstruction2:=FALSE, iOrigin:=0, iDestination:=5);
    IF (dut.iQueueCount=1) AND (dut.iActive=0) AND dut.xAlarm AND dut.xQueueInvariant THEN iPassed:=iPassed+1; ELSE iFailed:=iFailed+1; END_IF;
    (* 8. Obstruction retains door dwell *)
    dut(xStart:=FALSE, xStop:=FALSE, xReset:=TRUE, xEmergency:=FALSE, xSubmit:=FALSE, xFault1:=FALSE, xFault2:=FALSE, xObstruction1:=FALSE, xObstruction2:=FALSE, iOrigin:=0, iDestination:=5);
    dut(xStart:=TRUE, xStop:=FALSE, xReset:=FALSE, xEmergency:=FALSE, xSubmit:=FALSE, xFault1:=FALSE, xFault2:=FALSE, xObstruction1:=FALSE, xObstruction2:=FALSE, iOrigin:=0, iDestination:=5);
    dut(xStart:=FALSE, xStop:=FALSE, xReset:=FALSE, xEmergency:=FALSE, xSubmit:=TRUE, xFault1:=FALSE, xFault2:=FALSE, xObstruction1:=FALSE, xObstruction2:=FALSE, iOrigin:=0, iDestination:=5);
    dut(xStart:=FALSE, xStop:=FALSE, xReset:=FALSE, xEmergency:=FALSE, xSubmit:=FALSE, xFault1:=FALSE, xFault2:=FALSE, xObstruction1:=FALSE, xObstruction2:=FALSE, iOrigin:=0, iDestination:=5);
    FOR j:=1 TO 5 DO
        dut(xStart:=FALSE, xStop:=FALSE, xReset:=FALSE, xEmergency:=FALSE, xSubmit:=FALSE, xFault1:=FALSE, xFault2:=FALSE, xObstruction1:=TRUE, xObstruction2:=FALSE, iOrigin:=0, iDestination:=5);
    END_FOR;
    IF (dut.iPhase1=2) AND (dut.iFloor1=0) AND NOT dut.xUp1 AND NOT dut.xDown1 THEN iPassed:=iPassed+1; ELSE iFailed:=iFailed+1; END_IF;
    (* 9. Car fault freezes assigned car *)
    dut(xStart:=FALSE, xStop:=FALSE, xReset:=TRUE, xEmergency:=FALSE, xSubmit:=FALSE, xFault1:=FALSE, xFault2:=FALSE, xObstruction1:=FALSE, xObstruction2:=FALSE, iOrigin:=0, iDestination:=5);
    dut(xStart:=TRUE, xStop:=FALSE, xReset:=FALSE, xEmergency:=FALSE, xSubmit:=FALSE, xFault1:=FALSE, xFault2:=FALSE, xObstruction1:=FALSE, xObstruction2:=FALSE, iOrigin:=0, iDestination:=5);
    dut(xStart:=FALSE, xStop:=FALSE, xReset:=FALSE, xEmergency:=FALSE, xSubmit:=TRUE, xFault1:=FALSE, xFault2:=FALSE, xObstruction1:=FALSE, xObstruction2:=FALSE, iOrigin:=0, iDestination:=5);
    dut(xStart:=FALSE, xStop:=FALSE, xReset:=FALSE, xEmergency:=FALSE, xSubmit:=FALSE, xFault1:=FALSE, xFault2:=FALSE, xObstruction1:=FALSE, xObstruction2:=FALSE, iOrigin:=0, iDestination:=5);
    FOR j:=1 TO 2 DO
        dut(xStart:=FALSE, xStop:=FALSE, xReset:=FALSE, xEmergency:=FALSE, xSubmit:=FALSE, xFault1:=FALSE, xFault2:=FALSE, xObstruction1:=FALSE, xObstruction2:=FALSE, iOrigin:=0, iDestination:=5);
    END_FOR;
    FOR j:=1 TO 5 DO
        dut(xStart:=FALSE, xStop:=FALSE, xReset:=FALSE, xEmergency:=FALSE, xSubmit:=FALSE, xFault1:=TRUE, xFault2:=FALSE, xObstruction1:=FALSE, xObstruction2:=FALSE, iOrigin:=0, iDestination:=5);
    END_FOR;
    IF (dut.iFloor1=0) AND NOT dut.xUp1 AND NOT dut.xDown1 AND dut.xQueueInvariant THEN iPassed:=iPassed+1; ELSE iFailed:=iFailed+1; END_IF;
    (* 10. Emergency inhibits all outputs *)
    dut(xStart:=FALSE, xStop:=FALSE, xReset:=TRUE, xEmergency:=FALSE, xSubmit:=FALSE, xFault1:=FALSE, xFault2:=FALSE, xObstruction1:=FALSE, xObstruction2:=FALSE, iOrigin:=0, iDestination:=5);
    dut(xStart:=TRUE, xStop:=FALSE, xReset:=FALSE, xEmergency:=FALSE, xSubmit:=FALSE, xFault1:=FALSE, xFault2:=FALSE, xObstruction1:=FALSE, xObstruction2:=FALSE, iOrigin:=0, iDestination:=5);
    dut(xStart:=FALSE, xStop:=FALSE, xReset:=FALSE, xEmergency:=FALSE, xSubmit:=TRUE, xFault1:=FALSE, xFault2:=FALSE, xObstruction1:=FALSE, xObstruction2:=FALSE, iOrigin:=0, iDestination:=5);
    FOR j:=1 TO 4 DO
        dut(xStart:=FALSE, xStop:=FALSE, xReset:=FALSE, xEmergency:=FALSE, xSubmit:=FALSE, xFault1:=FALSE, xFault2:=FALSE, xObstruction1:=FALSE, xObstruction2:=FALSE, iOrigin:=0, iDestination:=5);
    END_FOR;
    dut(xStart:=FALSE, xStop:=FALSE, xReset:=FALSE, xEmergency:=TRUE, xSubmit:=FALSE, xFault1:=FALSE, xFault2:=FALSE, xObstruction1:=FALSE, xObstruction2:=FALSE, iOrigin:=0, iDestination:=5);
    IF NOT dut.xRun AND NOT dut.xUp1 AND NOT dut.xDown1 AND NOT dut.xUp2 AND NOT dut.xDown2 AND NOT dut.xDoor1 AND NOT dut.xDoor2 AND dut.xQueueInvariant THEN iPassed:=iPassed+1; ELSE iFailed:=iFailed+1; END_IF;
    xDone:=TRUE; xAllPass:=(iPassed=10) AND (iFailed=0);
END_IF;
