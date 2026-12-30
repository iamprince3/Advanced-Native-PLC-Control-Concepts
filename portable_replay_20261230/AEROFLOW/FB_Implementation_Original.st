xStartEdge := xStart AND NOT xStartPrev;
xStartPrev := xStart;
xResetEdge := xReset AND NOT xResetPrev;
xResetPrev := xReset;
IF NOT xSensorValid OR NOT ((rSensorA >= 0.0) AND (rSensorA <= 12.0) AND (rSensorB >= 0.0) AND (rSensorB <= 100.0)) OR NOT xGuardOK OR (rSensorB < 15.0) OR (rSensorB > 98.0) THEN xFault := TRUE; END_IF;
IF xFault THEN
    iState := 0; iTicks := 0;
    IF xResetEdge AND NOT xStart AND xGuardOK AND xSensorValid
       AND (rSensorA >= 0.0) AND (rSensorA <= 12.0)
       AND (rSensorB >= 0.0) AND (rSensorB <= 100.0)
       AND NOT ((rSensorB < 15.0) OR (rSensorB > 98.0)) THEN xFault := FALSE; END_IF;
ELSIF xStop THEN iState := 0; iTicks := 0;
ELSIF (iState = 0) OR (iState = 90) THEN
    IF xStartEdge AND xProcessReady THEN iState := 10; iTicks := 0; END_IF;
ELSE
    IF iTicks < 1000000 THEN iTicks := iTicks + 1; END_IF;
    CASE iState OF
       10: (* Monitor basin *)
          IF (rSensorA <= 2.0) AND (iTicks >= 10) THEN iState := 20; iTicks := 0;
          END_IF;
       20: (* Primary aeration *)
          IF (rSensorA <= 1.0) AND (iTicks >= 20) THEN iState := 30; iTicks := 0;
          ELSIF (rSensorA >= 4.0) AND (iTicks >= 20) THEN iState := 10; iTicks := 0;
          END_IF;
       30: (* Assist aeration *)
          IF (rSensorA >= 3.0) AND (iTicks >= 20) THEN iState := 40; iTicks := 0;
          ELSIF iTicks >= 180 THEN xFault := TRUE; iState := 0; iTicks := 0;
          END_IF;
       40: (* Recovery hold *)
          IF (rSensorA >= 4.0) AND (iTicks >= 20) THEN iState := 10; iTicks := 0;
          ELSIF (rSensorA <= 1.0) AND (iTicks >= 10) THEN iState := 30; iTicks := 0;
          ELSIF iTicks >= 180 THEN xFault := TRUE; iState := 0; iTicks := 0;
          END_IF;
       ELSE xFault := TRUE; iState := 0; iTicks := 0;
    END_CASE;
END_IF;
xOutput1 := FALSE; xOutput2 := FALSE; rDemandPct := 0.0;
IF NOT xFault AND xGuardOK AND NOT xStop THEN
    CASE iState OF
      10: xOutput1 := FALSE; xOutput2 := FALSE; rDemandPct := 0.0;
      20: xOutput1 := TRUE; xOutput2 := FALSE; rDemandPct := 65.0;
      30: xOutput1 := TRUE; xOutput2 := TRUE; rDemandPct := 90.0;
      40: xOutput1 := TRUE; xOutput2 := FALSE; rDemandPct := 45.0;
    END_CASE;
END_IF;
xComplete := (iState = 90);
