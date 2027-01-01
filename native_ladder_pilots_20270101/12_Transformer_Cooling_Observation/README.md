# Transformer Cooling Observation — actual native virtual Ladder evidence

**1 January 2027 | CODESYS V3.5 SP22 Patch 5 (3.5.22.50)**

The successful import changes only the PLCopen namespace from TC6 2.01 to 2.00. Original source remains exact. Cold-invalid fixture initially latched an expected diagnostic fault; final run established a valid fixture and reset before starting and passed all four scoped scenarios. This is observation of abstract thermal bands and modeled capacity, not control of real cooling equipment.

| Evidence | Actual observed result |
|---|---:|
| Native Ladder networks | 12 |
| Contacts | 42 |
| Coils | 12 |
| TON blocks | 0 |
| Native compilation | 0 errors / 0 warnings |
| Scoped native virtual test cases | 4/4 |
| Simulation, RUN, STOP and logout | Verified |

## Source and evidence

- [Existing canonical project documentation](../../ee_virtual_20270101/12_16/12_Transformer_Cooling_Observation/README.md)
- [Exact original repository source](../../ee_virtual_20270101/12_16/12_Transformer_Cooling_Observation/PLCopen_LD_v201.xml)
- [Exact successful native import input](CODESYS_Import_Adapter.xml) — SHA-256 93bea39394af560bea8b23aca8eb57368df790d3e0c5ab4891e9e977ae4564fc
- [Exact actual CODESYS LD round-trip XML](Native_RoundTrip.xml) — SHA-256 61922e9be93883bea2417b414d6bbc791031eece5757d4bc8245a754f91b9a5c
- [Actual machine-generated compiler/runtime excerpts](Native_Compiler_and_Runtime_Excerpts.txt)
- [Native scenario JSON](Native_Scenario_Results.json) · [CSV](Native_Scenario_Results.csv)
- [Existing source-derived Ladder drawing](../../ladder_source_images_20270101/12_Transformer_Cooling_Observation/Ladder_Source_Images/Ladder_01.svg) (not a native screenshot)

| Scenario | Recorded variable order | Expected | Actual |
|---|---|---|---|
| Idle after valid reset | xRun, xLatched | False, False | False, False |
| Virtual warm observation | xRun, xStageOneNote | True, True | True, True |
| Virtual fault stop | xRun, xFault | False, True | False, True |
| Reset no auto start | xRun, xFault | False, False | False, False |

## Reproduction and scope

Use the exact successful import input in a new separate CODESYS simulation-only project with a virtual Control Win V3 x64 target, CODESYS V3.5 SP22 Patch 5, and 20 ms cyclic task for the imported Ladder program. Verify Simulation before any online operation. Use only the existing project's virtual fixture variables and documented test observations. For the transformer observation, establish valid fixture state and reset before start.

Initial template legacy-library diagnostic was noted during project setup; the actual recorded Build category subsequently completed with zero errors and warnings. No physical hardware, fieldbus, mains wiring, commissioning, certified protection logic, real equipment or calibrated physical timing is validated. No HMI, WebVisu, native GUI screenshot or native archive restoration is claimed. The original source-derived drawings remain labeled as source-derived, not actual native screenshots.

Native scenario values and names are unchanged from the actual machine-generated records; variable order is from the actual runner. Exact direct compiler and runtime lines are excerpted; repeated Script Messages, absolute local file paths, raw private logs and opaque binaries are excluded. Original authored code falls under the existing repository license; CODESYS software and vendor trademarks remain their respective owners' property.

See the [pilot evidence index](../README.md). This is an update to an existing project record, not an additional project.
