# Motor-efficiency test-bench data workflow

Supervise a fictional measurement-quality review: baseline, sample availability, calibration and pass/fail interpretation. No motor drive or equipment actuation.

## Scope
PLCopen v2.01 LD source; virtual-only observation flags, no physical commands or device mappings. Native CODESYS import, build, online and HMI not tested.

## Verified
13 networks; 17 directed cases; 5000 seeded scans. 65242 comparisons, 9601 invariants. See the actual trace and source.

## Use
Import into isolated CODESYS V3.5 evaluation project, check native LD order and compile. Bind local BOOL variables to a simulation-only visualization using the HMI map. No physical deployment.
