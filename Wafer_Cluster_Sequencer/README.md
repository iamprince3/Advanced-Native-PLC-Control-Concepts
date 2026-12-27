# Semiconductor Wafer Cluster Tool Sequencer

Prince Kumar | Sandip University, Nashik | v1.0

**Isolated software simulation only. No hardware, no certified protection.**

## Executive summary

Coordinate six abstract wafer tokens through two virtual load locks and two process chambers without double ownership or inconsistent transfer.

A deterministic ST state machine with a Ladder permissive, exclusive transfer token and per-scan conservation checks. Pressure matching and process dwell are boolean/time abstractions, not recipes.

## Native verification

Compile clean: True; actual assertions 22/22, failed 0, exception False. Fresh archive restoration has not been verified; no archive is included in the public source edition.

## Requirements

CODESYS V3.5 SP22 Patch 5; MainTask 100 ms; isolated built-in simulation mode only; no IP or fieldbus mapping.

## State flow

```mermaid

flowchart LR

  S0["Pending source (0)"]

  S1["Ready load lock (1/2)"]

  S0 --> S1

  S2["Exclusive transfer (6)"]

  S1 --> S2

  S3["Process chamber (3/4)"]

  S2 --> S3

  S4["Return lock (1/2)"]

  S3 --> S4

  S5["Completed (5)"]

  S4 --> S5

```

## Control philosophy

- START is edge accepted under Ladder permission; STOP or trip disables progression, retaining material ownership.

- Two load locks model matching state from virtual fault flags; readiness requires 20 scans. Source input is admitted when both locks are empty.

- Process chambers accumulate up to 50 scans only while wafer occupies a slot and the relevant fault flag is clear.

- Scheduler prioritizes unload of processed tokens, dispatch of ready raw wafer to empty healthy chamber, completed lock-to-output transfer, then source input.

- A transfer reserves exactly one source/destination candidate; pick/place require 10 scans each and recheck destination/source match before commit. Per-scan conservation verifies every wafer ID agrees with location, token and slot ownership.

- When all six IDs reach output, run ends. RESET clears accepted fault, stops run and preserves bookkeeping. No physical chamber operation.

## Engineering calculations

- Dwell = scan count * 0.1 s; modeled load-lock dwell=20 scans=2 s; process dwell=50 scans=5 s; pick/place each=10 scans=1 s.

- Material accounting: 6 = number pending + number in slots + robot-held wafer + number completed. Each token has one location; no slot contains duplicate ownership.

- iOutput = count(aLoc[i] = 5); iPending = count(aLoc[i] = 0); both are actual PLC arithmetic.

## Restore

Public source edition: create a fresh CODESYS project with a compatible simulated device; import `Verification/Native_Core_Roundtrip.plcopen.xml`, configure a 100 ms MainTask and the correct project program, use the included variable and Ladder registers and HMI binding plan to reproduce the concept. A fresh public-source import/restore has not been independently executed. Never use these examples with physical equipment or map any physical I/O. Only select built-in Simulation, compile, login/start the simulation, exercise virtual fixtures, stop/logout. The original native project is retained privately.

## Limitations

No physical wafer handling, pressure setpoints, chemical process, contamination control, factory equipment, actual robot axes or production scheduling certification. Six abstract wafer tokens only; two process chambers, not six.

## Verification files

See the actual native CODESYS editor/runtime screenshots below and the source/test evidence in Verification/. All displayed values are virtual.

## Evidence and known UI limitations

The native HMI uses default red fill for TRUE indications. Native screenshots show six abstract completed wafer tokens and virtual E-stop code 201. It has two process chambers and two load locks, not six chambers. Native Alarm Manager history, Trace acquisition and WebVisu parity were not independently verified. No video is included. No physical equipment was connected.

- [Technical report PDF](Documentation/Wafer_Cluster_Sequencer_Technical_Report_SOP.pdf)
- [Editable Word report](Documentation/Wafer_Cluster_Sequencer_Technical_Report_SOP.docx)
- [Native PLCopen core round-trip export](Verification/Native_Core_Roundtrip.plcopen.xml)
- [Exact compiler evidence excerpt](Verification/Compiler_Evidence_Excerpts.md)
- [Original runtime assertions](Verification/Native_Functional_04.json)
- [Actual samples](Verification/Native_Samples_04.jsonl)
- [SHA-256 manifest](SHA256SUMS.txt)

### Actual native CODESYS captures

![01 Ladder Actual](Screenshots/01_Ladder_Actual.png)

![02 ST Editor Actual](Screenshots/02_ST_Editor_Actual.png)

![03 HMI Main Online](Screenshots/03_HMI_Main_Online.png)

![04 HMI Completed 6 Online](Screenshots/04_HMI_Completed_6_Online.png)

![05 HMI Alarm Online](Screenshots/05_HMI_Alarm_Online.png)


## Editable engineering evidence presentation

- [Download PPTX](Documentation/Wafer_Cluster_Sequencer_Engineering_Evidence_Presentation.pptx) — actual native screenshots, historical verified checks and known software-only limitations.

## Professional portfolio documents

- [Professional report (9-page PDF)](Documentation/Professional/Wafer_Cluster_Sequencer_Professional_Report.pdf)
- [Professional presentation (10-slide PPTX)](Documentation/Professional/Wafer_Cluster_Sequencer_Professional_Presentation.pptx)

The concise edition uses genuine native screenshots, engineering calculations and historical virtual-simulation tests. Original commissioning SOPs and test records are unchanged.
