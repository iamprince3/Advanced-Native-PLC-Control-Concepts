FUNCTION_BLOCK FB_CleanSystem
VAR_INPUT
    xStart : BOOL;
    xStop : BOOL;
    xReset : BOOL;
    xWashRequest : BOOL;
    xPumpFault : BOOL;
    xQualitySensorFault : BOOL;
    rRawNTU : REAL := 5.0;
    rInitialReserveL : REAL := 1000.0;
    rDemandLps : REAL := 2.0;
    rMakeupLps : REAL := 0.0;
END_VAR
VAR_OUTPUT
    rTankL : REAL;
    rFouling : REAL;
    rDPBar : REAL;
    rEffluentNTU : REAL;
    rFilteredLps : REAL;
    rProductLps : REAL;
    rWasteLps : REAL;
    rDeliveredLps : REAL;
    rMakeupAppliedLps : REAL;
    rBalanceErrorL : REAL;
    rProductTotalL : REAL;
    rRejectTotalL : REAL;
    rWashTotalL : REAL;
    iState : DINT;
    iStep : DINT;
    iWashCycles : DINT;
    xRun : BOOL;
    xAlarm : BOOL;
    xQualityOK : BOOL;
    xLowReserve : BOOL;
    xFeedPump : BOOL;
    xProductValve : BOOL;
    xRejectValve : BOOL;
    xBackwashValve : BOOL;
    xRinseValve : BOOL;
    xWasteValve : BOOL;
END_VAR
VAR
    control : FB_CleanLD;
    xPrevStart : BOOL;
    xStartPulse : BOOL;
    xPrevWash : BOOL;
    xWashPulse : BOOL;
    xTrip : BOOL;
    xFaultAny : BOOL;
    xService : BOOL;
    xWashing : BOOL;
    xRinsing : BOOL;
    xReservePerStep : BOOL;
    xTankRoom : BOOL;
    xInitialized : BOOL;
    rBefore : REAL;
    rRaw : REAL;
    rOut : REAL;
    rWashOut : REAL;
    rRinseOut : REAL;
END_VAR
