# Electrified Container Yard Coordination - Virtual Resource Scheduler

Prince Kumar | Sandip University, Nashik | v1.0

**Isolated software simulation only. No hardware, no certified protection.**

## Executive summary

Coordinate eight abstract container jobs and two virtual crane agents while maintaining mutually exclusive occupancy of a shared resource.

Deterministic PLC scheduler uses an ownership token, fair selection among simultaneous requests, disjoint job assignment, invariant auditing and virtual fault freeze. It is not physical crane motion or collision protection.

## Native verification

Compile clean: True; actual assertions 18/18, failed 0, exception False. Fresh archive restoration has not been verified; no archive is included in the public source edition.

## Requirements

CODESYS V3.5 SP22 Patch 5; MainTask 100 ms; isolated built-in simulation mode only; no IP or fieldbus mapping.

## State flow

```mermaid

flowchart LR

  S0["Idle 0"]

  S1["Staged approach 10"]

  S0 --> S1

  S2["Wait/grant 20"]

  S1 --> S2

  S3["Shared token 30"]

  S2 --> S3

  S4["Delivery 40"]

  S3 --> S4

  S5["Return 50"]

  S4 --> S5

```

## Control philosophy

- START edge accepted under virtual Ladder interlock. STOP or simulated global fault freezes model progress.

- Crane1 owns fixed job IDs 1-4; Crane2 owns 5-8. A staged approach runs for ten scans.

- Agent waits for exclusive crossing grant; token arbitration chooses opposite previous owner when both nonfaulted request. Single active entry requires iOwner equal to agent ID.

- Abstract shared-cell dwell is 15 scans. Owner releases only after exiting; a faulted agent in the shared cell retains its token, preventing a conflicting grant.

- Delivery takes 10 scans and each unique job is committed once. Return outside the abstract shared resource takes 10 scans. Completion of all eight jobs stops run.

- Per-scan invariant checks single shared occupancy, token agreement, and queued+held+done=8. Clearing simulated global trip requires RESET then new START.

## Engineering calculations

- Dwell = scan count * 0.1 s; approach 1 s; shared dwell 1.5 s; delivery 1 s; return 1 s in the abstract model.

- 8 = iQueue + iHeld + iTotal; iTotal = count(aJobDone[j]) and also equals sum(aCompleted[i]).

- rModelHours = active_scans*0.1/3600; rThroughput=iTotal/rModelHours when positive. This is modeled token throughput, not port rate.

## Restore

Public source edition: create a fresh CODESYS project with a compatible simulated device; import `Verification/Native_Core_Roundtrip.plcopen.xml`, configure a 100 ms MainTask and the correct project program, use the included variable and Ladder registers and HMI binding plan to reproduce the concept. A fresh public-source import/restore has not been independently executed. Never use these examples with physical equipment or map any physical I/O. Only select built-in Simulation, compile, login/start the simulation, exercise virtual fixtures, stop/logout. The original native project is retained privately.

## Limitations

Discrete resource-allocation demonstrator only. No physical crane positioning, hoist drive, braking, real motion, actual energy coordination or anti-collision safety function.

## Verification files

See the actual native CODESYS editor/runtime screenshots below and the source/test evidence in Verification/. All displayed values are virtual.

## Evidence and known UI limitations

The native HMI uses default red fill for TRUE indications. The actual completion screenshot shows eight modeled jobs completed. An alarm-window screenshot was not obtained. No physical crane motion or collision safety is validated. Native Alarm Manager history, Trace acquisition and WebVisu parity were not independently verified. No video is included. No physical equipment was connected.

- [Technical report PDF](Documentation/Container_Yard_Coordination_Technical_Report_SOP.pdf)
- [Editable Word report](Documentation/Container_Yard_Coordination_Technical_Report_SOP.docx)
- [Native PLCopen core round-trip export](Verification/Native_Core_Roundtrip.plcopen.xml)
- [Exact compiler evidence excerpt](Verification/Compiler_Evidence_Excerpts.md)
- [Original runtime assertions](Verification/Native_Functional_04.json)
- [Actual samples](Verification/Native_Samples_04.jsonl)
- [SHA-256 manifest](SHA256SUMS.txt)

### Actual native CODESYS captures

![01 Ladder Actual](Screenshots/01_Ladder_Actual.png)

![02 ST Editor Actual](Screenshots/02_ST_Editor_Actual.png)

![04 HMI Completed 8 Online](Screenshots/04_HMI_Completed_8_Online.png)


## Editable engineering evidence presentation

- [Download PPTX](Documentation/Container_Yard_Coordination_Engineering_Evidence_Presentation.pptx) — actual native screenshots, historical verified checks and known software-only limitations.

## Professional portfolio documents

- [Professional report (9-page PDF)](Documentation/Professional/Container_Yard_Coordination_Professional_Report.pdf)
- [Professional presentation (10-slide PPTX)](Documentation/Professional/Container_Yard_Coordination_Professional_Presentation.pptx)

The concise edition uses genuine native screenshots, engineering calculations and historical virtual-simulation tests. Original commissioning SOPs and test records are unchanged.
