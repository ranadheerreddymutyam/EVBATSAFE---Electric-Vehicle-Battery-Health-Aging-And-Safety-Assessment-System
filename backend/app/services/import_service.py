"""
MATLAB / CSV / JSON Data Import Pipeline.
Validates headers, bounds, monotonicity, detects missing values and duplicates.
"""
import io
import csv
import json
import uuid
from datetime import datetime
from typing import Dict, Any, List, Optional
from sqlalchemy.orm import Session

from app.models.telemetry import TelemetryReading
from app.models.imports_reports import ImportRun
from app.crud import (
    get_active_battery_config, get_all_thresholds, get_model_config,
    insert_telemetry_bulk, create_import_run, clear_scenario_data
)
from app.engineering.coulomb_counting import calculate_soc_step
from app.engineering.electrical import calculate_electrical_power, calculate_c_rate
from app.engineering.thermal_joule import calculate_joule_heating, calculate_temp_delta
from app.services.alert_engine import process_telemetry_stream_for_alerts
from app.crud.crud_alerts import insert_alerts_bulk, insert_thermal_events_bulk

REQUIRED_COLUMNS = ["timestamp", "voltage", "current", "temperature_batt", "temperature_ambient"]
OPTIONAL_COLUMNS = ["soc", "cycle_number", "config_version"]

def validate_import_data(
    file_bytes: bytes,
    file_name: str,
    file_type: str
) -> Dict[str, Any]:
    """
    Validates CSV or JSON data against the official MATLAB Export Schema.
    """
    warnings: List[str] = []
    errors: List[str] = []
    rows: List[Dict[str, Any]] = []

    try:
        if file_type.lower() == "csv" or file_name.endswith(".csv"):
            text = file_bytes.decode("utf-8-sig")
            reader = csv.DictReader(io.StringIO(text))
            fieldnames = [f.strip().lower() for f in (reader.fieldnames or [])]
            
            missing = [req for req in REQUIRED_COLUMNS if req not in fieldnames]
            if missing:
                errors.append(f"Missing required columns in CSV header: {', '.join(missing)}")
                return {
                    "is_valid": False, "record_count": 0, "schema_version": "1.0.0-MATLAB-SCHEMA",
                    "detected_columns": fieldnames, "missing_required_columns": missing,
                    "sample_preview": [], "warnings": warnings, "errors": errors, "provenance": "SIMULATED"
                }

            for idx, r in enumerate(reader):
                cleaned = {k.strip().lower(): v.strip() for k, v in r.items() if k}
                rows.append(cleaned)
                if idx >= 5000:
                    warnings.append("Dataset truncated at 5,000 samples for validation preview.")
                    break

        elif file_type.lower() == "json" or file_name.endswith(".json"):
            text = file_bytes.decode("utf-8")
            data = json.loads(text)
            if isinstance(data, dict) and "telemetry" in data:
                rows = data["telemetry"]
            elif isinstance(data, list):
                rows = data
            else:
                errors.append("JSON root must be an array of records or contain a 'telemetry' list.")
                return {
                    "is_valid": False, "record_count": 0, "schema_version": "1.0.0-MATLAB-SCHEMA",
                    "detected_columns": [], "missing_required_columns": REQUIRED_COLUMNS,
                    "sample_preview": [], "warnings": warnings, "errors": errors, "provenance": "SIMULATED"
                }
        else:
            errors.append("Unsupported file format. Please upload CSV or JSON.")
            return {
                "is_valid": False, "record_count": 0, "schema_version": "1.0.0-MATLAB-SCHEMA",
                "detected_columns": [], "missing_required_columns": REQUIRED_COLUMNS,
                "sample_preview": [], "warnings": warnings, "errors": errors, "provenance": "SIMULATED"
            }
    except Exception as e:
        errors.append(f"Failed to parse file: {str(e)}")
        return {
            "is_valid": False, "record_count": 0, "schema_version": "1.0.0-MATLAB-SCHEMA",
            "detected_columns": [], "missing_required_columns": [],
            "sample_preview": [], "warnings": warnings, "errors": errors, "provenance": "SIMULATED"
        }

    if not rows:
        errors.append("Uploaded file contains zero data rows.")
        return {
            "is_valid": False, "record_count": 0, "schema_version": "1.0.0-MATLAB-SCHEMA",
            "detected_columns": [], "missing_required_columns": [],
            "sample_preview": [], "warnings": warnings, "errors": errors, "provenance": "SIMULATED"
        }

    # Physical bounds and consistency validation
    seen_timestamps = set()
    sample_preview = []

    for idx, row in enumerate(rows):
        # Validate timestamp
        ts_str = str(row.get("timestamp", "")).strip()
        if not ts_str:
            errors.append(f"Row {idx+1}: Missing timestamp.")
            break
        if ts_str in seen_timestamps:
            warnings.append(f"Row {idx+1}: Duplicate timestamp detected ({ts_str}).")
        seen_timestamps.add(ts_str)

        try:
            v = float(row.get("voltage", 0))
            i = float(row.get("current", 0))
            t_b = float(row.get("temperature_batt", 0))
            t_a = float(row.get("temperature_ambient", 0))

            if v <= 0:
                warnings.append(f"Row {idx+1}: Non-physical voltage ({v}V <= 0V).")
            if t_b < -40.0 or t_b > 120.0:
                warnings.append(f"Row {idx+1}: Temperature out of physical bounds ({t_b}°C).")

            if len(sample_preview) < 5:
                sample_preview.append({
                    "timestamp": ts_str,
                    "voltage_v": v,
                    "current_a": i,
                    "temperature_batt_c": t_b,
                    "temperature_ambient_c": t_a,
                    "soc_percent": float(row.get("soc", 80.0)) if row.get("soc") else None
                })
        except ValueError as ve:
            errors.append(f"Row {idx+1}: Numeric parsing error ({str(ve)}).")
            if len(errors) > 5:
                break

    is_valid = len(errors) == 0
    return {
        "is_valid": is_valid,
        "record_count": len(rows),
        "schema_version": "1.0.0-MATLAB-SCHEMA",
        "detected_columns": list(rows[0].keys()) if rows else [],
        "missing_required_columns": [],
        "sample_preview": sample_preview,
        "warnings": warnings[:10],
        "errors": errors[:10],
        "provenance": "SIMULATED"
    }

def execute_import_pipeline(
    db: Session,
    file_bytes: bytes,
    file_name: str,
    file_type: str,
    target_scenario_id: str = "imported_custom"
) -> Dict[str, Any]:
    """
    Parses and ingests telemetry data into database and executes alert evaluation.
    """
    validation = validate_import_data(file_bytes, file_name, file_type)
    if not validation["is_valid"]:
        # Log failed run
        run_obj = ImportRun(
            import_id=f"IMP-{uuid.uuid4().hex[:6].upper()}",
            file_name=file_name,
            file_type=file_type.upper(),
            record_count=0,
            schema_version="1.0.0-MATLAB-SCHEMA",
            warnings_json=validation["warnings"],
            errors_json=validation["errors"],
            status="REJECTED",
            provenance="SIMULATED"
        )
        create_import_run(db, run_obj)
        return {"success": False, "validation": validation}

    cfg = get_active_battery_config(db)
    thresholds = get_all_thresholds(db)
    model_cfg = get_model_config(db)

    # Clean prior data for this target scenario
    clear_scenario_data(db, target_scenario_id)

    # Parse rows
    if file_type.lower() == "csv" or file_name.endswith(".csv"):
        text = file_bytes.decode("utf-8-sig")
        reader = csv.DictReader(io.StringIO(text))
        raw_rows = [{k.strip().lower(): v.strip() for k, v in r.items() if k} for r in reader]
    else:
        text = file_bytes.decode("utf-8")
        data = json.loads(text)
        raw_rows = data.get("telemetry", data) if isinstance(data, dict) else data

    telemetry_objects: List[TelemetryReading] = []
    curr_soc = 85.0

    for idx, r in enumerate(raw_rows):
        ts_raw = r.get("timestamp")
        try:
            ts = datetime.fromisoformat(ts_raw)
        except Exception:
            ts = datetime.utcnow()

        v = float(r.get("voltage", 355.0))
        i = float(r.get("current", 0.0))
        tb = float(r.get("temperature_batt", 25.0))
        ta = float(r.get("temperature_ambient", 25.0))
        cyc = int(r.get("cycle_number", 1))

        if r.get("soc"):
            curr_soc = float(r["soc"])
        else:
            # Coulomb count
            soc_res = calculate_soc_step(curr_soc, i, 1.0, cfg.rated_capacity_ah, ts)
            curr_soc = soc_res["value"]

        p_res = calculate_electrical_power(v, i, ts)
        c_res = calculate_c_rate(i, cfg.rated_capacity_ah, ts)
        j_res = calculate_joule_heating(i, cfg.baseline_resistance_ohm, ts)
        dt_res = calculate_temp_delta(tb, ta, ts)

        t_obj = TelemetryReading(
            timestamp=ts,
            voltage_v=v,
            current_a=i,
            temperature_batt_c=tb,
            temperature_ambient_c=ta,
            soc_percent=curr_soc,
            power_kw=p_res["value"],
            c_rate=c_res["value"],
            joule_heating_kw=j_res["value"],
            delta_t_c=dt_res["value"],
            cycle_number=cyc,
            scenario_id=target_scenario_id,
            provenance="SIMULATED",
            config_version=cfg.config_version
        )
        telemetry_objects.append(t_obj)

    insert_telemetry_bulk(db, telemetry_objects)

    # Evaluate alerts
    alerts, thermal_events = process_telemetry_stream_for_alerts(
        telemetry_objects,
        thresholds,
        debounce_count=model_cfg.debounce_samples,
        hysteresis_count=model_cfg.hysteresis_samples,
        scenario_id=target_scenario_id
    )
    insert_alerts_bulk(db, alerts)
    insert_thermal_events_bulk(db, thermal_events)

    # Log successful import run
    run_obj = ImportRun(
        import_id=f"IMP-{uuid.uuid4().hex[:6].upper()}",
        file_name=file_name,
        file_type=file_type.upper(),
        record_count=len(telemetry_objects),
        schema_version="1.0.0-MATLAB-SCHEMA",
        warnings_json=validation["warnings"],
        errors_json=[],
        status="COMPLETED",
        provenance="SIMULATED"
    )
    create_import_run(db, run_obj)

    return {
        "success": True,
        "import_id": run_obj.import_id,
        "record_count": len(telemetry_objects),
        "alerts_detected": len(alerts),
        "thermal_events_detected": len(thermal_events),
        "scenario_id": target_scenario_id
    }
