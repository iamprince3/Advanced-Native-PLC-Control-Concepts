# DG AMF — abstract two-source load allocation

**Educational virtual project | Target CODESYS V3.5.22.50 | Native import, compile, runtime, HMI and physical operation: NOT RUN.**

## Model and limits
No generator starting, real ATS sequence, physical timing, breaker wiring or voltage/frequency settings. The two outputs are classroom allocation tokens only. Feedback is injected manually from a fictional fixture; no equipment or field I/O.

Invariant: Preferred and secondary output tokens must never coexist; an invalid/conflicting fixture must suppress both.

All variables are fictional Boolean fixtures and internal visualization tokens. No physical output addresses, equipment settings, engineering units, timer thresholds or field wiring are included. Nonretentive initial state is FALSE for every variable; choose valid virtual inputs, then pulse virtual START. STOP and fault dominate; RESET cannot clear an active fault. Holding START cannot restart after STOP/RESET; a new rising edge is required. The task cycle is an abstract scan, not a physical timing specification.

## LD source and independent validation
- 11 graphical ordinary-coil networks; 63 exact graph reference checks.
- PLCopen 2.01 canonical XML validated against the official schema. Candidate 2.00 namespace variant follows existing portfolio convention, but import compatibility is unverified.
- 17 directed cases and 6,000 deterministic random scans executed offline by reading actual PLCopen LD XML graph and comparing independently written reference expressions. 66,216 comparisons and 11,684 invariant assertions PASS. These are not native CODESYS assertions.
- 20 typed planned HMI bindings, 1280x800 layout bounds and overlap checked. No native GUI or screenshots.

Source: [Canonical PLCopen](source/PLCopen_2_01.xml) · [Import candidate](source/CODESYS_Import_Candidate.xml) · [Network index](source/network_index.json)

HMI: [Tag table](hmi/tag_table.csv) · [Layout plan](hmi/typed_layout_plan.json) · [Conceptual sequence](hmi/sequence_diagram.svg)

Evidence: [actual offline results](verification/actual_reference_results.json) · [directed cases](verification/independent_directed_results.csv) · [native acceptance plan — NOT RUN](verification/native_acceptance_plan.csv)

## Isolated software-only reproduction
After explicit authorized PC access, create a separate software-simulation CODESYS workspace and import PLCopen XML as a candidate; configure only an isolated cyclic virtual program, do not map an actual device or I/O. Native importer may require adaptation; save real compiler/import diagnostics. Verify the supplied native acceptance plan in the simulator, then implement native Visualization using the planned tags only. Stop and close the isolated simulation after testing. Never connect to machinery or physical electrical equipment.

Offline reference reproduction: from package root run `python build_and_verify.py /path/to/official/tc6_xml_v201.xsd` in a disposable copy. Requires Python and lxml; overwrites generated package files in that copy. Official source: https://www.plcopen.org/downloads/. XSD SHA-256 recorded in root results. 
