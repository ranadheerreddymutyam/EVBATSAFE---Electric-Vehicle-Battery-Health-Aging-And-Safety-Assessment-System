# EV-BATSAFE — Centralized Engineering Methodology & Formulas

## 1. Sign Convention & Physical Boundaries
- **Discharge ($I > 0$ A)**: Electrical energy flows from the pack to external vehicle loads. $\text{SOC}$ decreases.
- **Charge ($I < 0$ A)**: Electrical energy flows from external sources (charger, regenerative braking) into the pack. $\text{SOC}$ increases.
- **Rest ($I = 0$ A)**: Terminal voltage equals open circuit voltage ($V = V_{\text{OCV}}$).

## 2. Mathematical Formulations

### 2.1 Coulomb Counting Discrete Integration
$$\text{SOC}(t_k) = \text{SOC}(t_{k-1}) - \frac{I(t_k) \cdot \Delta t}{Q_{\text{rated}} \times 3600} \times 100\%$$
- **Inputs**: $\text{SOC}_{\text{prev}}$ (%), $I$ (A), $\Delta t$ (s), $Q_{\text{rated}}$ (Ah).
- **Physical Clamping**: Enforced strictly to $[0.0, 100.0]\%$.
- **Provenance**: `ESTIMATED`.

### 2.2 Capacity-Based State of Health (SOH)
$$\text{SOH}_{\text{capacity}} = \frac{Q_{\text{usable}}}{Q_{\text{rated}}} \times 100\%$$
- **Provenance**: `ESTIMATED`.

### 2.3 Capacity Fade Percentage
$$\text{CapacityFade} = \frac{Q_{\text{initial}} - Q_{\text{current}}}{Q_{\text{initial}}} \times 100\%$$
- **Provenance**: `DERIVED`.

### 2.4 Electrical Power vs. Joule Dissipation
- **Electrical Power**: $P = \frac{V \times I}{1000}$ [kW] (`DERIVED`)
- **Joule Dissipation**: $P_{\text{heat}} = \frac{I^2 \times R}{1000}$ [kW] (`DERIVED`)
*Note: In UI and analytics, electrical power and thermal Joule heating are explicitly distinguished.*

### 2.5 Load-Step Internal Resistance Estimation
$$R \approx \left|\frac{\Delta V}{\Delta I}\right| \quad [\Omega]$$
- Computed at current transitions where $|\Delta I| \ge 0.5\text{ A}$.
- **Resistance Growth %**: $\text{ResistanceGrowth} = \frac{R_{\text{current}} - R_{\text{baseline}}}{R_{\text{baseline}}} \times 100\%$
- **Resistance Increase ($\Delta R$)**: $\Delta R = R_{\text{current}} - R_{\text{baseline}}$ [$\Omega$]

### 2.6 Project-Defined Composite Battery Health Index
$$\text{HealthIndex} = 100 - [w_1 \times \text{CapacityFade} + w_2 \times (\text{ResistanceGrowth} \times \alpha)]$$
- **Defaults**: $w_1 = 0.7$, $w_2 = 0.3$, $\alpha = 1.0$ ($w_1 + w_2 = 1.0$).
- **Provenance**: `PROJECT_DEFINED`.
- **CRITICAL**: Never labeled as "SOH"; always badged as *"PROJECT-DEFINED COMPOSITE BATTERY HEALTH INDEX"*.
