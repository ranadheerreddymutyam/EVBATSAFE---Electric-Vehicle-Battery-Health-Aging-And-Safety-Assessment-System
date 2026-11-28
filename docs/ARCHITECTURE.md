# EV-BATSAFE — Architecture & Layered Design

## 1. System Topology & Separation of Concerns
EV-BATSAFE is built as a strictly decoupled layered system:

```
[ Frontend (React + TypeScript + Tailwind CSS) ]
                    │
                    ▼  (REST API: JSON)
[ FastAPI Layer (Routers & Request Validation) ]
                    │
                    ▼
[ Service Layer (Orchestration, Scenarios, Alert Debounce, Reports) ]
                    │
                    ▼
[ Centralized Engineering Layer (app/engineering/) ]
  - Transparent deterministic formulas
  - Strict sign convention: I > 0 discharge, I < 0 charge
  - Standardized metadata contract: {value, unit, formula, inputs, provenance, model_version}
                    │
                    ▼
[ Data Access Layer (CRUD) ]
                    │
                    ▼
[ SQLite / PostgreSQL Database (SQLAlchemy 2.0 Models) ]
```

## 2. Calculation Integrity Rule
The frontend NEVER re-implements any mathematical formulas. It receives typed responses from the API that include `{value, unit, formula, inputs, provenance, model_version}`, rendering transparent progressive disclosure drawers without client-side formula divergence.
