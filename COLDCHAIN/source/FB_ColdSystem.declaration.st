FUNCTION_BLOCK FB_ColdSystem
VAR_INPUT
    xStart : BOOL;
    xStop : BOOL;
    xReset : BOOL;
    xAuto : BOOL := TRUE;
    xDoor1 : BOOL;
    xDoor2 : BOOL;
    xDoor3 : BOOL;
    xFaultC1 : BOOL;
    xFaultC2 : BOOL;
    xSensorFault1 : BOOL;
    xSensorFault2 : BOOL;
    xSensorFault3 : BOOL;
    xDefrostRequest : BOOL;
    rAmbient : REAL := 26.0;
END_VAR
VAR_OUTPUT
    rAir1 : REAL;
    rAir2 : REAL;
    rAir3 : REAL;
    rProduct1 : REAL;
    rProduct2 : REAL;
    rProduct3 : REAL;
    rFrostPct : REAL;
    rEnergyKWh : REAL;
    rPowerKW : REAL;
    iState : DINT;
    iDemandCount : DINT;
    iLead : DINT;
    iDefrostSeconds : DINT;
    iRunSeconds1 : DINT;
    iRunSeconds2 : DINT;
    xRun : BOOL;
    xAlarm : BOOL;
    xCompressor1 : BOOL;
    xCompressor2 : BOOL;
    xHeater : BOOL;
    xFan1 : BOOL;
    xFan2 : BOOL;
    xFan3 : BOOL;
    xHighTemp : BOOL;
END_VAR
VAR
    control : FB_ColdLD;
    xInitialized : BOOL;
    xPrevDefrost : BOOL;
    xDefrostPulse : BOOL;
    xPrevStart : BOOL;
    xStartPulse : BOOL;
    xTrip : BOOL;
    xFaultAny : BOOL;
    xDemand1 : BOOL;
    xDemand2 : BOOL;
    xDemand3 : BOOL;
    xCooling1 : BOOL;
    xCooling2 : BOOL;
    xDefrost : BOOL;
    xWasC1 : BOOL;
    xWasC2 : BOOL;
    iOff1 : INT;
    iOff2 : INT;
    rA : REAL;
    rCooling : REAL;
END_VAR
