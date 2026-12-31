# Battery thermal-zone assessment

Compare qualitative synthetic thermal zones and classify unequal conditions, not control a real battery.

## Scope
PLCopen v2.01 LD source; virtual-only observation flags, no physical commands or device mappings. Native CODESYS import, build, online and HMI not tested.

## Verified
12 networks; 16 directed cases; 5000 seeded scans. 60212 comparisons, 4577 invariants. See the actual trace and source.

## Use
Import into isolated CODESYS V3.5 evaluation project, check native LD order and compile. Bind local BOOL variables to a simulation-only visualization using the HMI map. No physical deployment.
