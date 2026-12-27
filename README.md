# Advanced Native PLC Control Concepts

**Prince Kumar | Sandip University, Nashik | December 2026**

Three independent native CODESYS V3.5 SP22 Patch 5 software-only capstone concepts, using original IEC 61131-3 Structured Text logic, Ladder permissives and native visualization. Each recorded a final native compile of 0 errors / 0 warnings and passed all applicable recorded functional assertions in CODESYS built-in simulation.

> **Safety and evidence boundary:** These are isolated virtual plant examples only, not certified safety/protection logic, production equipment control, physical commissioning, hardware performance or engineering design certification. No real equipment or field network is connected. The public edition includes core PLCopen and IEC source, but excludes proprietary runtime/software binaries, native opaque project/archive files and private restore artifacts. No fresh archive restoration or external viewer parity is claimed.

| Concept | Historical native assertions | Actual native captures | Technical SOP |
|---|---:|---:|---|
| [Resilient Data-Centre CDU Thermal Management](CDU_Thermal_Control/README.md) | 22/22 | 4 | [PDF](CDU_Thermal_Control/Documentation/CDU_Thermal_Control_Technical_Report_SOP.pdf) · [DOCX](CDU_Thermal_Control/Documentation/CDU_Thermal_Control_Technical_Report_SOP.docx) |
| [Semiconductor Wafer Cluster Tool Sequencer](Wafer_Cluster_Sequencer/README.md) | 22/22 | 5 | [PDF](Wafer_Cluster_Sequencer/Documentation/Wafer_Cluster_Sequencer_Technical_Report_SOP.pdf) · [DOCX](Wafer_Cluster_Sequencer/Documentation/Wafer_Cluster_Sequencer_Technical_Report_SOP.docx) |
| [Electrified Container Yard Coordination — Virtual Resource Scheduler](Container_Yard_Coordination/README.md) | 18/18 | 3 | [PDF](Container_Yard_Coordination/Documentation/Container_Yard_Coordination_Technical_Report_SOP.pdf) · [DOCX](Container_Yard_Coordination/Documentation/Container_Yard_Coordination_Technical_Report_SOP.docx) |
| **Total** | **62/62** | **12** | **35 report pages** |

## Reuse and verification

Each folder contains a public-safe original core export, readable IEC source, a register of Ladder networks and variables, HMI binding plan (not claimed to be a complete runtime interface), recorded functional tests, actual sampled PLC variables, genuine native editor screenshots, engineering calculations and separate commissioning playbooks. Per-project and repository SHA-256 manifests support integrity checks.

Original simulation code, drawings and original documentation are licensed under MIT. CODESYS trademarks and software remain the property of their respective rights holders and are not supplied or relicensed here.

This is an evidence-based source edition. See every project's README for the exact observed limitations, including native HMI color/interaction ambiguities, lack of archive restore verification, and absent WebVisu/Trace/history verification.

## Editable engineering evidence presentations

- [CDU Thermal Control PPTX](CDU_Thermal_Control/Documentation/CDU_Thermal_Control_Engineering_Evidence_Presentation.pptx)
- [Wafer Cluster Sequencer PPTX](Wafer_Cluster_Sequencer/Documentation/Wafer_Cluster_Sequencer_Engineering_Evidence_Presentation.pptx)
- [Container Yard Coordination PPTX](Container_Yard_Coordination/Documentation/Container_Yard_Coordination_Engineering_Evidence_Presentation.pptx)
