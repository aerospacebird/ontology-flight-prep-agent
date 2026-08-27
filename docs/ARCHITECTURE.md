# AeroPrep Architecture

## Overview
Ontology-Native Flight Preparation Agent for pre-flight briefing support.

```
[User / Streamlit UI]
        │
        ▼
[Agent Runtime – LangGraph]
  collect → fetch_data → risk → briefing → final
        │
        ├── weather_client  → NOAA METAR
        ├── notam_client    → sample / future live API
        ├── performance     → heuristic fuel estimate
        └── constraints     → Ontology rule engine
                │
                ▼
        [RiskAssessment + appliedConstraints]
                │
                ▼
        [Briefing + Go/Conditional/No-Go]
```

## Ontology
- File: `ontology/aviation_flight_prep.ttl` (OWL/Turtle)
- Concepts: Flight, Aircraft, Pilot, Airport, Weather, NOTAM, PAVE, IMSAFE, MEL, Alternate, Fuel, Contingency, …

## Constraint Engine (executable rules)
| Rule ID | Trigger | Effect |
|---------|---------|--------|
| HighRunwayNOTAM | High severity runway NOTAM | +score, Conditional+ |
| IMSAFE_Required | IMSAFE not completed | Conditional forced |
| {leg}_IFR / MVFR | Flight category | +score |
| InsufficientFuelMargin | Fuel on board < required×1.05 | +score, Conditional |
| AlternateRequired | Dest High RWY NOTAM or IFR/LIFR | +score, Alternate YES |

## Versions
- v2: LangGraph + samples
- v3: Live weather + constraints
- v4: NOTAM + fuel + full integration (current)

## Safety
Support tool only. Not for operational dispatch. PIC retains final authority.
