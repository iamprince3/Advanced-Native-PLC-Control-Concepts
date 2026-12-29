
(* Abstract six-floor grid, one floor per virtual model second, not physical elevator controller. *)
xStartPulse:=xStart AND NOT xPrevStart; xPrevStart:=xStart;
xSubmitPulse:=xSubmit AND NOT xPrevSubmit; xPrevSubmit:=xSubmit;
xTrip:=xEmergency; xFaultAny:=xEmergency OR xFault1 OR xFault2 OR xObstruction1 OR xObstruction2;
IF xReset OR NOT xInitialized THEN
    xInitialized:=TRUE; aFloor[1]:=0; aFloor[2]:=5;
    FOR i:=1 TO 2 DO aPhase[i]:=0; aOrigin[i]:=0; aDest[i]:=0; aDwell[i]:=0; END_FOR;
    iQueueCount:=0; iAccepted:=0; iRejected:=0; iCompleted:=0; lastCar:=2;
END_IF;
aFault[1]:=xFault1; aFault[2]:=xFault2; aBlocked[1]:=xObstruction1; aBlocked[2]:=xObstruction2;
xReqUp1:=((aPhase[1]=1) AND (aFloor[1]<aOrigin[1])) OR ((aPhase[1]=3) AND (aFloor[1]<aDest[1]));
xReqDown1:=((aPhase[1]=1) AND (aFloor[1]>aOrigin[1])) OR ((aPhase[1]=3) AND (aFloor[1]>aDest[1]));
xReqDoor1:=(aPhase[1]=2) OR (aPhase[1]=4); xClosed1:=NOT xReqDoor1;
xReqUp2:=((aPhase[2]=1) AND (aFloor[2]<aOrigin[2])) OR ((aPhase[2]=3) AND (aFloor[2]<aDest[2]));
xReqDown2:=((aPhase[2]=1) AND (aFloor[2]>aOrigin[2])) OR ((aPhase[2]=3) AND (aFloor[2]>aDest[2]));
xReqDoor2:=(aPhase[2]=2) OR (aPhase[2]=4); xClosed2:=NOT xReqDoor2;
control(xStartPulse:=xStartPulse,xStop:=xStop,xReset:=xReset,xTrip:=xTrip,xFaultAny:=xFaultAny,
    xReqUp1:=xReqUp1,xReqDown1:=xReqDown1,xReqDoor1:=xReqDoor1,xClosed1:=xClosed1,xFault1:=xFault1,xObstruction1:=xObstruction1,
    xReqUp2:=xReqUp2,xReqDown2:=xReqDown2,xReqDoor2:=xReqDoor2,xClosed2:=xClosed2,xFault2:=xFault2,xObstruction2:=xObstruction2);
xRun:=control.xRun; xAlarm:=control.xAlarmLatch;
xUp1:=control.xUp1; xDown1:=control.xDown1; xDoor1:=control.xDoor1; xUp2:=control.xUp2; xDown2:=control.xDown2; xDoor2:=control.xDoor2;
aUp[1]:=xUp1; aDown[1]:=xDown1; aDoor[1]:=xDoor1; aUp[2]:=xUp2; aDown[2]:=xDown2; aDoor[2]:=xDoor2;
IF xRun AND NOT xReset THEN
    IF xSubmitPulse THEN
        IF (iOrigin>=0) AND (iOrigin<=5) AND (iDestination>=0) AND (iDestination<=5) AND (iOrigin<>iDestination) AND (iQueueCount<8) THEN
            iQueueCount:=iQueueCount+1; aQOrigin[iQueueCount]:=iOrigin; aQDest[iQueueCount]:=iDestination; iAccepted:=iAccepted+1;
        ELSE iRejected:=iRejected+1; END_IF;
    END_IF;
    FOR i:=1 TO 2 DO
        IF NOT aFault[i] THEN
            IF aUp[i] THEN aFloor[i]:=MIN(5,aFloor[i]+1); ELSIF aDown[i] THEN aFloor[i]:=MAX(0,aFloor[i]-1); END_IF;
            CASE aPhase[i] OF
            1: IF aFloor[i]=aOrigin[i] THEN aPhase[i]:=2; aDwell[i]:=0; END_IF;
            2: IF aDoor[i] AND NOT aBlocked[i] THEN aDwell[i]:=aDwell[i]+1; END_IF;
               IF aDwell[i]>=2 THEN aPhase[i]:=3; aDwell[i]:=0; END_IF;
            3: IF aFloor[i]=aDest[i] THEN aPhase[i]:=4; aDwell[i]:=0; END_IF;
            4: IF aDoor[i] AND NOT aBlocked[i] THEN aDwell[i]:=aDwell[i]+1; END_IF;
               IF aDwell[i]>=2 THEN aPhase[i]:=0; aDwell[i]:=0; iCompleted:=iCompleted+1; END_IF;
            END_CASE;
        END_IF;
    END_FOR;
    (* Queue FIFO; nearest idle healthy car to queue head; rotate equal-cost ties. *)
    FOR k:=1 TO 2 DO
        IF iQueueCount>0 THEN
            best:=0; bestCost:=99;
            FOR j:=1 TO 2 DO
                i:=((lastCar+j-1) MOD 2)+1;
                IF (aPhase[i]=0) AND NOT aFault[i] AND NOT aBlocked[i] THEN
                    cost:=ABS(aFloor[i]-aQOrigin[1]);
                    IF cost<bestCost THEN best:=i; bestCost:=cost; END_IF;
                END_IF;
            END_FOR;
            IF best>0 THEN
                aOrigin[best]:=aQOrigin[1]; aDest[best]:=aQDest[1]; aPhase[best]:=1; lastCar:=best;
                FOR j:=1 TO iQueueCount-1 DO aQOrigin[j]:=aQOrigin[j+1]; aQDest[j]:=aQDest[j+1]; END_FOR;
                iQueueCount:=iQueueCount-1;
            END_IF;
        END_IF;
    END_FOR;
END_IF;
iFloor1:=aFloor[1]; iFloor2:=aFloor[2]; iPhase1:=aPhase[1]; iPhase2:=aPhase[2];
iActive:=0; FOR i:=1 TO 2 DO IF aPhase[i]<>0 THEN iActive:=iActive+1; END_IF; END_FOR;
xQueueInvariant:=(iAccepted=iCompleted+INT_TO_DINT(iQueueCount)+INT_TO_DINT(iActive));
