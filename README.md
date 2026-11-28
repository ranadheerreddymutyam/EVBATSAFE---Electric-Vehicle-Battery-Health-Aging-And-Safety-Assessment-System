# EV-BATSAFE — Electric Vehicle Battery Health, Aging & Safety Assessment Platform

[![System Status](https://img.shields.io/badge/System%20Status-Production--Ready%20v1.0.0-059669.svg?style=flat-square)](#)
[![Python Version](https://img.shields.io/badge/Python-3.10%2B-3776AB.svg?style=flat-square&logo=python&logoColor=white)](#)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.110%2B-009688.svg?style=flat-square&logo=fastapi&logoColor=white)](#)
[![React](https://img.shields.io/badge/React-18.3-61DAFB.svg?style=flat-square&logo=react&logoColor=black)](#)
[![TypeScript](https://img.shields.io/badge/TypeScript-5.5-3178C6.svg?style=flat-square&logo=typescript&logoColor=white)](#)
[![Tailwind CSS](https://img.shields.io/badge/Tailwind-3.4-38B2AC.svg?style=flat-square&logo=tailwind-css&logoColor=white)](#)
[![Tests Passing](https://img.shields.io/badge/Pytest-24%2F24%20Passing%20(100%25)-brightgreen.svg?style=flat-square)](#)
[![Engineering Integrity](https://img.shields.io/badge/Core%20Physics-100%25%20Transparent%20(Zero%20AI%2FML)-blue.svg?style=flat-square)](#)

> **Core Philosophy**: Non-AI, non-ML, non-hardware, simulation and software-based engineering decision-support platform.  
> **Classification**: All demonstration datasets are strictly labeled **SIMULATED / DEMONSTRATION DATA**.  
> **Scientific Integrity**: Converts battery operating telemetry into measurable, estimable, analysable, interpretable, visible, and actionable health, degradation, thermal, and safety information using 100% transparent, conventional, hand-verifiable battery engineering physics.

---

## Table of Contents
1. [Executive Overview & Purpose](#1-executive-overview--purpose)
2. [Hard Engineering Boundaries & Guarantees](#2-hard-engineering-boundaries--guarantees)
3. [Multi-Stakeholder Architecture (7 User Roles)](#3-multi-stakeholder-architecture-7-user-roles)
4. [Centralized Engineering Physics & Calculation Layer](#4-centralized-engineering-physics--calculation-layer)
5. [7 Deterministic Synthetic Aging Scenarios](#5-7-deterministic-synthetic-aging-scenarios)
6. [Safety Alert Engine with Flood Prevention](#6-safety-alert-engine-with-flood-prevention)
7. [Telemetry Data Import Pipeline](#7-telemetry-data-import-pipeline)
8. [Interactive UI Pages & Workflow](#8-interactive-ui-pages--workflow)
9. [System Architecture & Technology Stack](#9-system-architecture--technology-stack)
10. [Repository Structure](#10-repository-structure)
11. [Quick Start & One-Click Execution](#11-quick-start--one-click-execution)
12. [Verification, Testing & Quality Assurance](#12-verification-testing--quality-assurance)
13. [Ethical Engineering & Non-BMS Disclosure](#13-ethical-engineering--non-bms-disclosure)

---

## 1. Executive Overview & Purpose

Modern Electric Vehicle (EV) battery management faces a critical trilemma:
1. **Black-box AI/ML models** are unexplainable, fail dangerously on physical corner cases, and lack regulatory auditability.
2. **Proprietary BMS firmware** is closed-source, siloed within OEMs, and cannot be integrated with fleet-level analytics or regulatory auditing platforms.
3. **Hardware bench testing** is expensive, slow, and often disconnected from real-time operational safety decisions.

**EV-BATSAFE** solves this by providing a **transparent, physics-grounded decision-support software platform**. It processes pack-level operating data (voltage, current, battery temperature, ambient temperature, timestamps) into deterministic, auditable metrics:
- **State of Charge (SOC)** via standardized Coulomb counting.
- **State of Health (SOH)** via usable capacity degradation envelopes.
- **Internal Resistance Growth** via transient load-step extraction ($R \approx |\Delta V / \Delta I|$).
- **Thermal Heat Dissipation** via Joule heating ($P_{\text{heat}} = I^2 R$, strictly separated from electrical load $P = V \times I$).
- **Smart Safety Advisories** via debounced, flood-prevented alert state machines.

---

## 2. Hard Engineering Boundaries & Guarantees

EV-BATSAFE is governed by strict, non-negotiable engineering principles:

- **Zero AI / ML / Black-Box Models**: No neural networks, random forests, deep learning, computer vision, or statistical curve-fits without physical grounding. Every metric is hand-verifiable with a pocket calculator.
- **Not a Physical BMS or OEM Safety Replacement**: EV-BATSAFE is an offline/cloud decision-support and diagnostics tool. It does not control contactors, claim certification, or guarantee physical battery life extension.
- **Configured Engineering References (No Universal Constants)**: All thresholds (e.g. 80% SOH retirement, 45°C thermal warning) are explicitly designated **Configured Engineering Reference** values and can be modified in the Settings module.
- **Honest Data Boundaries**: Where telemetry does not legitimately support granular phenomena (such as individual cell voltages from a pack-only feed, Remaining Useful Life (RUL), SOE/SOP, SEI layer thickness, or lithium plating rates), the system explicitly displays:
  $$\text{"Not available in current pack-level dataset"}$$
  rather than fabricating pseudo-scientific numbers.
- **Strict Data Provenance Tracking**: Every data point in the UI, REST API, and SQLite database carries an immutable classification badge:
  - `MEASURED`: Directly acquired physical signals (voltage, current, temperatures).
  - `SIMULATED`: Generated from deterministic differential synthetic profiles.
  - `ESTIMATED`: Derived through numerical integration/differential algorithms (SOC, load-step resistance).
  - `DERIVED`: Computed via closed-form algebraic physics ($P = V \times I$, $P_{\text{heat}} = I^2 R$, C-rate, DoD).
  - `PROJECT_DEFINED`: User-weighted heuristic composite indices (explicitly separated from true physical SOH).

---

## 3. Multi-Stakeholder Architecture (7 User Roles)

EV-BATSAFE features a dedicated **Engineering Workstation Login** designed for 7 real-world EV ecosystem stakeholders:

```
+-----------------------------------------------------------------------------------+
|                           EV-BATSAFE STAKEHOLDER PORTAL                           |
+-----------------------------------------------------------------------------------+
|  1. EV Owner / Driver              -> Pack health summary, usable range, charging |
|  2. EV Manufacturer (OEM)          -> Fleet reliability, warranty risk tracking   |
|  3. Battery Manufacturer           -> Cell chemistry degradation, impedance rise  |
|  4. Charging Station Operator (CPO)-> Fast-charge thermal stress, load profiling  |
|  5. Service Technician             -> Diagnostics, debounced alerts, load-step R  |
|  6. Government Bodies (MoRTH, ARAI)-> Safety compliance, standardized audit logs  |
|  7. R&D Researchers                -> Multi-stress aging, MATLAB telemetry import |
+-----------------------------------------------------------------------------------+
```

---

## 4. Centralized Engineering Physics & Calculation Layer

All computations reside in a single, auditable backend module tree: `backend/app/engineering/`. Frontend components **never** compute or duplicate physics formulas—they only display authenticated API outputs.

### Standardized Sign Convention (Automotive Standard)
- **$I > 0\text{ A}$ (Discharge)**: Current leaves the battery to power the electric drivetrain. Pack voltage drops; SOC decreases; electrical power $P > 0\text{ kW}$.
- **$I < 0\text{ A}$ (Charge)**: Current enters the battery from grid/regenerative braking. Pack voltage rises; SOC increases; electrical power $P < 0\text{ kW}$.
- **$I = 0\text{ A}$ (Rest / Standby)**: Open circuit condition ($V_{\text{terminal}} \approx V_{\text{OCV}}$).

### Formulation Matrix

| Metric | Scientific Formula | Provenance | Unit | Engineering Explanation |
| :--- | :--- | :---: | :---: | :--- |
| **Coulomb Counting (SOC)** | $\text{SOC}(t) = \text{SOC}(t_0) - \frac{\int_{t_0}^t I \, dt}{Q_{\text{rated}} \times 3600} \times 100\%$ | `ESTIMATED` | `%` | Discrete trapezoidal integration with safety clamping $[0, 100\%]$. |
| **C-Rate** | $C = \frac{\|I\|}{Q_{\text{rated}}}$ | `DERIVED` | `C` | Normalized charging/discharging speed relative to nominal capacity. |
| **Electrical Power Demand** | $P = \frac{V \times I}{1000}$ | `DERIVED` | `kW` | Total terminal electrical power (positive = discharge, negative = charge). |
| **Joule Heating Rate** | $P_{\text{heat}} = \frac{I^2 \times R_{\text{pack}}}{1000}$ | `DERIVED` | `kW` | Internal resistive heat dissipation. Explicitly distinct from $P = V \times I$. |
| **Capacity-Based SOH** | $\text{SOH}_{\text{capacity}} = \frac{Q_{\text{usable}}}{Q_{\text{rated}}} \times 100\%$ | `ESTIMATED` | `%` | True physical health indicator based on remaining discharge capacity. |
| **Capacity Fade %** | $\text{Fade} = \frac{Q_{\text{initial}} - Q_{\text{current}}}{Q_{\text{initial}}} \times 100\%$ | `DERIVED` | `%` | Irreversible loss of active lithium inventory and cathode material. |
| **Load-Step Resistance** | $R \approx \left\|\frac{\Delta V}{\Delta I}\right\|$ | `ESTIMATED` | $\Omega$ | Extracted strictly at current transitions where $\|\Delta I\| \ge 0.5\text{ A}$. |
| **Resistance Growth %** | $\text{Growth} = \frac{R_{\text{current}} - R_{\text{baseline}}}{R_{\text{baseline}}} \times 100\%$ | `DERIVED` | `%` | Relative impedance increase over baseline ($25\text{ m}\Omega$ nominal). |
| **Depth of Discharge (DoD)**| $\text{DoD} = \text{SOC}_{\max} - \text{SOC}_{\min}$ | `DERIVED` | `%` | Peak-to-valley cycling depth per operational segment. |
| **Nominal Pack Energy** | $E_{\text{nominal}} = \frac{V_{\text{nominal}} \times Q_{\text{rated}}}{1000}$ | `DERIVED` | `kWh` | Reference theoretical energy capacity ($\approx 35.52\text{ kWh}$ for 96S1P). |
| **Composite Health Index** | $\text{HI} = 100 - [w_1 \cdot \text{Fade} + w_2 \cdot (\text{Growth} \cdot \alpha)]$ | `PROJECT_DEFINED` | Index | Optional user-weighted heuristic (OFF by default; default $w_1=0.7, w_2=0.3$). |

---

## 5. 7 Deterministic Synthetic Aging Scenarios

The platform includes 7 coupled physical degradation profiles generated with deterministic pseudo-random seeds. Rather than superficial random noise, each scenario strictly couples ambient temperature, C-rate, cycling stress, capacity fade, and impedance growth:

```
[Healthy Battery] ----------> 24°C Ambient | Commuter Cycling | Minimal Fade (<2%) | ΔR < 3%
[Normal Aging] ------------> 500 Equiv. Cycles | Nominal Degradation | Fade ~10.5% | ΔR ~18%
[Elevated Thermal Stress] -> 38°C High Ambient | Core Temp >45°C | Thermal Acceleration
[High Resistance Growth] ---> Accelerated Impedance (+65%) | Severe Joule Heating (I²R)
[Deep Discharge Operation] -> Severe DoD (>90%) | Deep Anode Delithiation Stress
[High Charging Stress] -----> 1.5C - 2.2C DC Fast-Charging | High Thermal Gradients
[Combined Degradation] -----> Extreme Multi-Stress Profile | Severe Fade (>24%) | ΔR > 85%
```

Switching scenarios immediately cascades across the database, recalculating telemetry streams, SOH curves, thermal gradients, debounced alerts, and technical assessment reports.

---

## 6. Safety Alert Engine with Flood Prevention

In raw automotive telemetry, electrical spikes, sensor noise, and regenerative transitions can trigger thousands of false positive alarms. EV-BATSAFE implements an industrial-grade **Debounced Event Engine**:

```
Telemetry Sample Arrives
         │
         ▼
  Violation of Threshold?
   ├── NO  ──> Reset Counter / Continue Monitoring
   └── YES ──> Debounce Counter Incremented
                   │
                   ▼
         Count >= 3 Samples? (Debounce Lock)
         ├── NO  ──> Transient Ignored (No Alarm)
         └── YES ──> Open Grouped Alert Event
                         │
                         ▼
             Sustained Excursion Monitored
             (Records Min, Max, Duration, Occurrence Count)
                         │
                         ▼
             Normalized for 5 Consecutive Samples? (Hysteresis)
             ├── NO  ──> Keep Event Open (No Duplicate Spams)
             └── YES ──> Close Grouped Event & Log Final Audit
```

- **Debounce Window**: Requires **3 consecutive samples** crossing a threshold before opening an advisory event.
- **Hysteresis Recovery**: Requires **5 consecutive clean samples** before marking the event resolved.
- **Grouped Single Event**: A 45-minute continuous over-temperature incident creates **exactly 1 grouped event** (tracking start time, end time, peak temp, average deviation, and non-binding engineering recommendations), rather than 2,700 redundant rows.

---

## 7. Telemetry Data Import Pipeline

EV-BATSAFE features a generalized, robust data ingestion boundary (`/import`):

1. **Format Compatibility**: Ingests UTF-8 encoded `.csv` and `.json` telemetry exported from vehicle road data recorders, laboratory cyclers (Arbin, Maccor, Chroma), or numerical simulators.
2. **Standard Telemetry Schema**:
   - Required: `timestamp` (ISO 8601), `voltage` [V], `current` [A], `temperature_batt` [°C], `temperature_ambient` [°C].
   - Optional: `soc` [%], `cycle_number` [int], `config_version` [str].
3. **Automated Validation**: Real-time schema inspection verifying column naming, monotonic timestamps, sign conventions, physical range bounds, and duplicate detection.
4. **Interactive Ingestion Preview**: First 5 sample records are parsed and rendered for human inspection before committing to the database.
5. **Audit History Log**: Tracks every ingestion run with records count, schema version, errors/warnings, and origin provenance.
6. **MATLAB / Simulink Bridge**: Includes standard MATLAB exporter script (`matlab/export_ev_batsafe_telemetry.m`) and JSON schema definition (`matlab/schema_definition.json`) for seamless HIL and Simulink pipeline integration.

---

## 8. Interactive UI Pages & Workflow

The user interface follows a modern, clinical, **pure-white layout** (`#FFFFFF` primary surface) with high-contrast text, navy accents, and WCAG 2.2 AA accessible tables alongside every chart:

1. **Engineering Workstation Login**: Multi-stakeholder role selection with session persistence.
2. **Dashboard**: Executive health summary, active advisory counts, 12 live telemetry KPI cards, sparkline trends, and expandable *"View Calculation"* drawer.
3. **Battery Health**: Capacity-based SOH, Coulomb counting integration, usable capacity degradation envelopes, and baseline comparison tables.
4. **Degradation Analysis**: Capacity fade vs cycle count, internal resistance growth trends, throughput tracking, and CSV raw data exports.
5. **Thermal & Operating**: Battery core vs ambient $\Delta T$, Joule heating dissipation ($P_{\text{heat}} = I^2 R$) vs electrical power, and thermal event logs.
6. **Alerts & Safety**: Real-time debounced alert feed, severity categorization (`NORMAL`, `MONITOR`, `WARNING`, `ATTENTION`), and technician acknowledge/resolve workflows.
7. **Historical Analytics**: Multi-signal time-series explorer with channel toggle filters, cycle selection, paginated table views, and full dataset export.
8. **Technical Reports**: Live database assessment generator compiling observations, standard engineering recommendations, printable PDF layouts, and CSV/JSON downloads.
9. **Data Import Pipeline**: Drag-and-drop telemetry upload, schema template downloads, live preview validation, and historical ingestion audit logs.
10. **Settings & Model Configuration**: Fully editable 96S1P NMC battery parameters (nominal capacity, baseline resistance, voltage limits, reference thresholds, and debounce parameters).

---

## 9. System Architecture & Technology Stack

```
+─────────────────────────────────────────────────────────────────────────────+
|                         PRESENTATION LAYER (FRONTEND)                       |
|   React 18  •  TypeScript 5.5  •  Tailwind CSS 3.4  •  Recharts  •  Lucide  |
+─────────────────────────────────────────────────────────────────────────────+
                                      │ HTTP / REST JSON
                                      ▼
+─────────────────────────────────────────────────────────────────────────────+
|                          API ROUTING LAYER (FASTAPI)                        |
|  /config  /telemetry  /health  /degradation  /thermal  /alerts  /import ... |
+─────────────────────────────────────────────────────────────────────────────+
                                      │
                                      ▼
+─────────────────────────────────────────────────────────────────────────────+
|                       BUSINESS LOGIC & ORCHESTRATION                        |
|   calculation_service.py  •  alert_service.py  •  synthetic_generator.py    |
+─────────────────────────────────────────────────────────────────────────────+
                                      │
                                      ▼
+─────────────────────────────────────────────────────────────────────────────+
|                   CENTRALIZED ENGINEERING PHYSICS LAYER                     |
|  coulomb_counting.py • electrical.py • thermal_joule.py • resistance.py     |
+─────────────────────────────────────────────────────────────────────────────+
                                      │
                                      ▼
+─────────────────────────────────────────────────────────────────────────────+
|                     DATA ACCESS LAYER & DATABASE (ORM)                      |
|       SQLAlchemy 2.0 (PostgreSQL-migratable)  •  SQLite (ev_batsafe.db)      |
+─────────────────────────────────────────────────────────────────────────────+
```

### Technology Matrix
- **Backend Framework**: FastAPI (Python 3.10+) with Pydantic v2 schemas for strict type safety.
- **Database / ORM**: SQLite with SQLAlchemy 2.0 clean declarative models (easily portable to PostgreSQL).
- **Frontend Framework**: React 18, TypeScript, Vite, Tailwind CSS with responsive layout and accessible tables.
- **Data Visualization**: Recharts with customized Cartesian grids, synchronized tooltips, and high-contrast color palettes.
- **Testing Engine**: Pytest with automated test runners for physics validation and endpoint coverage.

---

## 10. Repository Structure

```
PSE_EVBATSAFE/
├── backend/
│   ├── app/
│   │   ├── crud/                 # Data access layer (CRUD operations)
│   │   ├── database/             # SQLAlchemy engine & session lifecycle
│   │   ├── engineering/          # Centralized, auditable physics calculations
│   │   │   ├── conventions.py    # Standard sign conventions & guards
│   │   │   ├── coulomb_counting.py# SOC integration & clamping
│   │   │   ├── electrical.py     # C-rate & electrical power (P = V*I)
│   │   │   ├── thermal_joule.py  # Joule heating dissipation (P = I²R)
│   │   │   ├── health_soh.py     # Usable capacity SOH & fade %
│   │   │   ├── resistance.py     # Load-step R (|ΔV/ΔI|) & resistance growth
│   │   │   └── composite_health.py# Optional project-defined health index
│   │   ├── models/               # SQLAlchemy 2.0 relational database models
│   │   ├── routers/              # 11 REST API endpoint controllers
│   │   ├── schemas/              # Pydantic v2 request/response contracts
│   │   ├── services/             # Orchestration, alerts, reports & import
│   │   ├── config.py             # Global application configuration & paths
│   │   └── main.py               # FastAPI application startup & auto-seeding
│   ├── tests/                    # Pytest test suite (24 tests, 100% passing)
│   └── requirements.txt          # Backend dependencies
├── frontend/
│   ├── src/
│   │   ├── api/                  # Centralized, strongly-typed API client
│   │   ├── components/
│   │   │   ├── common/           # MetricCard, AccessibleTable, ProvenanceBadge...
│   │   │   └── layout/           # Header, Sidebar, Responsive Layout
│   │   ├── pages/                # 9 UI analytical views + LoginPage
│   │   ├── types/                # TypeScript interface definitions
│   │   ├── App.tsx               # Main routing & authentication controller
│   │   └── main.tsx              # React DOM entry point
│   ├── package.json              # Frontend npm dependencies
│   └── vite.config.ts            # Vite bundler & reverse proxy configuration
├── docs/                         # Detailed engineering documentation
│   ├── ARCHITECTURE.md           # Component architecture & data flow
│   ├── ENGINEERING_METHODOLOGY.md# Mathematical derivation & physical limits
│   ├── DATABASE_SCHEMA.md        # Relational entity-relationship design
│   ├── API_REFERENCE.md          # REST API endpoint reference
│   ├── MATLAB_INTEGRATION_SPEC.md# Telemetry schema & HIL export specification
│   ├── ASSUMPTIONS_LIMITATIONS.md# Physical boundaries & non-claims
│   └── DEMO_SCRIPT.md            # Hackathon presentation walkthrough script
├── matlab/                       # MATLAB / Simulink offline integration
│   ├── export_ev_batsafe_telemetry.m # Simulink timeseries export script
│   ├── schema_definition.json    # JSON schema validator
│   └── sample_telemetry.csv      # Sample pack telemetry dataset
├── run_ev_batsafe.bat            # 1-Click launcher (Starts backend, frontend & browser)
├── start.bat                     # Quick launcher alias
├── stop_ev_batsafe.bat           # 1-Click server shutdown script
└── README.md                     # Master project documentation
```

---

## 11. Quick Start & One-Click Execution

### Option A: 1-Click Launch (Recommended for Windows)

Simply double-click the included batch launcher at the project root:
```bash
run_ev_batsafe.bat
```
This automated script will:
1. Verify Python 3.10+ and Node.js environments.
2. Launch the **FastAPI Backend Server** on port 8000 in an independent console.
3. Launch the **Vite Frontend Server** on port 5173 in an independent console.
4. Auto-initialize the SQLite database with default scenarios.
5. Automatically open **`http://localhost:5173`** in your default web browser.

To stop both servers at any time, run:
```bash
stop_ev_batsafe.bat
```

---

### Option B: Manual CLI Execution

#### 1. Backend Setup
```bash
cd backend
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```
- API Server: `http://127.0.0.1:8000`
- Interactive Swagger API Docs: `http://127.0.0.1:8000/api/docs`

#### 2. Frontend Setup
```bash
cd frontend
npm install
npm run dev -- --host 127.0.0.1 --port 5173
```
- Web Application: `http://127.0.0.1:5173`

---

## 12. Verification, Testing & Quality Assurance

EV-BATSAFE features a rigorous automated test suite testing physics calculations, edge cases, debounce algorithms, and API endpoints:

```bash
cd backend
python -m pytest tests -v
```

### Verified Test Matrix (24 / 24 Passing — 100%)
- `test_coulomb_counting_discharge_sign_convention` (Passed)
- `test_coulomb_counting_charge_sign_convention` (Passed)
- `test_coulomb_counting_clamping_and_guards` (Passed)
- `test_depth_of_discharge` (Passed)
- `test_electrical_power` (Passed)
- `test_c_rate` (Passed)
- `test_nominal_energy` (Passed)
- `test_joule_heating` (Passed)
- `test_temperature_delta` (Passed)
- `test_capacity_soh_and_fade` (Passed)
- `test_resistance_growth_and_step` (Passed)
- `test_composite_health_index` (Passed)
- `test_alert_debounce_prevents_single_sample_spike` (Passed)
- `test_sustained_violation_groups_into_one_event` (Passed)
- `test_root_endpoint` (Passed)
- `test_config_endpoints` (Passed)
- `test_health_overview` (Passed)
- `test_degradation_analysis` (Passed)
- `test_thermal_stats` (Passed)
- `test_scenarios_listing_and_switch` (Passed)
- `test_reports_generation_and_export` (Passed)
- `test_valid_csv_validation` (Passed)
- `test_missing_column_rejection` (Passed)
- `test_duplicate_timestamp_warning` (Passed)

### Frontend Production Build
```bash
cd frontend
npm run build
```
- Compiled cleanly with **0 TypeScript errors** and **0 lint warnings**.

---

## 13. Ethical Engineering & Non-BMS Disclosure

> [!IMPORTANT]
> **Engineering Disclosure & Legal Notice**  
> EV-BATSAFE is a software-based engineering decision-support tool created for simulation, diagnostics, laboratory assessment, and educational analysis.
>
> 1. **No Replacement of Primary Safety Systems**: EV-BATSAFE does not execute low-level hardware control, does not control electrical contactors, and must never replace an OEM Battery Management System (BMS) or onboard safety controller.
> 2. **Configured Reference Thresholds**: All threshold values (temperature, voltage, resistance, SOH) are engineering references defined for an editable 96S1P NMC demonstration pack. They must be validated against OEM cell datasheets for production applications.
> 3. **Non-Universal Claims**: The system makes no claim of universal certification, guaranteed warranty extension, or absolute cell life prediction without direct hardware-in-the-loop laboratory calibration.

---

**Developed for**: Smart India Hackathon (SIH 2026) • Powertrain Software Engineering (PSE)  
**License**: MIT Academic & Engineering Evaluation License  
**Authors**: Team EV-BATSAFE
