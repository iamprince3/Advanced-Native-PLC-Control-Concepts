(* Reject corrupt fixture owner/token indices before committing any job. *)
xInvariantOK:=TRUE;
IF (iOwner<0) OR (iOwner>2) THEN xInvariantOK:=FALSE; END_IF;
FOR i:=1 TO 2 DO
    IF (aContainer[i]<0) OR (aContainer[i]>8) THEN xInvariantOK:=FALSE; END_IF;
END_FOR;
IF NOT xInvariantOK THEN xTrip:=TRUE; xRun:=FALSE; iAlarm:=304; RETURN; END_IF;
xStartEdge:=xStart AND NOT xStartOld;
xResetEdge:=xReset AND NOT xResetOld;
xStartOld:=xStart; xResetOld:=xReset;
aFault[1]:=xFault1; aFault[2]:=xFault2;
fbPermit(xStart := xStart, xStop := xStop, xReset := xReset, xEStop := xEStopSim, xZoneIntrusion := xZoneIntrusion);
xGlobalPermit := fbPermit.xPermit;
IF NOT xGlobalPermit THEN
    xTrip:=TRUE;
    IF xEStopSim THEN iAlarm:=301; ELSE iAlarm:=302; END_IF;
END_IF;
IF xTrip AND xResetEdge AND fbPermit.xResetAllowed THEN
    xTrip:=FALSE; iAlarm:=0; xRun:=FALSE;
END_IF;
IF xStop OR xTrip THEN xRun:=FALSE;
ELSIF xStartEdge AND fbPermit.xStartAllowed THEN xRun:=TRUE; END_IF;
IF xRun THEN
    udiActiveScans:=udiActiveScans+1;
    (* One job per crane, statically disjoint bays 1-4 and 5-8. *)
    FOR i:=1 TO 2 DO
        IF NOT aFault[i] THEN
            CASE aCraneState[i] OF
            0:
                IF aCompleted[i]<4 THEN
                    iNext:=(i-1)*4+aCompleted[i]+1;
                    aContainer[i]:=iNext; aCraneState[i]:=10; aTicks[i]:=0;
                END_IF;
            10: (* staged approach, no shared occupancy yet *)
                aTicks[i]:=aTicks[i]+1;
                IF aTicks[i]>=10 THEN aCraneState[i]:=20; aTicks[i]:=0; END_IF;
            20: (* waits for shared resource; no state movement until grant *)
                aRequest[i]:=TRUE;
                IF iOwner=i THEN
                    aRequest[i]:=FALSE; aCell[i]:=1; aCraneState[i]:=30; aTicks[i]:=0;
                END_IF;
            30: (* one abstract shared cell occupied *)
                aTicks[i]:=aTicks[i]+1;
                IF aTicks[i]>=15 THEN
                    aCell[i]:=2; aCraneState[i]:=40; aTicks[i]:=0;
                    iLastOwner:=i; iOwner:=0;
                END_IF;
            40: (* bay-side isolated delivery *)
                aTicks[i]:=aTicks[i]+1;
                IF aTicks[i]>=10 THEN
                    IF aContainer[i]>=1 AND aContainer[i]<=8 THEN
                        IF NOT aJobDone[aContainer[i]] THEN
                            aJobDone[aContainer[i]]:=TRUE;
                            aCompleted[i]:=aCompleted[i]+1;
                            aContainer[i]:=0; aCraneState[i]:=50; aTicks[i]:=0;
                        ELSE xTrip:=TRUE; iAlarm:=303; END_IF;
                    ELSE xTrip:=TRUE; iAlarm:=303; END_IF;
                END_IF;
            50: (* returns outside shared cell, abstract separate lane *)
                aTicks[i]:=aTicks[i]+1;
                IF aTicks[i]>=10 THEN aCraneState[i]:=0; aCell[i]:=0; END_IF;
            ELSE aCraneState[i]:=0;
            END_CASE;
        END_IF;
    END_FOR;
    (* Never release a token while faulted in the shared zone. Fair dispatch. *)
    IF (iOwner=0) AND NOT xTrip THEN
        IF aRequest[1] AND NOT aFault[1] AND aRequest[2] AND NOT aFault[2] THEN
            IF iLastOwner=1 THEN iOwner:=2; ELSE iOwner:=1; END_IF;
        ELSIF aRequest[1] AND NOT aFault[1] THEN iOwner:=1;
        ELSIF aRequest[2] AND NOT aFault[2] THEN iOwner:=2;
        END_IF;
    END_IF;
END_IF;
xZoneShared:=(aCell[1]=1) OR (aCell[2]=1);
xInvariantOK:=TRUE;
IF (aCell[1]=1) AND (aCell[2]=1) THEN xInvariantOK:=FALSE; END_IF;
FOR i:=1 TO 2 DO
    IF (aCell[i]=1) AND (iOwner<>i) THEN xInvariantOK:=FALSE; END_IF;
END_FOR;
iTotal:=0; iHeld:=0;
FOR j:=1 TO 8 DO IF aJobDone[j] THEN iTotal:=iTotal+1; END_IF; END_FOR;
FOR i:=1 TO 2 DO IF aContainer[i]<>0 THEN iHeld:=iHeld+1; END_IF; END_FOR;
iQueue:=8-iTotal-iHeld;
IF (iQueue<0) OR (iTotal<>aCompleted[1]+aCompleted[2]) THEN xInvariantOK:=FALSE; END_IF;
IF NOT xInvariantOK THEN xTrip:=TRUE; xRun:=FALSE; iAlarm:=304; END_IF;
IF (xFault1 OR xFault2) AND NOT xTrip THEN iAlarm:=305;
ELSIF NOT xTrip THEN iAlarm:=0; END_IF;
IF iTotal=8 THEN xRun:=FALSE; END_IF;
rModelHours:=UDINT_TO_REAL(udiActiveScans)*0.1/3600.0;
IF rModelHours>0.0 THEN rThroughput:=INT_TO_REAL(iTotal)/rModelHours;
ELSE rThroughput:=0.0; END_IF;
