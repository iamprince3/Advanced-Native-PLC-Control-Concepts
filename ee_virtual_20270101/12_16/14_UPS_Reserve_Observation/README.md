# UPS reserve and continuity observation

Classify virtual reserve availability and continuity risk without source-transfer logic or real settings.

## Scope
PLCopen v2.01 LD source; virtual-only observation flags, no physical commands or device mappings. Native CODESYS import, build, online and HMI not tested.

## Verified
12 networks; 16 directed cases; 5000 seeded scans. 60211 comparisons, 4579 invariants. See the actual trace and source.

## Use
Import into isolated CODESYS V3.5 evaluation project, check native LD order and compile. Bind local BOOL variables to a simulation-only visualization using the HMI map. No physical deployment.
