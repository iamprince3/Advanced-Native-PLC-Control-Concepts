# Resilient Data-Centre CDU Thermal Management

Prince Kumar | Sandip University, Nashik | v1.0

**Isolated software simulation only. No hardware, no certified protection.**

## Executive summary

Maintain modeled coolant heat removal and detect pump availability failures while preserving a deterministic virtual control sequence.

Two virtual pump channels alternate lead, prove flow, fail over, add a lag stage on sustained demand and latch model-specific alarms. PLC computes a simplified thermal and energy ledger; the HMI binds directly to IEC variables.

## Native verification

Compile clean: True; actual assertions 22/22, failed 0, exception False. Fresh archive restoration has not been verified; no archive is included in the public source edition.

## Requirements

CODESYS V3.5 SP22 Patch 5; MainTask 100 ms; isolated built-in simulation mode only; no IP or fieldbus mapping.

## State flow

```mermaid

flowchart LR

  S0["Idle 0"]

  S1["Proof 10"]

  S0 --> S1

  S2["Run 20"]

  S1 --> S2

  S3["Failover proof 30"]

  S2 --> S3

  S4["Trip 90"]

  S3 --> S4

  S5["Clear cause + RESET returns to idle"]

  S4 --> S5

```

## Control philosophy

- START edge is accepted only when Ladder permission is true and STOP/RESET are inactive. Lead selection alternates except unavailable channels.

- The selected pump command raises a virtual target flow; proof requires at least 5 m3/h, with timeout logic in the state machine.

- Running speed is constrained to 35-100% using a conditional-integration PI-like model. High speed above 85% for 3 seconds stages the lag pump; low speed below 50% for 8 seconds removes it.

- A failed lead switches to the other channel, remains in proof until measured virtual flow is proven, and records recovery. Both unavailable channels or a modeled trip condition halt commands.

- STOP returns to idle. A trip latches. Clearing the modeled cause and pressing RESET is not a restart; a new deliberate START is required.

## Engineering calculations

- F_next = F + 0.1*(F_target-F)/0.8; F_target=18*n/100 m3/h per commanded available pump.

- Q_removed = LIMIT(0,1000*F_total/3600*4.18*max(0,T-T_supply),220) kW.

- T_next = T + 0.1*(Q_load-Q_removed-1.5*(T-T_supply))/800 C.

- n = LIMIT(35,60+12*(T-T_target)+I,100) %; I_next is bounded to [-60,40] with conditional integration.

- P_pump = sum(8*(n/100)^3) kW over commanded pumps; P_facility=P_IT+P_pump+5 kW.

- E_next=E+P*0.1/3600 kWh; same-window facility/IT ratio=E_facility/E_IT when E_IT>0. Not measured PUE.

## Restore

Public source edition: create a fresh CODESYS project with a compatible simulated device; import `Verification/Native_Core_Roundtrip.plcopen.xml`, configure a 100 ms MainTask and the correct project program, use the included variable and Ladder registers and HMI binding plan to reproduce the concept. A fresh public-source import/restore has not been independently executed. Never use these examples with physical equipment or map any physical I/O. Only select built-in Simulation, compile, login/start the simulation, exercise virtual fixtures, stop/logout. The original native project is retained privately.

## Limitations

Illustrative mathematical model, not validated against equipment or field measurements. No actual coolant pressure, physical valves, hydraulic balancing, hardware mapping, or certified protection. Native alarm display is not historical Alarm Manager.

## Verification files

See the actual native CODESYS editor/runtime screenshots below and the source/test evidence in Verification/. All displayed values are virtual.

## Evidence and known UI limitations

The native HMI uses default red fill for TRUE indications. Main screen speed value appears blank and virtual fault inputs need further UI interaction testing. The alarm diagnostics screenshot shows virtual E-stop code 101. Native Alarm Manager history, Trace acquisition and WebVisu parity were not independently verified. No video is included. No physical equipment was connected.

- [Technical report PDF](Documentation/CDU_Thermal_Control_Technical_Report_SOP.pdf)
- [Editable Word report](Documentation/CDU_Thermal_Control_Technical_Report_SOP.docx)
- [Native PLCopen core round-trip export](Verification/Native_Core_Roundtrip.plcopen.xml)
- [Exact compiler evidence excerpt](Verification/Compiler_Evidence_Excerpts.md)
- [Original runtime assertions](Verification/Native_Functional_02.json)
- [Actual samples](Verification/Native_Samples_02.jsonl)
- [SHA-256 manifest](SHA256SUMS.txt)

### Actual native CODESYS captures

![01 Ladder Actual](Screenshots/01_Ladder_Actual.png)

![02 ST Editor Actual](Screenshots/02_ST_Editor_Actual.png)

![03 HMI Main Online](Screenshots/03_HMI_Main_Online.png)

![04 HMI Alarm Online](Screenshots/04_HMI_Alarm_Online.png)


## Editable engineering evidence presentation

- [Download PPTX](Documentation/CDU_Thermal_Control_Engineering_Evidence_Presentation.pptx) — actual native screenshots, historical verified checks and known software-only limitations.

## Professional portfolio documents

- [Professional report (9-page PDF)](Documentation/Professional/CDU_Thermal_Control_Professional_Report.pdf)
- [Professional presentation (10-slide PPTX)](Documentation/Professional/CDU_Thermal_Control_Professional_Presentation.pptx)

The concise edition uses genuine native screenshots, engineering calculations and historical virtual-simulation tests. Original commissioning SOPs and test records are unchanged.
