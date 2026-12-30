xStartEdge := xStart AND NOT xStartPrev;
xStartPrev := xStart;
xResetEdge := xReset AND NOT xResetPrev;
xResetPrev := xReset;
IF NOT xSensorValid OR NOT ((rSensorA >= 0.0) AND (rSensorA <= 180.0) AND (rSensorB >= 0.0) AND (rSensorB <= 120.0)) OR NOT xGuardOK OR (rSensorA > 140.0) THEN xFault := TRUE; END_IF;
IF xFault THEN
    iState := 0; iTicks := 0;
    IF xResetEdge AND NOT xStart AND xGuardOK AND xSensorValid
       AND (rSensorA >= 0.0) AND (rSensorA <= 180.0)
       AND (rSensorB >= 0.0) AND (rSensorB <= 120.0)
       AND NOT ((rSensorA > 140.0)) THEN xFault := FALSE; END_IF;
ELSIF xStop THEN iState := 0; iTicks := 0;
ELSIF (iState = 0) OR (iState = 90) THEN
    IF xStartEdge AND xProcessReady THEN iState := 10; iTicks := 0; END_IF;
ELSE
    IF iTicks < 1000000 THEN iTicks := iTicks + 1; END_IF;
    CASE iState OF
       10: (* Tension take-up *)
          IF (rSensorA >= 25.0) AND (rSensorB <= 15.0) AND (iTicks >= 15) THEN iState := 20; iTicks := 0;
          ELSIF iTicks >= 200 THEN xFault := TRUE; iState := 0; iTicks := 0;
          END_IF;
       20: (* Low speed run *)
          IF (rSensorA >= 45.0) AND (rSensorA <= 85.0) AND (rSensorB >= 25.0) AND (iTicks >= 15) THEN iState := 30; iTicks := 0;
          ELSIF iTicks >= 200 THEN xFault := TRUE; iState := 0; iTicks := 0;
          END_IF;
       30: (* Production run *)
          IF (rSensorB >= 65.0) AND (rSensorA >= 45.0) AND (rSensorA <= 90.0) AND (iTicks >= 50) THEN iState := 40; iTicks := 0;
          ELSIF iTicks >= 200 THEN xFault := TRUE; iState := 0; iTicks := 0;
          END_IF;
       40: (* Controlled wind-down *)
          IF (rSensorB <= 5.0) AND (iTicks >= 15) THEN iState := 90; iTicks := 0;
          ELSIF iTicks >= 200 THEN xFault := TRUE; iState := 0; iTicks := 0;
          END_IF;
       ELSE xFault := TRUE; iState := 0; iTicks := 0;
    END_CASE;
END_IF;
xOutput1 := FALSE; xOutput2 := FALSE; rDemandPct := 0.0;
IF NOT xFault AND xGuardOK AND NOT xStop THEN
    CASE iState OF
      10: xOutput1 := TRUE; xOutput2 := TRUE; rDemandPct := 15.0;
      20: xOutput1 := TRUE; xOutput2 := TRUE; rDemandPct := 35.0;
      30: xOutput1 := TRUE; xOutput2 := TRUE; rDemandPct := 75.0;
      40: xOutput1 := TRUE; xOutput2 := TRUE; rDemandPct := 10.0;
    END_CASE;
END_IF;
xComplete := (iState = 90);
