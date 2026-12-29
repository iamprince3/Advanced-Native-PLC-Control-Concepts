# CHARGEGRID - EV fleet depot virtual supervisory charging allocation

Prince Kumar | December 2026

**Stage: source verified in isolated native virtual CODESYS; no physical or industrial deployment claims.**

## Engineering problem

- EV depots need to share limited site headroom among several connected vehicles. This virtual supervisor allocates only to valid, connected sessions and reduces commanded power in response to changing headroom and target SOC.

## Model

- Headroom = max(0, site limit − base load) in kW. Charging cap 22 kW/port; integer kW round-robin with rotating tie.
- Delivered power is further capped to reach target SOC 80% in one virtual minute. Capacities 50,60,65,70 kWh.
- SOC change = 100 × P/(60×capacity); energy change = P/60 kWh; ideal efficiency model.

## Boundaries

- Supervisory virtual model only, no electrical protection, charger protocol, real contactor commands, hardware, safety interlock certification, power-electronics dynamics, thermal battery model or field connections.

## Architecture

- Native graphical Ladder control FB, bounded ST virtual process FB, isolated native test FB and PLC_PRG. No external PLC runtime.
- Nominal cyclic task 100 ms; accelerated model time. HMI, trace and alarm configuration are plans only.

## Ladder networks

- 1. xRun: Start rising edge, fail-stop priority
- 2. xAlarmLatch: Persistent diagnostic alarm, active fault survives reset
- 3. xEnable1: Port 1 virtual session authorization
- 4. xEnable2: Port 2 virtual session authorization
- 5. xEnable3: Port 3 virtual session authorization
- 6. xEnable4: Port 4 virtual session authorization

## Native alarm/trace plan

- Alarms: xAlarm, xSiteOverBase, NOT xLimitOK, NOT xBalanceOK
- Trace: PLC_PRG.system.rSOC1, PLC_PRG.system.rSOC2, PLC_PRG.system.rPowerTotalKW, PLC_PRG.system.iAvailableKW, PLC_PRG.system.rEnergyKWh, PLC_PRG.system.rBalanceErrorKWh
- Configure native Alarm Management/Trace, nominal 100 ms sampling; capture a real native trace after simulation. Acknowledge is separate from model reset. Not built or executed.

## Evidence

- Official PLCopen 2.01 XSD passed. 6 actual graphical LD coils; 43 XML connection checks; 296 exhaustive per-rung Boolean comparisons.
- 50 typed HMI bindings checked for overlap and fit; 25,002 independent Python model/invariant assertions passed, 0 failed.
- 11 native harness cases scripted; 0 executed (NOT RUN). Native HMI, compile, and runtime still pending.

## Independent metrics

- reference max energy residual kwh: 8.9928065e-15
- 20 kw split kw per port: 5

## Native bring-up

- Create a new isolated CODESYS project, choose Simulation only. No physical device mapping or fieldbus.
- Import source/CODESYS_Import_Candidate.xml via Project > Import PLCopenXML. It has 2.00 compatibility namespace; canonical XML validated against official 2.01 XSD. Preserve importer errors if any.
- Configure PLC_PRG at 100 ms task, build and record genuine compiler results. Create native visualization from typed_layout_plan.json; tap and toggle use native properties, no duplicate invert action.
- Configure native Alarm Management and Trace. Login Simulation, Run, pulse xReset then xStart. Pulse xResetTests then xRunTests and inspect xDone, iPassed, iFailed. Capture genuine HMI, Ladder, trace, compiler and test screenshots. Stop and logout.
- Export actual native .project/.projectarchive. Until this is done native tests remain NOT RUN.

## Reference reproduction

- Run python verification/reference_model.py from extracted project; Python validates model, not native PLC.

## References

- PLCopen downloads: https://www.plcopen.org/downloads/
- CODESYS Development System official Import PLCopenXML documentation: https://content.helpme-codesys.com/en/CODESYS%20Development%20System/_cds_cmd_import_plcopenxml.html

## 29 Dec 2026 native verification update
The exact source was imported and built in CODESYS V3.5 SP22 Patch5: zero errors and warnings. Isolated virtual simulator RUN assertions: 11/11 passed; STOP and logout confirmed. HMI GUI, physical I/O, hardware and industrial deployment remain unverified. Earlier source-candidate statements below and native acceptance plan retain their historical pre-run scope.
