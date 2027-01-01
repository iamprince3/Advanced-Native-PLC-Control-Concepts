# Transformer cooling-bank condition monitor

> **1 January 2027 evidence update:** [Actual native CODESYS Ladder verification](../../../native_ladder_pilots_20270101/12_Transformer_Cooling_Observation/README.md) now recorded: 0 errors / 0 warnings, 4/4 actual scoped native virtual tests, STOP/logout. Original source-stage statements below describe the earlier release date and not the current native verification status. Public edition remains source-only; no physical equipment or GUI/HMI validation.


Evaluate abstract thermal band and virtual available cooling capacity; display staged capacity recommendations only.

## Scope
PLCopen v2.01 LD source; virtual-only observation flags, no physical commands or device mappings. Native CODESYS import, build, online and HMI not tested.

## Verified
12 networks; 16 directed cases; 5000 seeded scans. 60213 comparisons, 4739 invariants. See the actual trace and source.

## Use
Import into isolated CODESYS V3.5 evaluation project, check native LD order and compile. Bind local BOOL variables to a simulation-only visualization using the HMI map. No physical deployment.
