xStartEdge := xStart AND NOT xStartPrev;
xStartPrev := xStart;
xResetEdge := xReset AND NOT xResetPrev;
xResetPrev := xReset;
IF NOT xSensorValid OR NOT ((rSensorA >= 0.0) AND (rSensorA <= 85.0) AND (rSensorB >= 0.0) AND (rSensorB <= 100.0)) OR NOT xGuardOK OR (rSensorA > 65.0) OR (rSensorB < 45.0) THEN xFault := TRUE; END_IF;
IF xFault THEN
    iState := 0; iTicks := 0;
    IF xResetEdge AND NOT xStart AND xGuardOK AND xSensorValid
       AND (rSensorA >= 0.0) AND (rSensorA <= 85.0)
       AND (rSensorB >= 0.0) AND (rSensorB <= 100.0)
       AND NOT ((rSensorA > 65.0) OR (rSensorB < 45.0)) THEN xFault := FALSE; END_IF;
ELSIF xStop THEN iState := 0; iTicks := 0;
ELSIF (iState = 0) OR (iState = 90) THEN
    IF xStartEdge AND xProcessReady THEN iState := 10; iTicks := 0; END_IF;
ELSE
    IF iTicks < 1000000 THEN iTicks := iTicks + 1; END_IF;
    CASE iState OF
       10: (* Precondition *)
          IF (rSensorA >= 35.0) AND (rSensorA <= 55.0) AND (rSensorB >= 60.0) AND (iTicks >= 20) THEN iState := 20; iTicks := 0;
          ELSIF iTicks >= 160 THEN xFault := TRUE; iState := 0; iTicks := 0;
          END_IF;
       20: (* Ramp rectifier *)
          IF (rSensorA <= 58.0) AND (iTicks >= 20) THEN iState := 30; iTicks := 0;
          ELSIF iTicks >= 160 THEN xFault := TRUE; iState := 0; iTicks := 0;
          END_IF;
       30: (* Plating dwell *)
          IF (rSensorA <= 58.0) AND (iTicks >= 60) THEN iState := 40; iTicks := 0;
          ELSIF iTicks >= 160 THEN xFault := TRUE; iState := 0; iTicks := 0;
          END_IF;
       40: (* Cool and isolate *)
          IF (rSensorA <= 42.0) AND (iTicks >= 20) THEN iState := 90; iTicks := 0;
          ELSIF iTicks >= 160 THEN xFault := TRUE; iState := 0; iTicks := 0;
          END_IF;
       ELSE xFault := TRUE; iState := 0; iTicks := 0;
    END_CASE;
END_IF;
xOutput1 := FALSE; xOutput2 := FALSE; rDemandPct := 0.0;
IF NOT xFault AND xGuardOK AND NOT xStop THEN
    CASE iState OF
      10: xOutput1 := TRUE; xOutput2 := FALSE; rDemandPct := 0.0;
      20: xOutput1 := TRUE; xOutput2 := TRUE; rDemandPct := 30.0;
      30: xOutput1 := TRUE; xOutput2 := TRUE; rDemandPct := 70.0;
      40: xOutput1 := TRUE; xOutput2 := FALSE; rDemandPct := 0.0;
    END_CASE;
END_IF;
xComplete := (iState = 90);
