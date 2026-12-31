# CLEANFLOW - Automated media filtration, backwash and quality recovery

Prince Kumar | December 2026

**Stage: independently verified source/reference model; scoped native virtual CODESYS result reported in the 29 Dec 2026 addendum (see evidence limitations below). No physical or industrial deployment claims.**

## Engineering problem

- Industrial media filters progressively foul; differential pressure rises and off-quality filtrate must not enter the clean-water tank. Backwash needs sufficient reserve, an isolated reject path and completion of rinse before service returns.

## Model

- Synthetic head loss = 0.15 + 0.70*fouling bar; effluent = raw NTU*(0.04+0.30*fouling). A 0.30 NTU threshold is a model quality setpoint, not regulatory compliance.
- Reserve requirement 260 L; 8 x 20 L backwash + 6 x 10 L rinse = 220 L with margin. Consumer draw pauses during wash/rinse.
- Tank balance residual = L_next − (L_previous − delivered + makeup + accepted product − backwash − rinse). Model step 1 s.

## Boundaries

- Single virtual media vessel; filtration chemistry, disinfection, real turbidity calibration, pressure transients and pump hydraulics omitted. No potable-water compliance or physical treatment plant claim. No hardware/fieldbus or safety certification.

## Architecture

- Native graphical Ladder control FB, bounded ST virtual process FB, isolated native test FB and PLC_PRG. No external PLC runtime.
- Nominal cyclic task 100 ms; accelerated model time. HMI, trace and alarm configuration are plans only.

## Ladder networks

- 1. xRun: Start rising edge, fail-stop priority
- 2. xAlarmLatch: Persistent diagnostic alarm, active fault survives reset
- 3. xFeedPump: Virtual service pump and inlet
- 4. xProductValve: Only acceptable water can enter clean tank
- 5. xRejectValve: Reject off-quality or full-tank filtration to waste
- 6. xBackwashValve: Reserve-only reverse wash
- 7. xRinseValve: Postwash rinse exclusively to waste
- 8. xWasteValve: Waste header follows active path

## Native alarm/trace plan

- Alarms: xAlarm, xLowReserve, NOT xQualityOK
- Trace: PLC_PRG.system.rTankL, PLC_PRG.system.rFouling, PLC_PRG.system.rDPBar, PLC_PRG.system.rEffluentNTU, PLC_PRG.system.rProductLps, PLC_PRG.system.rWasteLps
- Configure native Alarm Management/Trace, nominal 100 ms sampling; capture a real native trace after simulation. Acknowledge is separate from model reset. Not built or executed.

## Evidence

- Official PLCopen 2.01 XSD passed. 8 actual graphical LD coils; 44 XML connection checks; 132 exhaustive per-rung Boolean comparisons.
- 42 typed HMI bindings checked for overlap and fit; 12,503 independent Python model/invariant assertions passed, 0 failed.
- 11 native harness cases scripted. The original source-stage plan marked them NOT RUN; see the later 29 Dec reported native outcome below. Native HMI remains unverified.

## Independent metrics

- synthetic wash plus rinse l: 220
- final tank l: 780
- final fouling: 0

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
The dated verification addendum reports that the exact source was imported and built in CODESYS V3.5 SP22 Patch5 with zero errors and warnings, and 11/11 scripted isolated virtual RUN assertions passed followed by STOP and logout. The original compiler/runtime log bytes are not included in this public source edition and could not be independently reverified during the current documentation audit. The original source-candidate evidence and acceptance plan above are historical pre-run records; the independent reference-model and XML checks are separate from the reported native outcome. HMI GUI, trace, physical I/O, hardware and industrial deployment remain unverified.
