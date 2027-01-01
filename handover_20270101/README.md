# CODESYS technical handover — January 1, 2027

> **22:06 IST additional native verification:** APFC and RTC/LDR each passed 9/9 actual isolated CODESYS fixture tests. [Supplementary native evidence](native_apfc_rtc_2206/README.md). Five of 21 now have scoped native evidence; 16 remain native-unverified. The earlier handover snapshot is preserved below.

## Evidence status

21 projects have 389 source Ladder networks represented across 138 vector diagrams: [source-derived diagram gallery](../ladder_source_images_20270101/README.md). These are not GUI screenshots.

Three scoped native virtual pilots were executed in CODESYS V3.5.22.50. Native compiler logs, round-trip XML and scenario logs are here: [native pilot evidence](../native_ladder_pilots_20270101/README.md).

| Pilot | Native scenarios |
|---|---:|
| Star-Delta | 6/6 |
| Direct-on-line starter | 5/5 |
| Transformer cooling observation | 4/4 |

For the other 18 candidates, guarded source-only compatibility preflight verified 322 LD networks, 1,091 contacts, 322 coils, 14,400 virtual comparison scans, and 411,200 exact state comparisons. 144 prepared stable fixture cases and 18 baselines are ready. Native import, compile, online runtime, HMI, and genuine native Ladder screenshots are **NOT RUN**. The local machine was offline at the handover check.

All projects are educational virtual systems. No physical controller, field I/O, live power system, or certified protection validation is implied. Only actual UI screenshots will be identified as native captures.

## Recovery and next session

Preserve the exact source archives and hash manifests. In an isolated CODESYS virtual environment, import a copied candidate, compare the imported network count against the source, record real compiler diagnostics, execute the prepared fixture tests, stop/log out, and capture real native Ladder/HMI screens. Do not connect to physical equipment.

Previous evidence, source and diagrams remain unchanged. This handover branch adds only the current verification boundary; parent main remains unchanged.