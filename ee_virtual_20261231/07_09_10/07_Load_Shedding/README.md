# Automated Load Shedding and Peak Demand

**Educational simulation only**. Target CODESYS Control Win V3 x64 3.5.22.50. Native import, compile, runtime, HMI and hardware NOT RUN.

Non-essential virtual loads are admitted only by a fresh restore request when the low-demand band is true. The lower priority load is shed first; sustained high demand then sheds priority 1. Critical load is available while the model is in its enabled, healthy state.

Demand_High and Demand_Low are abstract, mutually exclusive upstream measurement bands; both false is a dead band. No physical current, power or relay setpoint. A high-demand scan drops priority 2, a second persistent-high scan drops priority 1. Low demand never automatically reconnects loads; each released/repressed Restore_PB restores the next load in priority order.

## Source and use
- Import CODESYS_LD_Import_Candidate.xml into a new empty CODESYS simulation project. If rejected, use PLCopen_LD_v201.xml or reconstruct from Network_Index.csv. Do not overwrite an existing PLC_PRG. Inspect rung order and ensure all tags are unaddressed simulation variables. A blank virtual project can use one cyclic task; actual target task setup/import validation remains pending.
- Tags_and_HMI.csv and HMI_Widget_Plan.csv document bindings; HMI_Layout_Plan.svg is a static design, not an actual CODESYS GUI screenshot.
- Do not deploy to hardware. No I/O address, live electrical settings, wiring, physical protection validation or synchronization is supplied.
- All values are Boolean fictional model states. Each scan executes coils in Network_Index order; prior-state and feedback semantics shown above.

## Evidence
```json
{
  "networks": 22,
  "directed_scenarios": 5,
  "directed_scans": 26,
  "random_scans": 3000,
  "exhaustive_combinations": 0,
  "reference_assertions": 30286,
  "candidate_variable_equivalences": 90780,
  "xml_schema": "PASS - PLCopen 2.01 XSD",
  "native_codesys": "NOT RUN",
  "result": "PASS"
}
```
Actual_Reference_Test_Log.csv records every directed and seeded randomized step, and for the microgrid every exhaustive combination after start. The full counts above come from executable build_and_verify.py; rerun to reproduce.
Native CODESYS = NOT RUN.
