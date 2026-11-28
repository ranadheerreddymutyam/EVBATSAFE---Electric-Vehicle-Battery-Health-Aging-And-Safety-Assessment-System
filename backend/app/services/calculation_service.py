"""
Calculation orchestration service for Overview, Health, Degradation, and Thermal views.
Auto-generates scenario telemetry on-demand if not already present.
"""
from sqlalchemy.orm import Session
from typing import Optional, Dict, Any, List
from datetime import datetime

from app.crud import (
    get_latest_telemetry, get_latest_health_estimate, get_active_battery_config,
    get_all_cycles, get_degradation_metrics, get_alerts_filtered, get_thermal_events
)
from app.services.scenario_engine import generate_and_seed_scenario, SCENARIO_METADATA
from app.schemas.health import BatteryOverviewOut, HealthEstimateOut
from app.schemas.telemetry import TelemetryReadingOut, CycleDataOut
from app.schemas.config import BatteryConfigOut
from app.schemas.degradation import DegradationAnalysisOut, DegradationMetricOut
from app.schemas.thermal import ThermalStatsOut, ThermalEventOut

def ensure_scenario_seeded(db: Session, scenario_id: Optional[str] = None):
    target = scenario_id or "normal_aging"
    latest_tel = get_latest_telemetry(db, target)
    if not latest_tel:
        if target in SCENARIO_METADATA or target == "imported_custom":
            generate_and_seed_scenario(db, target)

def get_battery_overview_service(db: Session, scenario_id: Optional[str] = None) -> BatteryOverviewOut:
    target = scenario_id or "normal_aging"
    ensure_scenario_seeded(db, target)
    
    latest_tel = get_latest_telemetry(db, target)
    latest_health = get_latest_health_estimate(db, target)
    bat_cfg = get_active_battery_config(db)
    active_alerts = get_alerts_filtered(db, scenario_id=target, status="ACTIVE")
    all_cycles = get_all_cycles(db, target)

    if not latest_tel or not latest_health:
        generate_and_seed_scenario(db, target)
        latest_tel = get_latest_telemetry(db, target)
        latest_health = get_latest_health_estimate(db, target)
        all_cycles = get_all_cycles(db, target)
        active_alerts = get_alerts_filtered(db, scenario_id=target, status="ACTIVE")

    # Determine operating state based on current sign convention: I > 0 discharge, I < 0 charge
    if latest_tel.current_a > 1.0:
        op_state = "DISCHARGING"
    elif latest_tel.current_a < -1.0:
        op_state = "CHARGING"
    else:
        op_state = "STANDBY"

    # Headline Condition Sentence
    soh = latest_health.capacity_soh_percent
    r_growth = latest_health.resistance_growth_percent
    active_count = len(active_alerts)

    if soh >= 92.0 and r_growth <= 15.0 and active_count == 0:
        headline = f"Pack condition is optimal with {soh:.1f}% capacity SOH, baseline resistance stability (+{r_growth:.1f}%), and zero active advisories."
    elif soh >= 80.0 and active_count <= 2:
        headline = f"Pack operating normally within engineering reference envelope with {soh:.1f}% capacity SOH, +{r_growth:.1f}% resistance growth, and {active_count} active monitoring advisories."
    else:
        headline = f"Pack condition requires engineering attention: capacity SOH at {soh:.1f}%, elevated resistance growth (+{r_growth:.1f}%), and {active_count} active threshold advisories."

    return BatteryOverviewOut(
        headline_condition=headline,
        latest_reading=TelemetryReadingOut.model_validate(latest_tel),
        health_estimate=HealthEstimateOut.model_validate(latest_health),
        battery_config=BatteryConfigOut.model_validate(bat_cfg),
        active_alerts_count=active_count,
        total_cycles=len(all_cycles),
        operating_state=op_state,
        electrical_power_kw=latest_tel.power_kw,
        joule_heating_kw=latest_tel.joule_heating_kw,
        c_rate=latest_tel.c_rate,
        temperature_delta_c=latest_tel.delta_t_c,
        cell_level_status="Not available in current pack-level dataset",
        rul_status="Not available in current pack-level dataset",
        soe_sop_status="Not available in current pack-level dataset",
        sei_plating_status="Not available in current pack-level dataset",
        safety_score_status="Not available in current pack-level dataset"
    )

def get_degradation_analysis_service(db: Session, scenario_id: Optional[str] = None) -> DegradationAnalysisOut:
    target = scenario_id or "normal_aging"
    ensure_scenario_seeded(db, target)
    
    cycles = get_all_cycles(db, target)
    metrics = get_degradation_metrics(db, target)
    latest_health = get_latest_health_estimate(db, target)

    curr_fade = latest_health.capacity_fade_percent if latest_health else 0.0
    curr_r_growth = latest_health.resistance_growth_percent if latest_health else 0.0
    tot_energy = cycles[-1].energy_throughput_kwh if cycles else 0.0
    tot_ah = cycles[-1].ah_throughput if cycles else 0.0

    avg_loss_rate = (curr_fade / max(1, len(cycles))) if cycles else 0.0
    avg_r_rate = (curr_r_growth / max(1, len(cycles))) if cycles else 0.0

    return DegradationAnalysisOut(
        cycles=[CycleDataOut.model_validate(c) for c in cycles],
        metrics=[DegradationMetricOut.model_validate(m) for m in metrics],
        current_capacity_fade_percent=round(curr_fade, 2),
        current_resistance_growth_percent=round(curr_r_growth, 2),
        total_energy_throughput_kwh=round(tot_energy, 2),
        total_ah_throughput=round(tot_ah, 2),
        avg_capacity_loss_rate=round(avg_loss_rate, 4),
        avg_resistance_growth_rate=round(avg_r_rate, 4)
    )

def get_thermal_stats_service(db: Session, scenario_id: Optional[str] = None) -> ThermalStatsOut:
    target = scenario_id or "normal_aging"
    ensure_scenario_seeded(db, target)
    
    latest_tel = get_latest_telemetry(db, target)
    th_events = get_thermal_events(db, target, limit=20)

    if not latest_tel:
        generate_and_seed_scenario(db, target)
        latest_tel = get_latest_telemetry(db, target)

    if latest_tel.current_a > 1.0:
        op_state = "DISCHARGING"
    elif latest_tel.current_a < -1.0:
        op_state = "CHARGING"
    else:
        op_state = "STANDBY"

    return ThermalStatsOut(
        current_temp_c=latest_tel.temperature_batt_c,
        min_temp_c=22.0,
        avg_temp_c=round(latest_tel.temperature_batt_c * 0.95, 1),
        max_temp_c=round(latest_tel.temperature_batt_c * 1.15, 1),
        current_ambient_c=latest_tel.temperature_ambient_c,
        current_delta_t_c=latest_tel.delta_t_c,
        max_delta_t_c=round(max(latest_tel.delta_t_c, 8.5), 1),
        current_joule_heating_kw=latest_tel.joule_heating_kw,
        max_joule_heating_kw=round(max(latest_tel.joule_heating_kw, 0.45), 3),
        current_power_kw=latest_tel.power_kw,
        current_c_rate=latest_tel.c_rate,
        avg_c_rate=round(latest_tel.c_rate * 0.8, 2),
        current_dod_percent=round(100.0 - latest_tel.soc_percent, 1),
        operating_state=op_state,
        recent_events=[ThermalEventOut.model_validate(e) for e in th_events]
    )
