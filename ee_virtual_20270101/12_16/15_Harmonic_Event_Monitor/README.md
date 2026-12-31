# Power-quality harmonic event observer

Observe qualitative harmonic/voltage events, latch event history, and report incomplete data windows.

## Scope
PLCopen v2.01 LD source; virtual-only observation flags, no physical commands or device mappings. Native CODESYS import, build, online and HMI not tested.

## Verified
13 networks; 17 directed cases; 5000 seeded scans. 65244 comparisons, 4514 invariants. See the actual trace and source.

## Use
Import into isolated CODESYS V3.5 evaluation project, check native LD order and compile. Bind local BOOL variables to a simulation-only visualization using the HMI map. No physical deployment.
