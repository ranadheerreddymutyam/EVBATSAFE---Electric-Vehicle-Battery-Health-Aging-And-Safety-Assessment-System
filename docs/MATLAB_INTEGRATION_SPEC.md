# EV-BATSAFE — MATLAB / Simulink Import Boundary Specification

## 1. Import Boundary Architecture
EV-BATSAFE maintains a clean, secure, offline import boundary:
- The web frontend **never** invokes MATLAB binaries directly.
- All simulation data enters via the standardized CSV/JSON upload pipeline (`POST /api/import/preview` and `POST /api/import/execute`).

## 2. Standard Telemetry Export Schema (`1.0.0-MATLAB-SCHEMA`)

| Column Name | Data Type | Unit | Sign / Range | Required? | Description |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `timestamp` | String (ISO 8601) | - | e.g. `2026-09-21T10:00:00` | **Yes** | UTC sample timestamp |
| `voltage` | Float | Volts [V] | $> 0$ | **Yes** | Total series string voltage |
| `current` | Float | Amperes [A] | $I > 0$ disch, $I < 0$ charge | **Yes** | Signed pack current |
| `temperature_batt` | Float | Celsius [°C] | $-40.0$ to $+120.0$ | **Yes** | Core/casing pack temp |
| `temperature_ambient`| Float | Celsius [°C] | $-40.0$ to $+80.0$ | **Yes** | Ambient air temp |
| `soc` | Float | Percentage [%]| $0.0$ to $100.0$ | Optional | Pre-estimated SOC |
| `cycle_number` | Integer | - | $\ge 1$ | Optional | Cycle sequence number |

## 3. MATLAB Exporter Script (`matlab/export_ev_batsafe_telemetry.m`)
Use the included MATLAB function in `matlab/` to export workspace or Simulink timeseries data:
```matlab
% Example MATLAB usage:
sim_time = out.tout;
V = out.pack_voltage;
I = out.pack_current;
T_batt = out.temp_batt;
T_amb = out.temp_amb;

export_ev_batsafe_telemetry(sim_time, V, I, T_batt, T_amb, [], 'simulink_export.csv');
```
