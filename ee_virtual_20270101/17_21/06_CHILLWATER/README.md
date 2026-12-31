# Chilled-water pump staging

Virtual chilled-water service: first pump report, pressure demand and second stage confirmation. No physical pump wiring or pressure thresholds.

## Stages
- Select primary: DemandPresent
- Confirm primary: PrimaryFeedback
- Stage secondary on demand: ExtraDemand
- Confirm capacity: SecondaryFeedback

## Verification
{'project': '06_CHILLWATER', 'networks': 24, 'scans': 3020, 'comparisons': 33220, 'xsd': 'PASS', 'native': 'NOT RUN', 'output': 'PASS'}

CODESYS XML import candidate only, native import and run NOT tested. Virtual controls only; no field I/O. HMI SVG/tag map are design plans.
