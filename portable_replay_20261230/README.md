# Five virtual industrial PLC source-replay projects

These educational, isolated models are original simulation source. They are **not** certified industrial production or safety controllers, nor has real machinery or a field network been operated. The repository's existing MIT license applies to the original code and documentation; CODESYS and PLCopen names remain with their respective owners.

| Concept | Compiled-source replay scans | Native import test vectors |
|---|---:|---:|
| CIPTRACE — cleaning-cycle supervisor | 2,101 | 101 |
| AEROFLOW — virtual wastewater aeration | 2,091 | 91 |
| WEBTENS — virtual web tension | 2,116 | 116 |
| PLATEX — virtual plating rectifier | 2,141 | 141 |
| DUSTGUARD — virtual filter supervisor | 2,079 | 79 |
| Total | 10,528 | 528 |

All 10,528 actual GCC source-execution scans (63,168 output comparisons) matched an independently coded reference. Each folder retains the exact original ST implementation, source translation C, differential replay CSV, typed HMI map and candidate PLCopen import/replay declarations. The supplied portable C translator output covers the particular ST subset; it is not an IEC compiler. The candidate native test vectors and XML have **not** been imported or run in CODESYS. Native CODESYS compile, interactive GUI/HMI, physical I/O, hardware or deployment remain unverified. The five projects' source and evidence are separate from earlier native-tested material.

## Offline replay

Use a disposable local copy, not an actual controller. In a project folder compile `source_translation.c` using GCC with `-std=c11 -Wall -Wextra -Werror`. Feed each CSV row's first six Boolean input columns as 0 or 1, followed by the two sensor numeric columns, through stdin, separated by spaces. The compiled program maintains sequential model state and outputs state, fault, output 1, output 2, demand percentage, complete. Compare these against the corresponding six output columns of `differential_replay.csv`. The CSV includes the original recorded PASS per scan. Tests were executed offline, not in CODESYS. Do not map real outputs or connect to plant equipment.

Native source XML is a **candidate** for an isolated simulator project only; native acceptance requires future independent compilation and runtime checks. No proprietary project binaries or deployment scripts included.

[Exact release payload checksums](SHA256SUMS.txt)
