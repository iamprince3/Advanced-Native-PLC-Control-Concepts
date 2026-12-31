# Water filtration backwash sequence

Virtual water-filter service sequencing; no valve mapping or physical water-quality claims.

## Stages
- Service demand: FilterNeedsService
- Confirm fictional isolation: IsolationReported
- Observe backwash: BackwashReported
- Confirm rinse: RinseReported

## Verification
{'project': '10_BACKWASH', 'networks': 25, 'scans': 3020, 'comparisons': 36240, 'xsd': 'PASS', 'native': 'NOT RUN', 'output': 'PASS'}

CODESYS XML import candidate only, native import and run NOT tested. Virtual controls only; no field I/O. HMI SVG/tag map are design plans.
