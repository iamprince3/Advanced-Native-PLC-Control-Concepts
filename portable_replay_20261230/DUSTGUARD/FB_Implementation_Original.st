xStartEdge := xStart AND NOT xStartPrev;
xStartPrev := xStart;
xResetEdge := xReset AND NOT xResetPrev;
xResetPrev := xReset;
IF NOT xSensorValid OR NOT ((rSensorA >= 0.0) AND (rSensorA <= 3000.0) AND (rSensorB >= 0.0) AND (rSensorB <= 100.0)) OR NOT xGuardOK OR (rSensorA > 2500.0) THEN xFault := TRUE; END_IF;
IF xFault THEN
    iState := 0; iTicks := 0;
    IF xResetEdge AND NOT xStart AND xGuardOK AND xSensorValid
       AND (rSensorA >= 0.0) AND (rSensorA <= 3000.0)
       AND (rSensorB >= 0.0) AND (rSensorB <= 100.0)
       AND NOT ((rSensorA > 2500.0)) THEN xFault := FALSE; END_IF;
ELSIF xStop THEN iState := 0; iTicks := 0;
ELSIF (iState = 0) OR (iState = 90) THEN
    IF xStartEdge AND xProcessReady THEN iState := 10; iTicks := 0; END_IF;
ELSE
    IF iTicks < 1000000 THEN iTicks := iTicks + 1; END_IF;
    CASE iState OF
       10: (* Fan spin-up *)
          IF (rSensorB >= 60.0) AND (iTicks >= 20) THEN iState := 20; iTicks := 0;
          ELSIF iTicks >= 160 THEN xFault := TRUE; iState := 0; iTicks := 0;
          END_IF;
       20: (* Extraction *)
          IF (rSensorA >= 1300.0) AND (iTicks >= 20) THEN iState := 30; iTicks := 0;
          END_IF;
       30: (* Cleaning pulse *)
          IF (iTicks >= 3) THEN iState := 40; iTicks := 0;
          ELSIF iTicks >= 160 THEN xFault := TRUE; iState := 0; iTicks := 0;
          END_IF;
       40: (* Pressure recovery *)
          IF (rSensorA <= 900.0) AND (iTicks >= 15) THEN iState := 20; iTicks := 0;
          ELSIF iTicks >= 160 THEN xFault := TRUE; iState := 0; iTicks := 0;
          END_IF;
       ELSE xFault := TRUE; iState := 0; iTicks := 0;
    END_CASE;
END_IF;
xOutput1 := FALSE; xOutput2 := FALSE; rDemandPct := 0.0;
IF NOT xFault AND xGuardOK AND NOT xStop THEN
    CASE iState OF
      10: xOutput1 := TRUE; xOutput2 := FALSE; rDemandPct := 50.0;
      20: xOutput1 := TRUE; xOutput2 := FALSE; rDemandPct := 75.0;
      30: xOutput1 := TRUE; xOutput2 := TRUE; rDemandPct := 60.0;
      40: xOutput1 := TRUE; xOutput2 := FALSE; rDemandPct := 65.0;
    END_CASE;
END_IF;
xComplete := (iState = 90);
