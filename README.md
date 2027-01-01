# Advanced Native PLC Control Concepts

**Prince Kumar | Sandip University, Nashik | December 2026**

Three independent native CODESYS V3.5 SP22 Patch 5 software-only capstone concepts, using original IEC 61131-3 Structured Text logic, Ladder permissives and native visualization. Each recorded a final native compile of 0 errors / 0 warnings and passed all applicable recorded functional assertions in CODESYS built-in simulation.

> **Safety and evidence boundary:** These are isolated virtual plant examples only, not certified safety/protection logic, production equipment control, physical commissioning, hardware performance or engineering design certification. No real equipment or field network is connected. The public edition includes core PLCopen and IEC source, but excludes proprietary runtime/software binaries, native opaque project/archive files and private restore artifacts. No fresh archive restoration or external viewer parity is claimed.

## Actual screenshot evidence

Original native CODESYS GUI screenshots from built-in simulation. Labels and numeric values are modeled; no physical plant was connected. Native red shading denotes TRUE in this visualization, not certified alarm severity.

| Original screenshot | Original screenshot |
|:---:|:---:|
| **Data-centre CDU thermal management**<br>[![Data-centre CDU thermal management — actual software capture](CDU_Thermal_Control/Screenshots/03_HMI_Main_Online.png)](CDU_Thermal_Control/Screenshots/03_HMI_Main_Online.png)<br><sub>Native online simulator: modeled total flow 36 m³/h and coolant 38.84 °C.</sub> | **Semiconductor wafer cluster sequencer**<br>[![Semiconductor wafer cluster sequencer — actual software capture](Wafer_Cluster_Sequencer/Screenshots/04_HMI_Completed_6_Online.png)](Wafer_Cluster_Sequencer/Screenshots/04_HMI_Completed_6_Online.png)<br><sub>Native online simulator; six virtual wafer tokens completed with invariant TRUE.</sub> |
| **Electrified container yard coordination**<br>[![Electrified container yard coordination — actual software capture](Container_Yard_Coordination/Screenshots/04_HMI_Completed_8_Online.png)](Container_Yard_Coordination/Screenshots/04_HMI_Completed_8_Online.png)<br><sub>Native online simulator; eight abstract jobs completed, no queued/held jobs.</sub> | See the project folders for further genuine native captures and limitations. |

| Concept | Historical native assertions | Actual native captures | Technical SOP |
|---|---:|---:|---|
| [Resilient Data-Centre CDU Thermal Management](CDU_Thermal_Control/README.md) | 22/22 | 4 | [PDF](CDU_Thermal_Control/Documentation/CDU_Thermal_Control_Technical_Report_SOP.pdf) · [DOCX](CDU_Thermal_Control/Documentation/CDU_Thermal_Control_Technical_Report_SOP.docx) |
| [Semiconductor Wafer Cluster Tool Sequencer](Wafer_Cluster_Sequencer/README.md) | 22/22 | 5 | [PDF](Wafer_Cluster_Sequencer/Documentation/Wafer_Cluster_Sequencer_Technical_Report_SOP.pdf) · [DOCX](Wafer_Cluster_Sequencer/Documentation/Wafer_Cluster_Sequencer_Technical_Report_SOP.docx) |
| [Electrified Container Yard Coordination — Virtual Resource Scheduler](Container_Yard_Coordination/README.md) | 18/18 | 3 | [PDF](Container_Yard_Coordination/Documentation/Container_Yard_Coordination_Technical_Report_SOP.pdf) · [DOCX](Container_Yard_Coordination/Documentation/Container_Yard_Coordination_Technical_Report_SOP.docx) |
| **Total** | **62/62** | **12** | **35 report pages** |

## Reuse and verification

Each folder contains a public-safe original core export, readable IEC source, a register of Ladder networks and variables, HMI binding plan (not claimed to be a complete runtime interface), recorded functional tests, actual sampled PLC variables, genuine native editor screenshots, engineering calculations and separate commissioning playbooks. Per-project and repository SHA-256 manifests support integrity checks. The [root SHA256SUMS.txt](https://github.com/iamprince3/Advanced-Native-PLC-Control-Concepts/blob/446bf9f7cf69946ed2bdc4056120ccde96bec077/SHA256SUMS.txt) is the historical 27 December 2026 release manifest, pinned to that commit; later README revisions and additions do not belong to its original checksum scope.

Original simulation code, drawings and original documentation are licensed under MIT. CODESYS trademarks and software remain the property of their respective rights holders and are not supplied or relicensed here.

This is an evidence-based source edition. See every project's README for the exact observed limitations, including native HMI color/interaction ambiguities, lack of archive restore verification, and absent WebVisu/Trace/history verification.

## Editable engineering evidence presentations

- [CDU Thermal Control PPTX](CDU_Thermal_Control/Documentation/CDU_Thermal_Control_Engineering_Evidence_Presentation.pptx)
- [Wafer Cluster Sequencer PPTX](Wafer_Cluster_Sequencer/Documentation/Wafer_Cluster_Sequencer_Engineering_Evidence_Presentation.pptx)
- [Container Yard Coordination PPTX](Container_Yard_Coordination/Documentation/Container_Yard_Coordination_Engineering_Evidence_Presentation.pptx)

## Professional portfolio report and presentation

- **CDU Thermal Control**: [Professional report (9-page PDF)](CDU_Thermal_Control/Documentation/Professional/CDU_Thermal_Control_Professional_Report.pdf) · [Professional presentation (10-slide PPTX)](CDU_Thermal_Control/Documentation/Professional/CDU_Thermal_Control_Professional_Presentation.pptx)
- **Wafer Cluster Sequencer**: [Professional report (9-page PDF)](Wafer_Cluster_Sequencer/Documentation/Professional/Wafer_Cluster_Sequencer_Professional_Report.pdf) · [Professional presentation (10-slide PPTX)](Wafer_Cluster_Sequencer/Documentation/Professional/Wafer_Cluster_Sequencer_Professional_Presentation.pptx)
- **Container Yard Coordination**: [Professional report (9-page PDF)](Container_Yard_Coordination/Documentation/Professional/Container_Yard_Coordination_Professional_Report.pdf) · [Professional presentation (10-slide PPTX)](Container_Yard_Coordination/Documentation/Professional/Container_Yard_Coordination_Professional_Presentation.pptx)

The concise professional edition uses original native CODESYS captures, engineering calculations, selected verified logic, historical test results, and documented implementation refinements. The PowerPoint includes standard fade slide transitions. Isolated simulation evidence only; the existing detailed commissioning documentation, screenshots, native sources and tests remain unchanged.


## Reproduction reference index

Separate native CODESYS, archive restore/browser/Trace/alarm history remain pending.

- Recorded verification material: [CDU_Thermal_Control/Verification/Compiler_Evidence_Excerpts.md](https://github.com/iamprince3/Advanced-Native-PLC-Control-Concepts/blob/446bf9f7cf69946ed2bdc4056120ccde96bec077/CDU_Thermal_Control/Verification/Compiler_Evidence_Excerpts.md)


## Four additional virtual PLC research demonstrators (29 Dec 2026)

- [COLDCHAIN](COLDCHAIN/README.md): refrigeration and defrost, 12 scripted harness cases; 12/12 reported in the dated native verification addendum.
- [CLEANFLOW](CLEANFLOW/README.md): filtration and backwash, 11/11 reported.
- [LIFTNET](LIFTNET/README.md): virtual destination scheduling, 10/10 reported.
- [CHARGEGRID](CHARGEGRID/README.md): virtual EV depot supervisory allocation, 11/11 reported.

The 29 Dec 2026 verification addenda report isolated CODESYS V3.5 SP22 Patch5 builds, zero errors/warnings, 44/44 scripted virtual runtime assertions and STOP/logout. The original source-stage NOT_RUN plans predate those addenda. The original native compiler/runtime logs are not included in this public source edition and their bytes could not be independently reverified in the current documentation audit; the reported native outcomes are therefore distinct from independently reproducible source/model checks (30 graphical LD coils, PLCopen 2.01 schema validation, 956 exhaustive per-rung Boolean comparisons, 171 typed HMI bindings and 165,610 independent Python model assertions). HMI GUI and actual screen footage are not verified; no physical I/O, industrial deployment, certified safety or actual equipment control. Source only; no vendor binaries or native proprietary project archives. Existing license remains unchanged.


## Five additional portable source-replay demonstrations (30 Dec 2026)

[View the five-source engineering addendum](portable_replay_20261230/README.md): CIPTRACE, AEROFLOW, WEBTENS, PLATEX and DUSTGUARD. 10,528 actual compiled portable source-replay scans / 63,168 matching output comparisons. Separate 528 native import-test vectors prepared but not executed. **These five were not run in CODESYS**; the native GUI, field I/O and hardware remain unverified. Source, candidate XML, HMI maps, test CSVs and exact integrity manifests only. No claim of native verification is made for the new addendum; earlier verified projects and their evidence remain unchanged.


## Eleven additional educational electrical PLC source candidates (31 December 2026)

[Open the 11-project index](ee_virtual_20261231/README.md). These began as virtual PLCopen Ladder source candidates with offline reference verification. On January 1, Star-Delta and DOL received actual native CODESYS simulation verification; nine remain unverified natively in this source group. The historic 31-record portfolio is indexed there without duplicating source. This new source edition uses the existing repository's MIT license for original authored content only; external schemas and proprietary software are excluded.


## Ten further virtual Ladder source candidates (January 2027)

[Open the ten-project source index](ee_virtual_20270101/README.md). [View 21 projects' 138 source-derived Ladder diagrams](ladder_source_images_20270101/README.md), representing 389 networks. These are diagrams derived from exact XML, not native screenshots. On January 1, three of these 21 (Star-Delta, DOL and Transformer Cooling Observation) gained actual native CODESYS simulation verification; the remaining 18 and all physical hardware remain unverified.


## Alternate typed Ladder review for five historical ST projects

[Open the five-project alternate LD gallery](historical_five_typed_ld_review_20270101/GALLERY.md): 514 networks across 88 source-derived SVG pages, original ST preserved; these are existing projects, not additional project records. Native import/build/runtime remains unverified.

## Three actual native virtual Ladder pilots (1 January 2027)

[Open the native verification addendum](native_ladder_pilots_20270101/README.md): Star-Delta 6/6, DOL 5/5 and Transformer Cooling Observation 4/4 actual native virtual scenario checks. Three native builds recorded 0 errors / 0 warnings; 67 native Ladder networks and actual STOP/logout verified. Source-only evidence: native PLCopen roundtrip XML, sanitized actual logs and scenario records. No additional project records or physical hardware, GUI screenshot or HMI validation claims.
