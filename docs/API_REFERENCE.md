# EV-BATSAFE — REST API Reference

All API routes are served under `/api` prefix and return JSON conforming to standard `APIResponse<T>` schema:
```json
{
  "status": "success",
  "data": { ... },
  "meta": {
    "timestamp": "2026-09-21T18:00:00Z",
    "model_version": "1.0.0-PROTOTYPE",
    "config_version": "v1.0-NMC-96S",
    "scenario_id": "normal_aging",
    "data_classification": "SIMULATED / DEMONSTRATION DATA",
    "legal_notice": "Non-binding engineering decision-support tool. Not a BMS replacement. Configured Engineering Reference."
  }
}
```

## Endpoints

### 1. Configuration & Settings
- `GET /api/config`: Retrieves active 96S1P battery configuration.
- `PUT /api/config`: Updates pack configuration parameters.
- `GET /api/settings/thresholds`: Retrieves all configured reference thresholds.
- `PUT /api/settings/thresholds/{param}`: Updates specific threshold bounds.
- `GET /api/settings/model`: Retrieves debounce/hysteresis and composite index configuration.
- `PUT /api/settings/model`: Updates model and alert engine parameters.

### 2. Battery Health & Telemetry
- `GET /api/health/overview`: Main dashboard headline, indicators, and statuses.
- `GET /api/health/estimate`: Point-in-time capacity SOH and resistance growth.
- `GET /api/telemetry/latest`: Latest raw time-series reading.
- `GET /api/telemetry/history`: Filtered and paginated time-series telemetry.
- `GET /api/telemetry/cycles`: Complete cycle-by-cycle summary history.

### 3. Degradation & Thermal Analysis
- `GET /api/degradation/analysis`: Full degradation history, metrics, and throughput.
- `GET /api/thermal/stats`: Thermal statistics, current ΔT, and peak Joule heating.
- `GET /api/thermal/events`: Log of detected thermal excursion events.

### 4. Alerts & Safety
- `GET /api/alerts`: Filtered grouped alert events (status, severity, parameter).
- `POST /api/alerts/{event_id}/action`: Acknowledge or resolve an active event.

### 5. Historical Analytics & Export
- `GET /api/analytics/query`: Multi-signal time-series query with pagination.
- `GET /api/analytics/export/csv`: Stream downloadable CSV containing all signals.

### 6. Reports & MATLAB Import
- `POST /api/reports/generate`: Generates live Technical Assessment Report.
- `GET /api/reports`: Lists all generated assessments.
- `GET /api/reports/{id}/export/html`: Formatted printable HTML/PDF report.
- `GET /api/reports/{id}/export/csv`: Assessment metrics table in CSV.
- `POST /api/import/preview`: Previews and validates uploaded CSV/JSON telemetry.
- `POST /api/import/execute`: Ingests validated data and triggers alert evaluation.
- `GET /api/import/template/csv`: Downloads sample CSV.
- `GET /api/import/template/schema`: Downloads JSON Schema definition.

### 7. Scenarios
- `GET /api/scenarios`: Lists all 7 deterministic synthetic scenarios.
- `POST /api/scenarios/switch`: Switches scenario, wipes prior data, and regenerates.
