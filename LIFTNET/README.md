# LIFTNET - Virtual elevator-group destination scheduling

Prince Kumar | December 2026

**Stage: independently verified source/reference model; scoped native virtual CODESYS result reported in the 29 Dec 2026 addendum (see evidence limitations below). No physical or industrial deployment claims.**

## Engineering problem

- Shared elevator dispatch must coordinate concurrent destination calls while preserving job identity and allowing virtual equipment faults and obstructions to delay service.

## Model

- FIFO queue of eight pending calls; two active jobs maximum. Assign queue head to nearest available car using |floor−origin|; rotating equal-distance tie.
- Abstract states: 0 idle, 1 reach pickup, 2 pickup dwell (2 s), 3 reach destination, 4 destination dwell (2 s). One floor per model second.
- Accepted = completed + pending + active; rejected jobs separate.

## Boundaries

- Discrete queue/motion visualization only. Not real elevator software, safety logic, braking, doors, emergency evacuation, certified interlocks or fieldbus. No physical I/O.

## Architecture

- Native graphical Ladder control FB, bounded ST virtual process FB, isolated native test FB and PLC_PRG. No external PLC runtime.
- Nominal cyclic task 100 ms; accelerated model time. HMI, trace and alarm configuration are plans only.

## Ladder networks

- 1. xRun: Start rising edge, fail-stop priority
- 2. xAlarmLatch: Persistent diagnostic alarm, active fault survives reset
- 3. xUp1: Car 1 virtual UP permissive
- 4. xDown1: Car 1 virtual DOWN permissive
- 5. xDoor1: Car 1 door-phase output only
- 6. xUp2: Car 2 virtual UP permissive
- 7. xDown2: Car 2 virtual DOWN permissive
- 8. xDoor2: Car 2 door-phase output only

## Native alarm/trace plan

- Alarms: xAlarm, NOT xQueueInvariant
- Trace: PLC_PRG.system.iFloor1, PLC_PRG.system.iFloor2, PLC_PRG.system.iPhase1, PLC_PRG.system.iPhase2, PLC_PRG.system.iQueueCount, PLC_PRG.system.iCompleted
- Configure native Alarm Management/Trace, nominal 100 ms sampling; capture a real native trace after simulation. Acknowledge is separate from model reset. Not built or executed.

## Evidence

- Official PLCopen 2.01 XSD passed. 8 actual graphical LD coils; 53 XML connection checks; 296 exhaustive per-rung Boolean comparisons.
- 35 typed HMI bindings checked for overlap and fit; 120,101 independent Python model/invariant assertions passed, 0 failed.
- 10 native harness cases scripted. The original source-stage plan marked them NOT RUN; see the later 29 Dec reported native outcome below. Native HMI remains unverified.

## Independent metrics

- reference trials: 100
- accepted: 5290
- completed after drain: 5290
- rejected: 6116

## Native bring-up

- Create a new isolated CODESYS project, choose Simulation only. No physical device mapping or fieldbus.
- Import source/CODESYS_Import_Candidate.xml via Project > Import PLCopenXML. It has 2.00 compatibility namespace; canonical XML validated against official 2.01 XSD. Preserve importer errors if any.
- Configure PLC_PRG at 100 ms task, build and record genuine compiler results. Create native visualization from typed_layout_plan.json; tap and toggle use native properties, no duplicate invert action.
- Configure native Alarm Management and Trace. Login Simulation, Run, pulse xReset then xStart. Pulse xResetTests then xRunTests and inspect xDone, iPassed, iFailed. Capture genuine HMI, Ladder, trace, compiler and test screenshots. Stop and logout.
- Export actual native .project/.projectarchive. This is the original pre-run procedure for reproduction; see the subsequent dated reported outcome below.

## Reference reproduction

- Run python verification/reference_model.py from extracted project; Python validates model, not native PLC.

## References

- PLCopen downloads: https://www.plcopen.org/downloads/
- CODESYS Development System official Import PLCopenXML documentation: https://content.helpme-codesys.com/en/CODESYS%20Development%20System/_cds_cmd_import_plcopenxml.html

## 29 Dec 2026 native verification update
The dated verification addendum reports that the exact source was imported and built in CODESYS V3.5 SP22 Patch5 with zero errors and warnings, and 10/10 scripted isolated virtual RUN assertions passed followed by STOP and logout. The original compiler/runtime log bytes are not included in this public source edition and could not be independently reverified during the current documentation audit. The original source-candidate evidence and acceptance plan above are historical pre-run records; the independent reference-model and XML checks are separate from the reported native outcome. HMI GUI, trace, physical I/O, hardware and industrial deployment remain unverified.
