# Packaging reject verification and traceability

Four-step failed-item path; healthy package is not rejected. No physical conveyor or actuator mapping.

## Stages
- Identify package: ItemPresent
- Read failed inspection: InspectionFail
- Verify rejection: RejectConfirmed
- Record event acknowledgement: LedgerAck

## Verification
{'project': '08_REJECTTRACE', 'networks': 25, 'scans': 3020, 'comparisons': 36240, 'xsd': 'PASS', 'native': 'NOT RUN', 'output': 'PASS'}

CODESYS XML import candidate only, native import and run NOT tested. Virtual controls only; no field I/O. HMI SVG/tag map are design plans.
