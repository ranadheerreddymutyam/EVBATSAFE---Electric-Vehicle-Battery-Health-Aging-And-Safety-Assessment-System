"""
Technical Assessment Report Generation Service.
Compiles live DB values into structured prototype assessment reports.
"""
from typing import Dict, Any, List, Optional
from datetime import datetime
import uuid
from sqlalchemy.orm import Session

from app.crud import (
    get_active_battery_config, get_latest_health_estimate, get_latest_telemetry,
    get_alerts_filtered, get_all_cycles, create_report, get_report_by_id
)
from app.models.imports_reports import Report
from app.schemas.reports import ReportOut

def generate_live_technical_assessment(
    db: Session,
    scenario_id: Optional[str] = None
) -> Report:
    """
    Builds a full technical assessment from live DB values only.
    """
    cfg = get_active_battery_config(db)
    health = get_latest_health_estimate(db, scenario_id)
    tel = get_latest_telemetry(db, scenario_id)
    active_alerts = get_alerts_filtered(db, scenario_id=scenario_id, status="ACTIVE")
    all_cycles = get_all_cycles(db, scenario_id)

    if not health or not tel:
        raise ValueError("Cannot generate report: No health or telemetry data present.")

    report_id = f"RPT-EVB-{uuid.uuid4().hex[:6].upper()}"

    key_metrics = [
        {"metric": "Usable Capacity", "value": f"{health.usable_capacity_ah:.2f}", "unit": "Ah", "reference": f"{cfg.rated_capacity_ah:.1f} Ah", "provenance": "ESTIMATED"},
        {"metric": "Capacity-based SOH", "value": f"{health.capacity_soh_percent:.2f}", "unit": "%", "reference": ">= 80.0%", "provenance": "ESTIMATED"},
        {"metric": "Capacity Fade", "value": f"{health.capacity_fade_percent:.2f}", "unit": "%", "reference": "<= 20.0%", "provenance": "DERIVED"},
        {"metric": "Internal Resistance", "value": f"{health.current_resistance_ohm * 1000.0:.2f}", "unit": "mΩ", "reference": f"{cfg.baseline_resistance_ohm * 1000.0:.1f} mΩ", "provenance": "ESTIMATED"},
        {"metric": "Resistance Growth", "value": f"+{health.resistance_growth_percent:.2f}", "unit": "%", "reference": "<= 50.0%", "provenance": "DERIVED"},
        {"metric": "Pack Core Temperature", "value": f"{tel.temperature_batt_c:.1f}", "unit": "°C", "reference": "15.0 - 45.0 °C", "provenance": "MEASURED / SIM"},
        {"metric": "Thermal Delta (ΔT)", "value": f"{tel.delta_t_c:.1f}", "unit": "°C", "reference": "<= 10.0 °C", "provenance": "DERIVED"},
        {"metric": "Total Completed Cycles", "value": f"{len(all_cycles)}", "unit": "Cycles", "reference": "N/A", "provenance": "DERIVED"}
    ]

    observations = [
        f"Evaluated 96S1P NMC pack under active scenario '{scenario_id or 'default'}'.",
        f"Capacity-based SOH currently stands at {health.capacity_soh_percent:.2f}% with {health.capacity_fade_percent:.2f}% cumulative capacity fade over {len(all_cycles)} cycle records.",
        f"Internal resistance growth has reached +{health.resistance_growth_percent:.2f}% over baseline ({cfg.baseline_resistance_ohm*1000:.1f} mΩ -> {health.current_resistance_ohm*1000:.1f} mΩ).",
        f"Observed instantaneous Joule dissipation P_heat = I^2*R is {tel.joule_heating_kw:.3f} kW against electrical power demand of {tel.power_kw:.2f} kW.",
        f"Active threshold advisories: {len(active_alerts)} open grouped events."
    ]

    recommendations = [
        "Maintain pack operating temperature within 20°C - 35°C window to minimize accelerated SEI growth rate.",
        "Restrict fast-charging C-rates above 1.5C during elevated ambient conditions to mitigate internal thermal gradients.",
        "Schedule periodic full-cycle OCV calibration to minimize Coulomb counting integration drift.",
        "Engineering Advisory Notice: All thresholds and observations represent prototype decision-support references and do not replace physical vehicle BMS failsafes."
    ]

    methodology = (
        "Assessment utilizes transparent, non-AI deterministic battery engineering methods:\n"
        "1. Coulomb Counting Integration: SOC(t) = SOC(t0) - ∫(I dt) / (Q_rated * 3600) * 100 (Sign convention: I > 0 discharge, I < 0 charge).\n"
        "2. Capacity SOH: Q_usable / Q_rated * 100%.\n"
        "3. Load-Step Impedance: R ≈ |ΔV / ΔI| at detected current transitions.\n"
        "4. Joule Dissipation: P_heat = I^2 * R (kW).\n"
        "5. Alert Flood-Prevention: 3 consecutive samples debounce, 5-sample recovery hysteresis."
    )

    limitations = (
        "Prototype Software Boundary Limitations:\n"
        "- Unsupported parameters (RUL, individual cell voltages, SOE/SOP, SEI layer thickness, lithium plating rate, arbitrary safety scores) are omitted or labeled 'Not available in current pack-level dataset'.\n"
        "- System is a simulation decision-support tool, not an on-board safety controller."
    )

    summary_data = {
        "report_id": report_id,
        "date_generated": datetime.utcnow().isoformat(),
        "pack_name": cfg.pack_name,
        "chemistry": cfg.chemistry,
        "series_parallel": f"{cfg.series_cells}S{cfg.parallel_strings}P",
        "rated_capacity_ah": cfg.rated_capacity_ah,
        "nominal_pack_voltage_v": cfg.nominal_pack_voltage_v,
        "key_metrics_table": key_metrics,
        "active_alerts_count": len(active_alerts),
        "total_cycles": len(all_cycles)
    }

    report_obj = Report(
        report_id=report_id,
        title="EV-BATSAFE Technical Assessment",
        header_notice="PROTOTYPE ENGINEERING ASSESSMENT",
        scenario_id=scenario_id or "normal_aging",
        config_version=cfg.config_version,
        summary_data=summary_data,
        observations_json=observations,
        recommendations_json=recommendations,
        methodology_text=methodology,
        limitations_text=limitations,
        provenance="DERIVED"
    )

    return create_report(db, report_obj)
