# Clarifier sludge extraction sequence

Virtual clarifier sequence to coordinate extraction and flush; no real wastewater actuation.

## Stages
- Check sludge level: LevelPermitted
- Collector ready: CollectorReady
- Extraction confirmation: SludgeReported
- Flush verification: FlushComplete

## Verification
{'project': '07_CLARIFIER', 'networks': 25, 'scans': 3020, 'comparisons': 36240, 'xsd': 'PASS', 'native': 'NOT RUN', 'output': 'PASS'}

CODESYS XML import candidate only, native import and run NOT tested. Virtual controls only; no field I/O. HMI SVG/tag map are design plans.
