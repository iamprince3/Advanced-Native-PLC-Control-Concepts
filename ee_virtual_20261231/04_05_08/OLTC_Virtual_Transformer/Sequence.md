# Sequence (simulation only)

```mermaid
flowchart TD
 A[Read virtual inputs] --> B[Live fault checks]
 B --> C{Fault active or latched?}
 C -->|Yes| D[Suppress all virtual commands]
 D --> E[Acknowledge alarm]
 E --> F{Fault clear + enable off + new reset edge?}
 F -->|Yes| A
 F -->|No| D
 C -->|No| G{Enable and stop released?}
 G -->|No| H[Neutral virtual output]
 G -->|Yes| I[Evaluate project decision flags]
 I --> J[Virtual indication only]
 J --> A
```
One-shot simulated increment/decrement requests with synthetic voltage classes, busy flag and virtual endpoint guards. No transformer tap settings, protection, hardware interface or live operation.
