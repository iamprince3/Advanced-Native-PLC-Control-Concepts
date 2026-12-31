# Substation Fault Detection and Feeder Isolation

**Educational simulation only**. Target CODESYS Control Win V3 x64 3.5.22.50. Native import, compile, runtime, HMI and hardware NOT RUN.

Two independent logical feeder objects. Earth-fault and overcurrent inputs are fictional Boolean conditions, not real overcurrent settings. A local fault removes only its own virtual close command; healthy other feeder can stay enabled. Shared bus/telemetry failure stops both.

Simulated feedback is sampled from the previous scan command and injected Sim_Weld/Sim_FailClose. On a trip, command opens immediately; modeled feedback may be one scan behind. Isolation is never asserted while feedback is closed. Reset must be healthy/open and close released; no automatic reclosure on fault clear or bus recovery.

## Source and use
- Import CODESYS_LD_Import_Candidate.xml into a new empty CODESYS simulation project. If rejected, use PLCopen_LD_v201.xml or reconstruct from Network_Index.csv. Do not overwrite an existing PLC_PRG. Inspect rung order and ensure all tags are unaddressed simulation variables. A blank virtual project can use one cyclic task; actual target task setup/import validation remains pending.
- Tags_and_HMI.csv and HMI_Widget_Plan.csv document bindings; HMI_Layout_Plan.svg is a static design, not an actual CODESYS GUI screenshot.
- Do not deploy to hardware. No I/O address, live electrical settings, wiring, physical protection validation or synchronization is supplied.
- All values are Boolean fictional model states. Each scan executes coils in Network_Index order; prior-state and feedback semantics shown above.

## Evidence
```json
{
  "networks": 25,
  "directed_scenarios": 5,
  "directed_scans": 22,
  "random_scans": 3000,
  "exhaustive_combinations": 0,
  "reference_assertions": 42337,
  "candidate_variable_equivalences": 123902,
  "xml_schema": "PASS - PLCopen 2.01 XSD",
  "native_codesys": "NOT RUN",
  "result": "PASS"
}
```
Actual_Reference_Test_Log.csv records every directed and seeded randomized step, and for the microgrid every exhaustive combination after start. The full counts above come from executable build_and_verify.py; rerun to reproduce.
Native CODESYS = NOT RUN.
