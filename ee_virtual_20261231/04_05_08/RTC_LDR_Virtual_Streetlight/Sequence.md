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
Synthetic RTC/LDR flags, auto agreement, manual request and fault-priority supervisory behavior. No live street-light wiring, electrical protection or feeder deployment.
