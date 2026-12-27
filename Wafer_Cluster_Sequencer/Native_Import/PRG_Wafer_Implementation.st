(* Reject corrupt fixture indices before dereferencing wafer IDs. *)
xInvariantOK:=TRUE;
FOR i:=1 TO 4 DO
    IF (aSlot[i]<0) OR (aSlot[i]>6) THEN xInvariantOK:=FALSE; END_IF;
END_FOR;
FOR i:=1 TO 6 DO
    IF (aLoc[i]<0) OR (aLoc[i]>6) THEN xInvariantOK:=FALSE; END_IF;
END_FOR;
IF (iRobot<0) OR (iRobot>6) OR (xBusy AND ((iWafer<1) OR (iWafer>6))) THEN xInvariantOK:=FALSE; END_IF;
IF NOT xInvariantOK THEN xTrip:=TRUE; xRun:=FALSE; iAlarm:=206; RETURN; END_IF;
udiTick:=udiTick+1;
xStartEdge:=xStart AND NOT xStartOld;
xResetEdge:=xReset AND NOT xResetOld;
xStartOld:=xStart; xResetOld:=xReset;
xVacOK[1]:=NOT xPressureFault1;
xVacOK[2]:=NOT xPressureFault2;
fbPermit(xStart := xStart, xStop := xStop, xReset := xReset, xEStop := xEStopSim, xRobotFault := xRobotFault);
xPermit := fbPermit.xPermit;
IF NOT xPermit THEN
    xTrip:=TRUE;
    IF xEStopSim THEN iAlarm:=201; ELSE iAlarm:=202; END_IF;
END_IF;
(* Process fault freezes progress and is a warning, not a false completion. *)
IF xProcFault1 OR xProcFault2 THEN
    IF NOT xTrip THEN iAlarm:=203; END_IF;
ELSIF NOT xTrip THEN iAlarm:=0; END_IF;
IF xResetEdge AND fbPermit.xResetAllowed AND xTrip THEN
    (* Explicit operator reset stops run and retains material ownership. *)
    xTrip:=FALSE; xRun:=FALSE; iAlarm:=0;
END_IF;
IF xStop OR xTrip THEN xRun:=FALSE;
ELSIF xStartEdge AND fbPermit.xStartAllowed THEN xRun:=TRUE; END_IF;
(* Process timer only advances if an actual wafer owns the slot. *)
IF xRun THEN
    FOR i:=3 TO 4 DO
        IF aSlot[i]<>0 THEN
            IF ((i=3) AND NOT xProcFault1) OR ((i=4) AND NOT xProcFault2) THEN
                IF aTicks[i]<50 THEN aTicks[i]:=aTicks[i]+1; END_IF;
                IF aTicks[i]>=50 THEN aProcessed[aSlot[i]]:=TRUE; END_IF;
            END_IF;
        ELSE aTicks[i]:=0; END_IF;
    END_FOR;
    (* Load-lock vacuum is just a virtual matched-state flag and dwell. *)
    FOR i:=1 TO 2 DO
        IF aSlot[i]<>0 AND xVacOK[i] THEN
            IF aTicks[i]<20 THEN aTicks[i]:=aTicks[i]+1; END_IF;
        ELSE aTicks[i]:=0; END_IF;
    END_FOR;
    IF NOT xBusy THEN
        iSrc:=0; iDst:=0; iWafer:=0;
        (* Prioritize evacuating finished wafer into empty matched load lock. *)
        FOR i:=3 TO 4 DO
            IF aSlot[i]<>0 THEN
                IF aProcessed[aSlot[i]] AND (iWafer=0) THEN
                    FOR iJ:=1 TO 2 DO
                        IF (iWafer=0) AND (aSlot[iJ]=0) AND xVacOK[iJ] THEN
                            iSrc:=i; iDst:=iJ; iWafer:=aSlot[i];
                        END_IF;
                    END_FOR;
                END_IF;
            END_IF;
        END_FOR;
        (* Dispatch raw wafer from a ready lock to a vacant process chamber. *)
        FOR i:=1 TO 2 DO
            IF (aSlot[i]<>0) AND xVacOK[i] AND (aTicks[i]>=20) THEN
                IF NOT aProcessed[aSlot[i]] THEN
                    FOR iJ:=3 TO 4 DO
                        IF (iWafer=0) AND (aSlot[iJ]=0) AND
                        (((iJ=3) AND NOT xProcFault1) OR ((iJ=4) AND NOT xProcFault2)) THEN
                            iSrc:=i; iDst:=iJ; iWafer:=aSlot[i];
                        END_IF;
                    END_FOR;
                END_IF;
            END_IF;
        END_FOR;
        (* Source/output exchange occurs only in the virtual isolated lock. *)
        FOR i:=1 TO 2 DO
            IF (iWafer=0) AND (aSlot[i]<>0) AND xVacOK[i] AND (aTicks[i]>=20) THEN
                IF aProcessed[aSlot[i]] THEN
                    iSrc:=i; iDst:=5; iWafer:=aSlot[i];
                END_IF;
            END_IF;
        END_FOR;
        FOR i:=1 TO 6 DO
            IF (iWafer=0) AND (aLoc[i]=0) AND (aSlot[1]=0) AND (aSlot[2]=0) THEN
                FOR iJ:=1 TO 2 DO
                    IF (iWafer=0) AND (aSlot[iJ]=0) AND xVacOK[iJ] THEN
                        iSrc:=0; iDst:=iJ; iWafer:=i;
                    END_IF;
                END_FOR;
            END_IF;
        END_FOR;
        IF iWafer<>0 THEN xBusy:=TRUE; iPick:=0; iPlace:=0; END_IF;
    ELSE
        (* Recheck source and destination conditions before each commit.
           Do not index arrays with 0 or 5. *)
        xMoveValid:=xPermit;
        IF (iSrc>=1) AND (iSrc<=2) THEN xMoveValid:=xMoveValid AND xVacOK[iSrc]; END_IF;
        IF (iDst>=1) AND (iDst<=2) THEN xMoveValid:=xMoveValid AND xVacOK[iDst]; END_IF;
        IF iDst=3 THEN xMoveValid:=xMoveValid AND NOT xProcFault1; END_IF;
        IF iDst=4 THEN xMoveValid:=xMoveValid AND NOT xProcFault2; END_IF;
        IF xMoveValid THEN
            IF iRobot=0 THEN
                iPick:=iPick+1;
                IF iPick>=10 THEN
                    IF (iSrc>=1) AND (iSrc<=4) THEN
                        IF aSlot[iSrc]=iWafer THEN aSlot[iSrc]:=0; aTicks[iSrc]:=0;
                        ELSE xTrip:=TRUE; iAlarm:=204; END_IF;
                    ELSIF aLoc[iWafer]<>0 THEN xTrip:=TRUE; iAlarm:=204; END_IF;
                    IF NOT xTrip THEN iRobot:=iWafer; aLoc[iWafer]:=6; END_IF;
                END_IF;
            ELSE
                iPlace:=iPlace+1;
                IF iPlace>=10 THEN
                    IF (iDst>=1) AND (iDst<=4) THEN
                       IF aSlot[iDst]=0 THEN aSlot[iDst]:=iRobot; aTicks[iDst]:=0;
                       ELSE xTrip:=TRUE; iAlarm:=205; END_IF;
                    END_IF;
                    IF NOT xTrip THEN
                        aLoc[iRobot]:=iDst;
                        iRobot:=0; xBusy:=FALSE; iWafer:=0;
                    END_IF;
                END_IF;
            END_IF;
        END_IF;
    END_IF;
END_IF;
(* Conservation and agreement check, every scan. *)
iOutput:=0; iPending:=0; xInvariantOK:=TRUE;
FOR i:=1 TO 6 DO
    iSelect:=0;
    IF aLoc[i]=5 THEN iOutput:=iOutput+1; END_IF;
    IF aLoc[i]=0 THEN iPending:=iPending+1; END_IF;
    IF aLoc[i]=6 THEN
        IF iRobot<>i THEN xInvariantOK:=FALSE; END_IF;
    END_IF;
    FOR iJ:=1 TO 4 DO
        IF aSlot[iJ]=i THEN
            iSelect:=iSelect+1;
            IF aLoc[i]<>iJ THEN xInvariantOK:=FALSE; END_IF;
        END_IF;
    END_FOR;
    IF (aLoc[i]>=1) AND (aLoc[i]<=4) AND (iSelect<>1) THEN xInvariantOK:=FALSE; END_IF;
    IF ((aLoc[i]=0) OR (aLoc[i]=5) OR (aLoc[i]=6)) AND (iSelect<>0) THEN xInvariantOK:=FALSE; END_IF;
END_FOR;
IF NOT xInvariantOK THEN xTrip:=TRUE; xRun:=FALSE; iAlarm:=206; END_IF;
IF iOutput=6 THEN xRun:=FALSE; END_IF;
