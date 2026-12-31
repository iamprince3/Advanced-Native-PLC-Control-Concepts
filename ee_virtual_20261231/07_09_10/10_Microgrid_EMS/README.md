# SCADA-Style Smart Microgrid Energy Management

**Educational simulation only**. Target CODESYS Control Win V3 x64 3.5.22.50. Native import, compile, runtime, HMI and hardware NOT RUN.

A normalized-energy educational dispatch model, not physical source paralleling. PV may provide one virtual energy unit; either grid OR battery can provide a second support unit. Critical demand takes priority; optional demand requires two available units.

Source bits are virtual allocations, not relay commands. Grid has priority over battery for support; battery needs availability and a Boolean SOC permissive. A critical request enables allocation; optional alone is denied. Source totals equal served totals for every scan; no real kW, SOC percentage or grid synchronization is used.

## Source and use
- Import CODESYS_LD_Import_Candidate.xml into a new empty CODESYS simulation project. If rejected, use PLCopen_LD_v201.xml or reconstruct from Network_Index.csv. Do not overwrite an existing PLC_PRG. Inspect rung order and ensure all tags are unaddressed simulation variables. A blank virtual project can use one cyclic task; actual target task setup/import validation remains pending.
- Tags_and_HMI.csv and HMI_Widget_Plan.csv document bindings; HMI_Layout_Plan.svg is a static design, not an actual CODESYS GUI screenshot.
- Do not deploy to hardware. No I/O address, live electrical settings, wiring, physical protection validation or synchronization is supplied.
- All values are Boolean fictional model states. Each scan executes coils in Network_Index order; prior-state and feedback semantics shown above.

## Evidence
```json
{
  "networks": 19,
  "directed_scenarios": 5,
  "directed_scans": 14,
  "random_scans": 3000,
  "exhaustive_combinations": 64,
  "reference_assertions": 37731,
  "candidate_variable_equivalences": 94260,
  "xml_schema": "PASS - PLCopen 2.01 XSD",
  "native_codesys": "NOT RUN",
  "result": "PASS"
}
```
Actual_Reference_Test_Log.csv records every directed and seeded randomized step, and for the microgrid every exhaustive combination after start. The full counts above come from executable build_and_verify.py; rerun to reproduce.
Native CODESYS = NOT RUN.
