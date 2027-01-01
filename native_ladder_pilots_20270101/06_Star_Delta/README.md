# Star-Delta — actual native virtual Ladder evidence

**1 January 2027 | CODESYS V3.5 SP22 Patch 5 (3.5.22.50)**

The original public native-style TC6 2.00 candidate was imported unchanged. The generic 2.01 file was not the successful native input; its namespace-only alternative had two compiler output errors. Use the linked native-style source. Virtual motor-starter Ladder logic and simulated contactor feedback.

| Evidence | Actual observed result |
|---|---:|
| Native Ladder networks | 27 |
| Contacts | 131 |
| Coils | 25 |
| TON blocks | 2 |
| Native compilation | 0 errors / 0 warnings |
| Scoped native virtual test cases | 6/6 |
| Simulation, RUN, STOP and logout | Verified |

## Source and evidence

- [Existing canonical project documentation](../../ee_virtual_20261231/06_star_delta/Star_Delta_Virtual/docs/README.md)
- [Exact original repository source](../../ee_virtual_20261231/06_star_delta/Star_Delta_Virtual/plc/Star_Delta_PLCopen_v201.xml)
- [Exact successful native import input](../../ee_virtual_20261231/06_star_delta/Star_Delta_Virtual/plc/Star_Delta_CODESYS_Import_Candidate.xml) — SHA-256 dbae614aa780352cea9bd2f56da6deab75f715a847ca73104f8af1632865f522
- [Exact actual CODESYS LD round-trip XML](Native_RoundTrip.xml) — SHA-256 3a79d44e625ecdb8d49ee6d9183e5a948af66a5f041ea26ccafe9052ce2f8554
- [Actual machine-generated compiler/runtime excerpts](Native_Compiler_and_Runtime_Excerpts.txt)
- [Native scenario JSON](Native_Scenario_Results.json) · [CSV](Native_Scenario_Results.csv)
- [Existing source-derived Ladder drawing](../../ladder_source_images_20270101/06_Star_Delta/Ladder_Source_Images/Ladder_01.svg) (not a native screenshot)

| Scenario | Recorded variable order | Expected | Actual |
|---|---|---|---|
| Idle | Q_Main, Q_Star, Q_Delta | False, False, False | False, False, False |
| Run main and star | Q_Main, Q_Star, Q_Delta | True, True, False | True, True, False |
| Automatic transfer | Q_Main, Q_Star, Q_Delta | True, False, True | True, False, True |
| Stop | Q_Main, Q_Star, Q_Delta | False, False, False | False, False, False |
| Overload permissive fault | Q_Main, Q_Star, Q_Delta, Fault | False, False, False, True | False, False, False, True |
| Reset without automatic start | Q_Main, Q_Star, Q_Delta, Fault | False, False, False, False | False, False, False, False |

## Reproduction and scope

Use the exact successful import input in a new separate CODESYS simulation-only project with a virtual Control Win V3 x64 target, CODESYS V3.5 SP22 Patch 5, and 20 ms cyclic task for the imported Ladder program. Verify Simulation before any online operation. Use only the existing project's virtual fixture variables and documented test observations. For the transformer observation, establish valid fixture state and reset before start.

Initial template legacy-library diagnostic was noted during project setup; the actual recorded Build category subsequently completed with zero errors and warnings. No physical hardware, fieldbus, mains wiring, commissioning, certified protection logic, real equipment or calibrated physical timing is validated. No HMI, WebVisu, native GUI screenshot or native archive restoration is claimed. The original source-derived drawings remain labeled as source-derived, not actual native screenshots.

Native scenario values and names are unchanged from the actual machine-generated records; variable order is from the actual runner. Exact direct compiler and runtime lines are excerpted; repeated Script Messages, absolute local file paths, raw private logs and opaque binaries are excluded. Original authored code falls under the existing repository license; CODESYS software and vendor trademarks remain their respective owners' property.

See the [pilot evidence index](../README.md). This is an update to an existing project record, not an additional project.
