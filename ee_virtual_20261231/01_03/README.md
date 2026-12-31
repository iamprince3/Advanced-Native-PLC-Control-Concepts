# Three original electrical-engineering virtual PLC studies
31 December 2026 | Target: CODESYS V3.5.22.50 | PLCopen graphical Ladder

Independent classroom software models using fictional Boolean fixtures and nonretentive internal allocation/view tokens. **No physical switching instructions, breaker commands, real synchronization conditions or thresholds, device addresses, hardware connection, operational protection, certification, or commissioning.** For isolated virtual software only.

| Project | LD networks | Directed cases | Seeded model scans | Model-output comparisons | Invariants |
|---|---:|---:|---:|---:|---:|
| [01 — DG AMF abstract allocation](01_DG_AMF_VIRTUAL/README.md) | 11 | 17 | 6,000 | 66,216 | 11,684 |
| [02 — Two alternators abstract agreement](02_ALTERNATOR_SYNC_VIRTUAL/README.md) | 12 | 17 | 6,000 | 72,232 | 11,861 |
| [03 — Solar–grid abstract preference](03_SOLAR_GRID_VIRTUAL/README.md) | 13 | 17 | 6,000 | 78,251 | 17,907 |
| Total | 36 | 51 | 18,000 | 216,699 | 41,452 |

All canonical PLCopen XML documents passed official 2.01 XSD and 201 graph connection checks. Actual offline execution evaluated the generated graphical LD graph and compared a separately written Python model, including directed fault/edge/reset cases. 70 planned typed HMI bindings passed bounds/nonoverlap checks. HMI is a design plan; diagram is conceptual, not native capture. PLCopen 2.00 compatibility import candidates supplied. CODESYS native import/compile/runtime/GUI **NOT RUN** — PC offline, no proprietary .project file fabricated. No physical plant behavior claimed.

Each directory includes source, graphical network index, typed tags/HMI plan, conceptual sequence diagram, actual offline case evidence, native acceptance plan marked NOT RUN, and separate README/report. The root generator and exact actual validation log permit reproduction. The official PLCopen XSD was read locally and not redistributed; exact SHA-256 in ACTUAL_VALIDATION.json. Download official schema from https://www.plcopen.org/downloads/ if rerunning in a disposable copy. Original earlier public portfolio inspected for the XML graphical format and candidate namespace convention only; new project logic, fixtures and tests are independent. This private package has no new licensing declaration.
