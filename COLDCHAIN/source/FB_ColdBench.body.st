IF xResetTests THEN
    xDone:=FALSE; iPassed:=0; iFailed:=0; xAllPass:=FALSE;
    dut(xStart:=FALSE, xStop:=FALSE, xReset:=TRUE, xAuto:=TRUE, xDoor1:=FALSE, xDoor2:=FALSE, xDoor3:=FALSE, xFaultC1:=FALSE, xFaultC2:=FALSE, xSensorFault1:=FALSE, xSensorFault2:=FALSE, xSensorFault3:=FALSE, xDefrostRequest:=FALSE, rAmbient:=26.0);
ELSIF xRunTests AND NOT xDone THEN
    iPassed:=0; iFailed:=0;
    (* 1. Reset yields stopped compressors and heater *)
    dut(xStart:=FALSE, xStop:=FALSE, xReset:=TRUE, xAuto:=TRUE, xDoor1:=FALSE, xDoor2:=FALSE, xDoor3:=FALSE, xFaultC1:=FALSE, xFaultC2:=FALSE, xSensorFault1:=FALSE, xSensorFault2:=FALSE, xSensorFault3:=FALSE, xDefrostRequest:=FALSE, rAmbient:=26.0);
    dut(xStart:=FALSE, xStop:=FALSE, xReset:=FALSE, xAuto:=TRUE, xDoor1:=FALSE, xDoor2:=FALSE, xDoor3:=FALSE, xFaultC1:=FALSE, xFaultC2:=FALSE, xSensorFault1:=FALSE, xSensorFault2:=FALSE, xSensorFault3:=FALSE, xDefrostRequest:=FALSE, rAmbient:=26.0);
    IF NOT dut.xRun AND NOT dut.xCompressor1 AND NOT dut.xCompressor2 AND NOT dut.xHeater THEN iPassed:=iPassed+1; ELSE iFailed:=iFailed+1; END_IF;
    (* 2. Start on warm zones stages both compressors *)
    dut(xStart:=FALSE, xStop:=FALSE, xReset:=TRUE, xAuto:=TRUE, xDoor1:=FALSE, xDoor2:=FALSE, xDoor3:=FALSE, xFaultC1:=FALSE, xFaultC2:=FALSE, xSensorFault1:=FALSE, xSensorFault2:=FALSE, xSensorFault3:=FALSE, xDefrostRequest:=FALSE, rAmbient:=26.0);
    dut(xStart:=TRUE, xStop:=FALSE, xReset:=FALSE, xAuto:=TRUE, xDoor1:=FALSE, xDoor2:=FALSE, xDoor3:=FALSE, xFaultC1:=FALSE, xFaultC2:=FALSE, xSensorFault1:=FALSE, xSensorFault2:=FALSE, xSensorFault3:=FALSE, xDefrostRequest:=FALSE, rAmbient:=26.0);
    IF dut.xRun AND dut.xCompressor1 AND dut.xCompressor2 AND dut.xFan1 AND dut.xFan2 AND dut.xFan3 THEN iPassed:=iPassed+1; ELSE iFailed:=iFailed+1; END_IF;
    (* 3. Dual stop and start resolved to Stop *)
    dut(xStart:=FALSE, xStop:=FALSE, xReset:=TRUE, xAuto:=TRUE, xDoor1:=FALSE, xDoor2:=FALSE, xDoor3:=FALSE, xFaultC1:=FALSE, xFaultC2:=FALSE, xSensorFault1:=FALSE, xSensorFault2:=FALSE, xSensorFault3:=FALSE, xDefrostRequest:=FALSE, rAmbient:=26.0);
    dut(xStart:=TRUE, xStop:=TRUE, xReset:=FALSE, xAuto:=TRUE, xDoor1:=FALSE, xDoor2:=FALSE, xDoor3:=FALSE, xFaultC1:=FALSE, xFaultC2:=FALSE, xSensorFault1:=FALSE, xSensorFault2:=FALSE, xSensorFault3:=FALSE, xDefrostRequest:=FALSE, rAmbient:=26.0);
    IF NOT dut.xRun AND NOT dut.xCompressor1 THEN iPassed:=iPassed+1; ELSE iFailed:=iFailed+1; END_IF;
    (* 4. Compressor 1 fault leaves healthy lag and alarm *)
    dut(xStart:=FALSE, xStop:=FALSE, xReset:=TRUE, xAuto:=TRUE, xDoor1:=FALSE, xDoor2:=FALSE, xDoor3:=FALSE, xFaultC1:=FALSE, xFaultC2:=FALSE, xSensorFault1:=FALSE, xSensorFault2:=FALSE, xSensorFault3:=FALSE, xDefrostRequest:=FALSE, rAmbient:=26.0);
    dut(xStart:=TRUE, xStop:=FALSE, xReset:=FALSE, xAuto:=TRUE, xDoor1:=FALSE, xDoor2:=FALSE, xDoor3:=FALSE, xFaultC1:=TRUE, xFaultC2:=FALSE, xSensorFault1:=FALSE, xSensorFault2:=FALSE, xSensorFault3:=FALSE, xDefrostRequest:=FALSE, rAmbient:=26.0);
    IF NOT dut.xCompressor1 AND dut.xCompressor2 AND dut.xAlarm THEN iPassed:=iPassed+1; ELSE iFailed:=iFailed+1; END_IF;
    (* 5. Sensor invalid fails stopped *)
    dut(xStart:=FALSE, xStop:=FALSE, xReset:=TRUE, xAuto:=TRUE, xDoor1:=FALSE, xDoor2:=FALSE, xDoor3:=FALSE, xFaultC1:=FALSE, xFaultC2:=FALSE, xSensorFault1:=FALSE, xSensorFault2:=FALSE, xSensorFault3:=FALSE, xDefrostRequest:=FALSE, rAmbient:=26.0);
    dut(xStart:=TRUE, xStop:=FALSE, xReset:=FALSE, xAuto:=TRUE, xDoor1:=FALSE, xDoor2:=FALSE, xDoor3:=FALSE, xFaultC1:=FALSE, xFaultC2:=FALSE, xSensorFault1:=FALSE, xSensorFault2:=FALSE, xSensorFault3:=FALSE, xDefrostRequest:=FALSE, rAmbient:=26.0);
    dut(xStart:=FALSE, xStop:=FALSE, xReset:=FALSE, xAuto:=TRUE, xDoor1:=FALSE, xDoor2:=FALSE, xDoor3:=FALSE, xFaultC1:=FALSE, xFaultC2:=FALSE, xSensorFault1:=FALSE, xSensorFault2:=TRUE, xSensorFault3:=FALSE, xDefrostRequest:=FALSE, rAmbient:=26.0);
    IF NOT dut.xRun AND NOT dut.xCompressor1 AND NOT dut.xCompressor2 AND dut.xAlarm THEN iPassed:=iPassed+1; ELSE iFailed:=iFailed+1; END_IF;
    (* 6. Manual defrost excludes compressors and fan *)
    dut(xStart:=FALSE, xStop:=FALSE, xReset:=TRUE, xAuto:=TRUE, xDoor1:=FALSE, xDoor2:=FALSE, xDoor3:=FALSE, xFaultC1:=FALSE, xFaultC2:=FALSE, xSensorFault1:=FALSE, xSensorFault2:=FALSE, xSensorFault3:=FALSE, xDefrostRequest:=FALSE, rAmbient:=26.0);
    dut(xStart:=TRUE, xStop:=FALSE, xReset:=FALSE, xAuto:=TRUE, xDoor1:=FALSE, xDoor2:=FALSE, xDoor3:=FALSE, xFaultC1:=FALSE, xFaultC2:=FALSE, xSensorFault1:=FALSE, xSensorFault2:=FALSE, xSensorFault3:=FALSE, xDefrostRequest:=FALSE, rAmbient:=26.0);
    dut(xStart:=FALSE, xStop:=FALSE, xReset:=FALSE, xAuto:=TRUE, xDoor1:=FALSE, xDoor2:=FALSE, xDoor3:=FALSE, xFaultC1:=FALSE, xFaultC2:=FALSE, xSensorFault1:=FALSE, xSensorFault2:=FALSE, xSensorFault3:=FALSE, xDefrostRequest:=TRUE, rAmbient:=26.0);
    IF dut.xHeater AND NOT dut.xCompressor1 AND NOT dut.xCompressor2 AND NOT dut.xFan1 THEN iPassed:=iPassed+1; ELSE iFailed:=iFailed+1; END_IF;
    (* 7. Defrost ends after eight virtual seconds *)
    dut(xStart:=FALSE, xStop:=FALSE, xReset:=TRUE, xAuto:=TRUE, xDoor1:=FALSE, xDoor2:=FALSE, xDoor3:=FALSE, xFaultC1:=FALSE, xFaultC2:=FALSE, xSensorFault1:=FALSE, xSensorFault2:=FALSE, xSensorFault3:=FALSE, xDefrostRequest:=FALSE, rAmbient:=26.0);
    dut(xStart:=TRUE, xStop:=FALSE, xReset:=FALSE, xAuto:=TRUE, xDoor1:=FALSE, xDoor2:=FALSE, xDoor3:=FALSE, xFaultC1:=FALSE, xFaultC2:=FALSE, xSensorFault1:=FALSE, xSensorFault2:=FALSE, xSensorFault3:=FALSE, xDefrostRequest:=FALSE, rAmbient:=26.0);
    dut(xStart:=FALSE, xStop:=FALSE, xReset:=FALSE, xAuto:=TRUE, xDoor1:=FALSE, xDoor2:=FALSE, xDoor3:=FALSE, xFaultC1:=FALSE, xFaultC2:=FALSE, xSensorFault1:=FALSE, xSensorFault2:=FALSE, xSensorFault3:=FALSE, xDefrostRequest:=TRUE, rAmbient:=26.0);
    FOR j:=1 TO 8 DO
        dut(xStart:=FALSE, xStop:=FALSE, xReset:=FALSE, xAuto:=TRUE, xDoor1:=FALSE, xDoor2:=FALSE, xDoor3:=FALSE, xFaultC1:=FALSE, xFaultC2:=FALSE, xSensorFault1:=FALSE, xSensorFault2:=FALSE, xSensorFault3:=FALSE, xDefrostRequest:=FALSE, rAmbient:=26.0);
    END_FOR;
    IF NOT dut.xHeater AND (dut.iState=10) AND (dut.rFrostPct<=0.01) THEN iPassed:=iPassed+1; ELSE iFailed:=iFailed+1; END_IF;
    (* 8. No actuator after Stop *)
    dut(xStart:=FALSE, xStop:=FALSE, xReset:=TRUE, xAuto:=TRUE, xDoor1:=FALSE, xDoor2:=FALSE, xDoor3:=FALSE, xFaultC1:=FALSE, xFaultC2:=FALSE, xSensorFault1:=FALSE, xSensorFault2:=FALSE, xSensorFault3:=FALSE, xDefrostRequest:=FALSE, rAmbient:=26.0);
    dut(xStart:=TRUE, xStop:=FALSE, xReset:=FALSE, xAuto:=TRUE, xDoor1:=FALSE, xDoor2:=FALSE, xDoor3:=FALSE, xFaultC1:=FALSE, xFaultC2:=FALSE, xSensorFault1:=FALSE, xSensorFault2:=FALSE, xSensorFault3:=FALSE, xDefrostRequest:=FALSE, rAmbient:=26.0);
    dut(xStart:=FALSE, xStop:=TRUE, xReset:=FALSE, xAuto:=TRUE, xDoor1:=FALSE, xDoor2:=FALSE, xDoor3:=FALSE, xFaultC1:=FALSE, xFaultC2:=FALSE, xSensorFault1:=FALSE, xSensorFault2:=FALSE, xSensorFault3:=FALSE, xDefrostRequest:=FALSE, rAmbient:=26.0);
    IF NOT dut.xRun AND NOT dut.xCompressor1 AND NOT dut.xCompressor2 AND NOT dut.xHeater THEN iPassed:=iPassed+1; ELSE iFailed:=iFailed+1; END_IF;
    (* 9. Cold chain air response, product lag and energy positive *)
    dut(xStart:=FALSE, xStop:=FALSE, xReset:=TRUE, xAuto:=TRUE, xDoor1:=FALSE, xDoor2:=FALSE, xDoor3:=FALSE, xFaultC1:=FALSE, xFaultC2:=FALSE, xSensorFault1:=FALSE, xSensorFault2:=FALSE, xSensorFault3:=FALSE, xDefrostRequest:=FALSE, rAmbient:=26.0);
    dut(xStart:=TRUE, xStop:=FALSE, xReset:=FALSE, xAuto:=TRUE, xDoor1:=FALSE, xDoor2:=FALSE, xDoor3:=FALSE, xFaultC1:=FALSE, xFaultC2:=FALSE, xSensorFault1:=FALSE, xSensorFault2:=FALSE, xSensorFault3:=FALSE, xDefrostRequest:=FALSE, rAmbient:=26.0);
    FOR j:=1 TO 16 DO
        dut(xStart:=FALSE, xStop:=FALSE, xReset:=FALSE, xAuto:=TRUE, xDoor1:=FALSE, xDoor2:=FALSE, xDoor3:=FALSE, xFaultC1:=FALSE, xFaultC2:=FALSE, xSensorFault1:=FALSE, xSensorFault2:=FALSE, xSensorFault3:=FALSE, xDefrostRequest:=FALSE, rAmbient:=26.0);
    END_FOR;
    IF (dut.rAir1<8.0) AND (dut.rProduct1>5.0) AND (dut.rEnergyKWh>0.0) THEN iPassed:=iPassed+1; ELSE iFailed:=iFailed+1; END_IF;
    (* 10. Active fault cannot be cleared by reset *)
    dut(xStart:=FALSE, xStop:=FALSE, xReset:=TRUE, xAuto:=TRUE, xDoor1:=FALSE, xDoor2:=FALSE, xDoor3:=FALSE, xFaultC1:=FALSE, xFaultC2:=FALSE, xSensorFault1:=FALSE, xSensorFault2:=FALSE, xSensorFault3:=FALSE, xDefrostRequest:=FALSE, rAmbient:=26.0);
    dut(xStart:=TRUE, xStop:=FALSE, xReset:=FALSE, xAuto:=TRUE, xDoor1:=FALSE, xDoor2:=FALSE, xDoor3:=FALSE, xFaultC1:=TRUE, xFaultC2:=FALSE, xSensorFault1:=FALSE, xSensorFault2:=FALSE, xSensorFault3:=FALSE, xDefrostRequest:=FALSE, rAmbient:=26.0);
    dut(xStart:=FALSE, xStop:=FALSE, xReset:=TRUE, xAuto:=TRUE, xDoor1:=FALSE, xDoor2:=FALSE, xDoor3:=FALSE, xFaultC1:=TRUE, xFaultC2:=FALSE, xSensorFault1:=FALSE, xSensorFault2:=FALSE, xSensorFault3:=FALSE, xDefrostRequest:=FALSE, rAmbient:=26.0);
    IF dut.xAlarm AND NOT dut.xRun THEN iPassed:=iPassed+1; ELSE iFailed:=iFailed+1; END_IF;
    (* 11. Cleared fault plus reset removes alarm *)
    dut(xStart:=FALSE, xStop:=FALSE, xReset:=TRUE, xAuto:=TRUE, xDoor1:=FALSE, xDoor2:=FALSE, xDoor3:=FALSE, xFaultC1:=FALSE, xFaultC2:=FALSE, xSensorFault1:=FALSE, xSensorFault2:=FALSE, xSensorFault3:=FALSE, xDefrostRequest:=FALSE, rAmbient:=26.0);
    dut(xStart:=TRUE, xStop:=FALSE, xReset:=FALSE, xAuto:=TRUE, xDoor1:=FALSE, xDoor2:=FALSE, xDoor3:=FALSE, xFaultC1:=TRUE, xFaultC2:=FALSE, xSensorFault1:=FALSE, xSensorFault2:=FALSE, xSensorFault3:=FALSE, xDefrostRequest:=FALSE, rAmbient:=26.0);
    dut(xStart:=FALSE, xStop:=FALSE, xReset:=TRUE, xAuto:=TRUE, xDoor1:=FALSE, xDoor2:=FALSE, xDoor3:=FALSE, xFaultC1:=FALSE, xFaultC2:=FALSE, xSensorFault1:=FALSE, xSensorFault2:=FALSE, xSensorFault3:=FALSE, xDefrostRequest:=FALSE, rAmbient:=26.0);
    IF NOT dut.xAlarm AND NOT dut.xRun THEN iPassed:=iPassed+1; ELSE iFailed:=iFailed+1; END_IF;
    (* 12. Compressor minimum-off dwell after stop *)
    dut(xStart:=FALSE, xStop:=FALSE, xReset:=TRUE, xAuto:=TRUE, xDoor1:=FALSE, xDoor2:=FALSE, xDoor3:=FALSE, xFaultC1:=FALSE, xFaultC2:=FALSE, xSensorFault1:=FALSE, xSensorFault2:=FALSE, xSensorFault3:=FALSE, xDefrostRequest:=FALSE, rAmbient:=26.0);
    dut(xStart:=TRUE, xStop:=FALSE, xReset:=FALSE, xAuto:=TRUE, xDoor1:=FALSE, xDoor2:=FALSE, xDoor3:=FALSE, xFaultC1:=FALSE, xFaultC2:=FALSE, xSensorFault1:=FALSE, xSensorFault2:=FALSE, xSensorFault3:=FALSE, xDefrostRequest:=FALSE, rAmbient:=26.0);
    dut(xStart:=FALSE, xStop:=TRUE, xReset:=FALSE, xAuto:=TRUE, xDoor1:=FALSE, xDoor2:=FALSE, xDoor3:=FALSE, xFaultC1:=FALSE, xFaultC2:=FALSE, xSensorFault1:=FALSE, xSensorFault2:=FALSE, xSensorFault3:=FALSE, xDefrostRequest:=FALSE, rAmbient:=26.0);
    dut(xStart:=TRUE, xStop:=FALSE, xReset:=FALSE, xAuto:=TRUE, xDoor1:=FALSE, xDoor2:=FALSE, xDoor3:=FALSE, xFaultC1:=FALSE, xFaultC2:=FALSE, xSensorFault1:=FALSE, xSensorFault2:=FALSE, xSensorFault3:=FALSE, xDefrostRequest:=FALSE, rAmbient:=26.0);
    IF dut.xRun AND NOT dut.xCompressor1 AND NOT dut.xCompressor2 THEN iPassed:=iPassed+1; ELSE iFailed:=iFailed+1; END_IF;
    xDone:=TRUE; xAllPass:=(iPassed=12) AND (iFailed=0);
END_IF;
