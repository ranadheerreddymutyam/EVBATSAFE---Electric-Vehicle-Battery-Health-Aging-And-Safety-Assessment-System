"""
Deterministic Rule-Based Alert and Thermal Event Engine with Flood Prevention.
Implements:
- 3 consecutive samples debounce to open an event (buffers samples during debounce).
- 5 samples hysteresis window to close an event.
- Groups sustained threshold violations into a single consolidated event.
"""
from typing import List, Dict, Any, Optional
from datetime import datetime, timezone
import uuid

from app.models.alerts_thermal import AlertEvent, ThermalEvent
from app.models.battery_config import ThresholdConfig
from app.models.telemetry import TelemetryReading

def evaluate_threshold_violation(val: float, thresh: ThresholdConfig) -> Optional[tuple[str, float, float]]:
    """
    Returns (severity, threshold_value, deviation) if in violation, else None.
    Check priority: ATTENTION -> WARNING -> MONITOR.
    """
    if thresh.attention_max is not None and val >= thresh.attention_max:
        return ("ATTENTION", thresh.attention_max, round(val - thresh.attention_max, 3))
    if thresh.attention_min is not None and val <= thresh.attention_min:
        return ("ATTENTION", thresh.attention_min, round(thresh.attention_min - val, 3))

    if thresh.warning_max is not None and val >= thresh.warning_max:
        return ("WARNING", thresh.warning_max, round(val - thresh.warning_max, 3))
    if thresh.warning_min is not None and val <= thresh.warning_min:
        return ("WARNING", thresh.warning_min, round(thresh.warning_min - val, 3))

    if thresh.monitor_max is not None and val >= thresh.monitor_max:
        return ("MONITOR", thresh.monitor_max, round(val - thresh.monitor_max, 3))
    if thresh.monitor_min is not None and val <= thresh.monitor_min:
        return ("MONITOR", thresh.monitor_min, round(thresh.monitor_min - val, 3))

    return None

def generate_engineering_advisory(param: str, severity: str, val: float, thresh_val: float) -> tuple[str, str]:
    """Returns (engineering_explanation, recommended_consideration)"""
    explanations = {
        "temperature_batt_c": f"Pack temperature observed at {val:.1f}°C, exceeding reference threshold of {thresh_val:.1f}°C. Sustained elevated temperatures accelerate SEI layer growth and electrolyte decomposition.",
        "delta_t_c": f"Core-to-ambient thermal differential reached {val:.1f}°C (ref: {thresh_val:.1f}°C). Indicates elevated internal heat dissipation or cooling airflow limitation.",
        "c_rate": f"Operating C-rate of {val:.2f}C exceeded engineering guideline ({thresh_val:.2f}C). High continuous rates induce localized overpotentials and elevated Joule heating.",
        "voltage_v": f"Pack terminal voltage {val:.1f}V breached reference threshold ({thresh_val:.1f}V). Check string balancing and pack current demand.",
        "capacity_soh_percent": f"Usable capacity SOH at {val:.1f}% below reference guideline ({thresh_val:.1f}%). First-life retirement threshold typically set at 70-80%.",
        "resistance_growth_percent": f"Internal resistance growth of +{val:.1f}% exceeds reference baseline envelope ({thresh_val:.1f}%). Increases I^2*R losses and dynamic voltage sag.",
        "dod_percent": f"Cycle Depth of Discharge (DoD) reached {val:.1f}% (ref: {thresh_val:.1f}%). Deep cycling increases mechanical fatigue in active electrode materials."
    }
    recommendations = {
        "temperature_batt_c": "Non-binding advisory: Modulate charging rate or inspect cooling loop circulation. Check thermal envelope before heavy discharge.",
        "delta_t_c": "Non-binding advisory: Review cooling circuit flow rate and ambient thermal isolation.",
        "c_rate": "Non-binding advisory: Limit peak power pulses and schedule moderate current transitions.",
        "voltage_v": "Non-binding advisory: Verify BMS voltage sensing integrity and curtail high-load draw if near lower cut-off.",
        "capacity_soh_percent": "Non-binding advisory: Schedule full capacity calibration test; review duty-cycle degradation profile.",
        "resistance_growth_percent": "Non-binding advisory: Monitor Joule heating closely during peak discharge; anticipate higher voltage drops.",
        "dod_percent": "Non-binding advisory: Maintain operating SOC within 15%-85% window when feasible to mitigate cyclic aging."
    }
    exp = explanations.get(param, f"Observed parameter {param} value {val:.2f} breached threshold {thresh_val:.2f}.")
    rec = recommendations.get(param, "Non-binding engineering advisory: Inspect operational telemetry and reference thresholds.")
    return exp, rec

def process_telemetry_stream_for_alerts(
    readings: List[TelemetryReading],
    thresholds: List[ThresholdConfig],
    debounce_count: int = 3,
    hysteresis_count: int = 5,
    scenario_id: str = "simulated_default"
) -> tuple[List[AlertEvent], List[ThermalEvent]]:
    """
    Evaluates a time-series stream of telemetry readings against thresholds.
    Applies debounce to open and hysteresis to close, grouping sustained alerts.
    """
    threshold_map = {t.parameter_name: t for t in thresholds}
    alerts: List[AlertEvent] = []
    thermal_events: List[ThermalEvent] = []

    tracked_params = [
        "temperature_batt_c", "delta_t_c", "c_rate", "voltage_v"
    ]

    for param in tracked_params:
        thresh = threshold_map.get(param)
        if not thresh:
            continue

        active_event: Optional[Dict[str, Any]] = None
        pending_buffer: List[Dict[str, Any]] = []
        consecutive_normals = 0

        for r in readings:
            val = getattr(r, param, None)
            if val is None:
                continue

            violation = evaluate_threshold_violation(val, thresh)

            if violation:
                sev, thresh_val, dev = violation
                consecutive_normals = 0

                if active_event is None:
                    pending_buffer.append({"val": val, "time": r.timestamp, "sev": sev, "thresh": thresh_val, "dev": dev})
                    if len(pending_buffer) >= debounce_count:
                        # Open new event consolidating all buffered samples
                        exp, rec = generate_engineering_advisory(param, sev, val, thresh_val)
                        min_v = min(p["val"] for p in pending_buffer)
                        max_v = max(p["val"] for p in pending_buffer)
                        max_dev = max(p["dev"] for p in pending_buffer)
                        highest_sev = pending_buffer[-1]["sev"]

                        active_event = {
                            "event_id": f"ALT-{param[:4].upper()}-{uuid.uuid4().hex[:6].upper()}",
                            "parameter": param,
                            "severity": highest_sev,
                            "status": "ACTIVE",
                            "start_time": pending_buffer[0]["time"],
                            "end_time": None,
                            "occurrence_count": len(pending_buffer),
                            "min_observed_value": min_v,
                            "max_observed_value": max_v,
                            "unit": thresh.unit,
                            "threshold_reference": "Configured Engineering Reference",
                            "threshold_value": thresh_val,
                            "deviation": max_dev,
                            "engineering_explanation": exp,
                            "recommended_consideration": rec,
                            "scenario_id": scenario_id,
                            "provenance": "DERIVED"
                        }
                        pending_buffer = []
                else:
                    # Update active event
                    active_event["occurrence_count"] += 1
                    active_event["min_observed_value"] = min(active_event["min_observed_value"], val)
                    active_event["max_observed_value"] = max(active_event["max_observed_value"], val)
                    if dev > active_event["deviation"]:
                        active_event["deviation"] = dev
                        active_event["severity"] = sev
            else:
                pending_buffer = []
                if active_event is not None:
                    consecutive_normals += 1
                    if consecutive_normals >= hysteresis_count:
                        # Close active event
                        active_event["end_time"] = r.timestamp
                        duration = int((r.timestamp - active_event["start_time"]).total_seconds())
                        active_event["duration_seconds"] = max(0, duration)
                        
                        alert_obj = AlertEvent(
                            event_id=active_event["event_id"],
                            parameter=active_event["parameter"],
                            severity=active_event["severity"],
                            status=active_event["status"],
                            start_time=active_event["start_time"],
                            end_time=active_event["end_time"],
                            duration_seconds=active_event["duration_seconds"],
                            occurrence_count=active_event["occurrence_count"],
                            min_observed_value=active_event["min_observed_value"],
                            max_observed_value=active_event["max_observed_value"],
                            unit=active_event["unit"],
                            threshold_reference=active_event["threshold_reference"],
                            threshold_value=active_event["threshold_value"],
                            deviation=active_event["deviation"],
                            engineering_explanation=active_event["engineering_explanation"],
                            recommended_consideration=active_event["recommended_consideration"],
                            scenario_id=scenario_id,
                            provenance=active_event["provenance"]
                        )
                        alerts.append(alert_obj)
                        active_event = None
                        consecutive_normals = 0

        # Close unclosed event at end of stream
        if active_event is not None:
            last_time = readings[-1].timestamp if readings else datetime.now(timezone.utc)
            active_event["end_time"] = last_time
            duration = int((last_time - active_event["start_time"]).total_seconds())
            active_event["duration_seconds"] = max(0, duration)
            alert_obj = AlertEvent(
                event_id=active_event["event_id"],
                parameter=active_event["parameter"],
                severity=active_event["severity"],
                status=active_event["status"],
                start_time=active_event["start_time"],
                end_time=active_event["end_time"],
                duration_seconds=active_event["duration_seconds"],
                occurrence_count=active_event["occurrence_count"],
                min_observed_value=active_event["min_observed_value"],
                max_observed_value=active_event["max_observed_value"],
                unit=active_event["unit"],
                threshold_reference=active_event["threshold_reference"],
                threshold_value=active_event["threshold_value"],
                deviation=active_event["deviation"],
                engineering_explanation=active_event["engineering_explanation"],
                recommended_consideration=active_event["recommended_consideration"],
                scenario_id=scenario_id,
                provenance=active_event["provenance"]
            )
            alerts.append(alert_obj)

    # Detect grouped thermal events
    thermal_active = None
    t_pending = []
    for r in readings:
        is_thermal_spike = (r.temperature_batt_c >= 42.0 or r.delta_t_c >= 9.0)
        if is_thermal_spike:
            if thermal_active is None:
                t_pending.append(r)
                if len(t_pending) >= 2:
                    thermal_active = {
                        "event_id": f"THM-{uuid.uuid4().hex[:6].upper()}",
                        "event_type": "ELEVATED_TEMPERATURE_TRANSIENT",
                        "severity": "WARNING" if t_pending[-1].temperature_batt_c < 55.0 else "ATTENTION",
                        "start_time": t_pending[0].timestamp,
                        "end_time": None,
                        "peak_temperature_c": max(x.temperature_batt_c for x in t_pending),
                        "peak_delta_t_c": max(x.delta_t_c for x in t_pending),
                        "peak_joule_heating_kw": max(x.joule_heating_kw for x in t_pending),
                        "cycle_number": t_pending[0].cycle_number,
                        "scenario_id": scenario_id,
                        "notes": f"Transient thermal peak: T_batt={t_pending[-1].temperature_batt_c:.1f}°C, ΔT={t_pending[-1].delta_t_c:.1f}°C",
                        "provenance": "DERIVED"
                    }
                    t_pending = []
            else:
                thermal_active["peak_temperature_c"] = max(thermal_active["peak_temperature_c"], r.temperature_batt_c)
                thermal_active["peak_delta_t_c"] = max(thermal_active["peak_delta_t_c"], r.delta_t_c)
                thermal_active["peak_joule_heating_kw"] = max(thermal_active["peak_joule_heating_kw"], r.joule_heating_kw)
        else:
            t_pending = []
            if thermal_active is not None:
                thermal_active["end_time"] = r.timestamp
                th_obj = ThermalEvent(
                    event_id=thermal_active["event_id"],
                    event_type=thermal_active["event_type"],
                    severity=thermal_active["severity"],
                    start_time=thermal_active["start_time"],
                    end_time=thermal_active["end_time"],
                    peak_temperature_c=thermal_active["peak_temperature_c"],
                    peak_delta_t_c=thermal_active["peak_delta_t_c"],
                    peak_joule_heating_kw=thermal_active["peak_joule_heating_kw"],
                    cycle_number=thermal_active["cycle_number"],
                    scenario_id=scenario_id,
                    notes=thermal_active["notes"],
                    provenance=thermal_active["provenance"]
                )
                thermal_events.append(th_obj)
                thermal_active = None

    if thermal_active is not None:
        last_time = readings[-1].timestamp if readings else datetime.now(timezone.utc)
        thermal_active["end_time"] = last_time
        th_obj = ThermalEvent(
            event_id=thermal_active["event_id"],
            event_type=thermal_active["event_type"],
            severity=thermal_active["severity"],
            start_time=thermal_active["start_time"],
            end_time=thermal_active["end_time"],
            peak_temperature_c=thermal_active["peak_temperature_c"],
            peak_delta_t_c=thermal_active["peak_delta_t_c"],
            peak_joule_heating_kw=thermal_active["peak_joule_heating_kw"],
            cycle_number=thermal_active["cycle_number"],
            scenario_id=scenario_id,
            notes=thermal_active["notes"],
            provenance=thermal_active["provenance"]
        )
        thermal_events.append(th_obj)

    return alerts, thermal_events
