# DOL Starter — actual native virtual Ladder evidence

**1 January 2027 | CODESYS V3.5 SP22 Patch 5 (3.5.22.50)**

The exact original TC6 2.01 remains in its canonical repository location. The successful compatibility adapter adds native TON invocation metadata, normalizes layout and the right rail identifier, and removes duplicate variable documentation and graphical alternative text; 483 logical graph signature entries were checked equivalent. Initial generic and namespace-only imports did not yield the intended POU. Virtual direct-on-line starter and idealized feedback.

| Evidence | Actual observed result |
|---|---:|
| Native Ladder networks | 28 |
| Contacts | 110 |
| Coils | 28 |
| TON blocks | 3 |
| Native compilation | 0 errors / 0 warnings |
| Scoped native virtual test cases | 5/5 |
| Simulation, RUN, STOP and logout | Verified |

## Source and evidence

- [Existing canonical project documentation](../../ee_virtual_20261231/11_dol/DOL_Starter_Virtual/README.md)
- [Exact original repository source](../../ee_virtual_20261231/11_dol/DOL_Starter_Virtual/DOL_Starter_Ladder.plcopen.xml)
- [Exact successful native import input](CODESYS_Import_Adapter.xml) — SHA-256 7c16eba0a5a0f2d0cd48313d5340294a750a0e8f2414e6c8152a716b51098979
- [Exact actual CODESYS LD round-trip XML](Native_RoundTrip.xml) — SHA-256 cc18dd9fefe811edead720c0d997e31fad6e64b793cbdba494f5ab825a751c4e
- [Actual machine-generated compiler/runtime excerpts](Native_Compiler_and_Runtime_Excerpts.txt)
- [Native scenario JSON](Native_Scenario_Results.json) · [CSV](Native_Scenario_Results.csv)
- [Existing source-derived Ladder drawing](../../ladder_source_images_20270101/11_DOL_Starter/Ladder_Source_Images/Ladder_01.svg) (not a native screenshot)

| Scenario | Recorded variable order | Expected | Actual |
|---|---|---|---|
| Idle | xCmd, xFeedback | False, False | False, False |
| Start command and pickup | xCmd, xFeedback | True, True | True, True |
| Stop | xCmd, xFeedback | False, False | False, False |
| Thermal permissive fault | xCmd, xFaultLatch | False, True | False, True |
| Acknowledged reset no restart | xCmd, xFaultLatch | False, False | False, False |

## Reproduction and scope

Use the exact successful import input in a new separate CODESYS simulation-only project with a virtual Control Win V3 x64 target, CODESYS V3.5 SP22 Patch 5, and 20 ms cyclic task for the imported Ladder program. Verify Simulation before any online operation. Use only the existing project's virtual fixture variables and documented test observations. For the transformer observation, establish valid fixture state and reset before start.

Initial template legacy-library diagnostic was noted during project setup; the actual recorded Build category subsequently completed with zero errors and warnings. No physical hardware, fieldbus, mains wiring, commissioning, certified protection logic, real equipment or calibrated physical timing is validated. No HMI, WebVisu, native GUI screenshot or native archive restoration is claimed. The original source-derived drawings remain labeled as source-derived, not actual native screenshots.

Native scenario values and names are unchanged from the actual machine-generated records; variable order is from the actual runner. Exact direct compiler and runtime lines are excerpted; repeated Script Messages, absolute local file paths, raw private logs and opaque binaries are excluded. Original authored code falls under the existing repository license; CODESYS software and vendor trademarks remain their respective owners' property.

See the [pilot evidence index](../README.md). This is an update to an existing project record, not an additional project.
