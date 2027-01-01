# DOL Starter — CODESYS virtual training project

> **1 January 2027 evidence update:** [Actual native CODESYS Ladder verification](../../../native_ladder_pilots_20270101/11_DOL_Starter/README.md) now recorded: 0 errors / 0 warnings, 5/5 actual scoped native virtual tests, STOP/logout. Original source-stage statements below describe the earlier release date and not the current native verification status. Public edition remains source-only; no physical equipment or GUI/HMI validation.


**Target:** CODESYS 3.5.22.50 / Control Win V3 x64, cyclic 20 ms. **PLCopen native Ladder Diagram source import candidate**, not compiled `.project`. Absolutely simulation-only: no physical I/O, real mains wiring, real motor commissioning, certified safety function or overload protection claim. Do not connect or energize hardware using this example.

## Files
- `DOL_Starter_Ladder.plcopen.xml`: one program `PRG_DOL`, 28 real LD networks, ordinary single-writer BOOL coils, parallel seal-in paths, 3 native Standard TON blocks. TC6 2.01 schema validated. No ST implementation. `PRG_DOL_Declaration.txt` is the declaration only.
- `Variable_Register.csv`, `Network_Register.csv`, `HMI_Binding_Plan.json`, `HMI_Tag_Register.csv`: complete native tag/ladder registers and HMI design. No actual GUI/HMI generated.
- `validate_and_test.py`: independently interprets the actual XML contacts, parallel branches, coils and TON blocks on a 20 ms logical scan and compares an independently authored reference machine. `Directed_Test_Trace.csv` contains actual per-scan values; QA JSON and console capture results.
- `generate_ld.py`: reproducible native XML generator. `DOL_Starter_Virtual_Report.pdf`: educational documentation and concept diagrams.
- Separate `DOL_Starter_Virtual_Verification_32s.mp4` (if supplied): 32s actual recorded trace visualization, not native CODESYS GUI. Actual scan time preserved on plotted axis; playback slowed to view values.

## Native virtual import when CODESYS is available
1. Create a fresh **Standard Project**, select **CODESYS Control Win V3 x64** virtual device, not hardware. Keep existing projects intact. No physical I/O mapping, fieldbus or real outputs.
2. Under the new Application, use **Project > Import PLCopenXML** (command path may vary). Choose `DOL_Starter_Ladder.plcopen.xml`, import only `PRG_DOL`. Check it opens as LD; do not overwrite another program.
3. Library Manager: ensure Standard library providing `TON` is available. Configure an isolated cyclic 20 ms task calling only `PRG_DOL` (remove unused default program from task if appropriate). Build and inspect warnings/errors. Native compiler result is currently **unverified**.
4. In the isolated simulator, observe `PRG_DOL.xCmd` and `xFeedback` as virtual variables only. HMI design binds writable controls to nine virtual fixture inputs (momentary START/STOP/ACK/RESET; toggle virtual power/healthy/fault injections); diagnostics read-only. Native UI and actual timer wall-clock precision remain unverified.
5. Cold start: xPowerOK FALSE by default. In a virtual healthy test, make the virtual power permissive TRUE and leave Start released for a scan, then request Start. Command and feedback are separate. To test faults, use the fixture input only. Never force xCmd or bypass permit logic.

## Scan logic
The Standard TON model watches prior-scan xCmd. Feedback model pickup 100 ms; no-feedback watchdog 500 ms; command-off/closed-feedback watchdog 300 ms. A power loss clears the command; E-stop and overload fault causes latch. Ack does not reset. Reset uses prior ACK, rising reset, all healthy, no live fault or feedback, and Start/Stop released. A newly latched cause invalidates prior ACK. Start requires released/healthy previous scan then fresh rising edge; held Start on cold start or restored permissive cannot energize command. Stop, Reset, faults and permissive loss dominate output in the same logical scan.

## Reproduce cloud tests
Download the official PLCopen 2.01 XSD ZIP from the specification page (not redistributed here): https://www.plcopen.org/downloads/ — item “PLCopen XML version 2.01 xsd file” (direct URL https://www.plcopen.org/download_file/force/d397ab98-6a21-47d5-9fb1-37da9e94ef34/342/). Run `python generate_ld.py` and `python validate_and_test.py /path/to/tc6_xml_v201.xsd` (or official ZIP). Python requires lxml. Expected XSD SHA-256 591b92ba65018a77c32ab9e606abf27bd810cb1f7761d972a85689531c51e20f. Result: 12/12 directed cases, 512 exhaustive fresh-state input combinations, 100 seeded randomized episodes, 24,908 exact LD/reference scan matches, 25,510 assertions. No actual CODESYS native compile or operation claimed. Actual native test must precede a “native RUN” claim.

References: [PLCopen XML Exchange](https://www.plcopen.org/standards/xml-echange/), [CODESYS Import PLCopenXML](https://content.helpme-codesys.com/en/CODESYS%20Development%20System/_cds_cmd_import_plcopenxml.html), [CODESYS LD guide](https://content.helpme-codesys.com/en/CODESYS%20LD%20FBD/_cds_programming_in_ld.html), [Standard TON](https://content.helpme-codesys.com/en/libs/Standard/3.5.15.0/Timer/TON.html).
