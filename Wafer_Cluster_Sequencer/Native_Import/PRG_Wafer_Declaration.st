PROGRAM PRG_Wafer
VAR
  xStart, xStop, xReset, xEStopSim, xPressureFault1, xPressureFault2, xProcFault1, xProcFault2, xRobotFault : BOOL;
  xStartEdge,xResetEdge,xStartOld,xResetOld,xRun,xTrip,xPermit : BOOL;
  xVacOK : ARRAY[1..2] OF BOOL;
  aLoc : ARRAY[1..6] OF INT;
  aSlot : ARRAY[1..4] OF INT; (* wafer ID or zero *)
  aProcessed : ARRAY[1..6] OF BOOL;
  aTicks : ARRAY[1..4] OF INT;
  xBusy : BOOL;
  iSrc,iDst,iWafer,i,iJ,iSelect,iPending,iOutput,iRobot,iPick,iPlace : INT;
  iAlarm : INT;
  xInvariantOK,xVacMatched,xMoveValid : BOOL;
  udiTick : UDINT;
    fbPermit : FB_Wafer_Permit;
END_VAR
