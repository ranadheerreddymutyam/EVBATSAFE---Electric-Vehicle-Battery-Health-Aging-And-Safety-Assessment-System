# EV-BATSAFE — Database Schema Specification

Built using SQLAlchemy 2.0 with clean, PostgreSQL-migratable types and SQLite default file backing.

## Entity Relational Structure

### 1. `battery_config`
- `id` (INTEGER, PK)
- `config_version` (VARCHAR, UNIQUE)
- `pack_name` (VARCHAR)
- `chemistry` (VARCHAR)
- `series_cells` (INTEGER)
- `parallel_strings` (INTEGER)
- `rated_capacity_ah` (FLOAT)
- `nominal_cell_voltage_v` (FLOAT)
- `min_cell_voltage_v` (FLOAT)
- `max_cell_voltage_v` (FLOAT)
- `nominal_pack_voltage_v` (FLOAT)
- `baseline_resistance_ohm` (FLOAT)
- `model_assumptions` (TEXT)
- `provenance` (VARCHAR)
- `is_active` (BOOLEAN)

### 2. `threshold_config`
- `id` (INTEGER, PK)
- `parameter_name` (VARCHAR, UNIQUE)
- `display_name` (VARCHAR)
- `unit` (VARCHAR)
- `normal_min`, `normal_max` (FLOAT)
- `monitor_min`, `monitor_max` (FLOAT)
- `warning_min`, `warning_max` (FLOAT)
- `attention_min`, `attention_max` (FLOAT)
- `provenance` (VARCHAR)

### 3. `telemetry`
- `id` (INTEGER, PK)
- `timestamp` (DATETIME, INDEX)
- `voltage_v` (FLOAT)
- `current_a` (FLOAT)
- `temperature_batt_c` (FLOAT)
- `temperature_ambient_c` (FLOAT)
- `soc_percent` (FLOAT)
- `power_kw` (FLOAT)
- `c_rate` (FLOAT)
- `joule_heating_kw` (FLOAT)
- `delta_t_c` (FLOAT)
- `cycle_number` (INTEGER)
- `scenario_id` (VARCHAR, INDEX)
- `provenance` (VARCHAR)

### 4. `cycle_data`
- `id` (INTEGER, PK)
- `cycle_number` (INTEGER, INDEX)
- `scenario_id` (VARCHAR, INDEX)
- `usable_capacity_ah` (FLOAT)
- `soh_capacity_percent` (FLOAT)
- `capacity_fade_percent` (FLOAT)
- `internal_resistance_ohm` (FLOAT)
- `resistance_growth_percent` (FLOAT)
- `dod_percent` (FLOAT)
- `energy_throughput_kwh` (FLOAT)
- `ah_throughput` (FLOAT)

### 5. `alert_events`
- `id` (INTEGER, PK)
- `event_id` (VARCHAR, UNIQUE)
- `parameter` (VARCHAR)
- `severity` (VARCHAR)
- `status` (VARCHAR)
- `start_time`, `end_time` (DATETIME)
- `duration_seconds` (INTEGER)
- `occurrence_count` (INTEGER)
- `min_observed_value`, `max_observed_value` (FLOAT)
- `threshold_value`, `deviation` (FLOAT)
- `engineering_explanation` (TEXT)
- `recommended_consideration` (TEXT)

### 6. `thermal_events`
- `id` (INTEGER, PK)
- `event_id` (VARCHAR, UNIQUE)
- `peak_temperature_c`, `peak_delta_t_c` (FLOAT)
- `peak_joule_heating_kw` (FLOAT)

### 7. `reports`
- `id` (INTEGER, PK)
- `report_id` (VARCHAR, UNIQUE)
- `header_notice` (VARCHAR, DEFAULT 'PROTOTYPE ENGINEERING ASSESSMENT')
- `summary_data` (JSON)
- `observations_json` (JSON)
- `recommendations_json` (JSON)
