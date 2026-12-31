# Three electrical PLC virtual projects

Separate PLCopen LD candidates for load shedding, feeder fault isolation and SCADA-style microgrid dispatch. No actual CODESYS native runtime, physical equipment, real switching, live relay protection or field deployment tested. Each project includes two XML variants, network list, HMI tag/widget plans, logical diagram, report and actual reference log. Rerun with Python 3, lxml and reportlab: python build_and_verify.py. All input/output variables are virtual BOOLs.
