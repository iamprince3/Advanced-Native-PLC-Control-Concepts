FUNCTION_BLOCK FB_ColdLD
VAR_INPUT
    xAuto : BOOL;
    xCooling1 : BOOL;
    xCooling2 : BOOL;
    xDefrost : BOOL;
    xDemand1 : BOOL;
    xDemand2 : BOOL;
    xDemand3 : BOOL;
    xFaultAny : BOOL;
    xFaultC1 : BOOL;
    xFaultC2 : BOOL;
    xReset : BOOL;
    xStartPulse : BOOL;
    xStop : BOOL;
    xTrip : BOOL;
END_VAR
VAR_OUTPUT
    xRun : BOOL;
    xAlarmLatch : BOOL;
    xCompressor1 : BOOL;
    xCompressor2 : BOOL;
    xHeater : BOOL;
    xFan1 : BOOL;
    xFan2 : BOOL;
    xFan3 : BOOL;
END_VAR
