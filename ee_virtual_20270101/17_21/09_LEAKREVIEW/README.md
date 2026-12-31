# Virtual manifold leak-review workflow

Purely virtual normalized fixture observations. No pressure values, gas actuation, procedures or real leak certification.

## Stages
- Identify classroom fixture: FixturePresent
- Confirm simulated setup: FixtureReady
- Capture fictional observation: StableSample
- Acknowledge result: ReviewAck

## Verification
{'project': '09_LEAKREVIEW', 'networks': 25, 'scans': 3020, 'comparisons': 36240, 'xsd': 'PASS', 'native': 'NOT RUN', 'output': 'PASS'}

CODESYS XML import candidate only, native import and run NOT tested. Virtual controls only; no field I/O. HMI SVG/tag map are design plans.
