# APFC virtual demand selection panel

**Educational virtual PLC model only. No live wiring or hardware control.**

Two mutually exclusive virtual bank-pattern indicators model demand classification and permissive sequencing. No capacitance values, switching timings, protection or actual power equipment.

The source file is a PLCopen TC6 v2.01 LD import candidate containing 14 networks, with non-retained BOOL variables initialized FALSE and no hardware addresses. In an isolated CODESYS V3.5 simulation project, import the XML, add PLC_PRG to a cyclic task if required, inspect the LD networks and scan sequence, then build before running. Native import/build has not been executed. The HMI map is a binding specification, not an actual deployed HMI: add toggles for flags, momentary acknowledge/reset/strobe buttons and read-only lamps. Set xSensorOK true, xEnable true, xStop false and use synthetic flags. On faults, disable, clear fault inputs, acknowledge, release ack, then pulse reset; re-enable only after the latch clears. Reset requires xEnable FALSE; holding reset through a fault does not clear it. Restart resets all non-retained data and xEnable FALSE. No output is wired.

XML schema validation and independent Boolean scan-reference tests are provided. They do not establish CODESYS runtime compatibility or physical performance.
