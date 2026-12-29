FUNCTION_BLOCK FB_CleanLD
VAR_INPUT
    xFaultAny : BOOL;
    xQualityOK : BOOL;
    xReservePerStep : BOOL;
    xReset : BOOL;
    xRinsing : BOOL;
    xService : BOOL;
    xStartPulse : BOOL;
    xStop : BOOL;
    xTankRoom : BOOL;
    xTrip : BOOL;
    xWashing : BOOL;
END_VAR
VAR_OUTPUT
    xRun : BOOL;
    xAlarmLatch : BOOL;
    xFeedPump : BOOL;
    xProductValve : BOOL;
    xRejectValve : BOOL;
    xBackwashValve : BOOL;
    xRinseValve : BOOL;
    xWasteValve : BOOL;
END_VAR
