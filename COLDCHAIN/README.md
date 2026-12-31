# COLDCHAIN - Cold-chain refrigeration and defrost supervision

Prince Kumar | December 2026

**Stage: independently verified source/reference model; scoped native virtual CODESYS result reported in the 29 Dec 2026 addendum (see evidence limitations below). No physical or industrial deployment claims.**

## Engineering problem

- Perishable stock experiences variable heat load, door openings, evaporator frost and compressor faults. The controller must keep a bounded virtual cold store responsive without competing cooling and defrost commands.

## Model

- Each 1 s virtual step: T_mid = T_air + 0.004(T_ambient−T_air); T_next = T_mid + door*0.016(T_ambient−T_mid) − fan*0.15*N_compressors + heater*0.10.
- T_product += 0.008(T_air−T_product). Model outputs limited −10..45 °C; not a calibrated refrigerant model.
- Energy increment = P/3600 kWh. Simulated compressor 3kW each, fan 0.15kW each, defrost 5kW.

## Boundaries

- Thermal coefficients and defrost durations are teaching parameters. No refrigerant pressure, field tuning, certified protection or actual food-safety compliance. 100ms PLC task nominal, 1s model step = 10× accelerated time. Reset of model does not represent physical equipment reset.

## Architecture

- Native graphical Ladder control FB, bounded ST virtual process FB, isolated native test FB and PLC_PRG. No external PLC runtime.
- Nominal cyclic task 100 ms; accelerated model time. HMI, trace and alarm configuration are plans only.

## Ladder networks

- 1. xRun: Start rising edge, fail-stop priority
- 2. xAlarmLatch: Persistent diagnostic alarm, active fault survives reset
- 3. xCompressor1: Lead/lag compressor 1, dwell and defrost inhibit
- 4. xCompressor2: Lead/lag compressor 2, dwell and defrost inhibit
- 5. xHeater: Defrost heat simulation, mutual exclusion
- 6. xFan1: Zone 1 virtual evaporator demand with cooling available
- 7. xFan2: Zone 2 virtual evaporator demand with cooling available
- 8. xFan3: Zone 3 virtual evaporator demand with cooling available

## Native alarm/trace plan

- Alarms: xAlarm, xHighTemp
- Trace: PLC_PRG.system.rAir1, PLC_PRG.system.rAir2, PLC_PRG.system.rAir3, PLC_PRG.system.rProduct1, PLC_PRG.system.rPowerKW, PLC_PRG.system.rFrostPct
- Configure native Alarm Management/Trace, nominal 100 ms sampling; capture a real native trace after simulation. Acknowledge is separate from model reset. Not built or executed.

## Evidence

- Official PLCopen 2.01 XSD passed. 8 actual graphical LD coils; 63 XML connection checks; 232 exhaustive per-rung Boolean comparisons.
- 44 typed HMI bindings checked for overlap and fit; 8,004 independent Python model/invariant assertions passed, 0 failed.
- 12 native harness cases scripted. The original source-stage plan marked them NOT RUN; see the later 29 Dec reported native outcome below. Native HMI remains unverified.

## Independent metrics

- initial air c: 8
- air after 17s continuous two compressors c: 4.2455857
- product after 17s c: 5.9934474
- defrost frost after 8s pct: 0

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
The dated verification addendum reports that the exact source was imported and built in CODESYS V3.5 SP22 Patch5 with zero errors and warnings, and 12/12 scripted isolated virtual RUN assertions passed followed by STOP and logout. The original compiler/runtime log bytes are not included in this public source edition and could not be independently reverified during the current documentation audit. The original source-candidate evidence and acceptance plan above are historical pre-run records; the independent reference-model and XML checks are separate from the reported native outcome. HMI GUI, trace, physical I/O, hardware and industrial deployment remain unverified.
