PROGRAM PRG_Yard
VAR
  xStart,xStop,xReset,xEStopSim,xZoneIntrusion,xFault1,xFault2 : BOOL;
  xStartOld,xResetOld,xStartEdge,xResetEdge,xRun,xTrip : BOOL;
  aCraneState : ARRAY[1..2] OF INT;
  aContainer : ARRAY[1..2] OF INT;
  aCompleted : ARRAY[1..2] OF INT;
  aJobDone : ARRAY[1..8] OF BOOL;
  aCell : ARRAY[1..2] OF INT;
  aTicks : ARRAY[1..2] OF INT;
  aRequest,aFault : ARRAY[1..2] OF BOOL;
  iOwner,iLastOwner,i,j,iNext,iTotal,iQueue,iHeld : INT;
  iAlarm : INT;
  xInvariantOK,xZoneShared,xGlobalPermit : BOOL;
  udiActiveScans : UDINT;
  rModelHours,rThroughput : REAL;
    fbPermit : FB_Yard_Permit;
END_VAR
