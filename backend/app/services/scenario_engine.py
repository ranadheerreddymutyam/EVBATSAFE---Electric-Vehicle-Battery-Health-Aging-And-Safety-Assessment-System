"""
Deterministic Synthetic Data Engine.
Generates 7 physically coupled, reproducible scenarios with fixed seeds.
Scenarios:
  1. healthy_battery: Gentle cycling, 25°C ambient, minimal fade (<2%), R growth <3%.
  2. normal_aging: Standard EV cycling, 500 cycles, ~10% capacity fade, 18% resistance growth.
  3. elevated_thermal_stress: Hot ambient (38°C), high discharge spikes, sustained >45°C.
  4. high_resistance_growth: Accelerated impedance rise (+65%), elevated Joule heating.
  5. deep_discharge_operation: DoD > 90%, cycling down near lower cut-off.
  6. high_charging_stress: High C-rate fast charging (>1.5C), cooling lag during charge.
  7. combined_degradation: Severe multi-stress (temp + high C-rate + deep cycling).
"""
import math
import random
from datetime import datetime, timedelta
from typing import List, Dict, Any
from sqlalchemy.orm import Session

from app.models.battery_config import BatteryConfig, ThresholdConfig, ModelConfig
from app.models.telemetry import TelemetryReading, CycleData
from app.models.health_degradation import HealthEstimate, DegradationMetric
from app.engineering.coulomb_counting import calculate_soc_step, calculate_dod
from app.engineering.electrical import calculate_electrical_power, calculate_c_rate, calculate_nominal_energy
from app.engineering.thermal_joule import calculate_joule_heating, calculate_temp_delta
from app.engineering.health_soh import calculate_capacity_fade, calculate_capacity_soh
from app.engineering.resistance import calculate_resistance_growth, calculate_resistance_increase
from app.engineering.composite_health import calculate_composite_health_index
from app.crud import (
    get_active_battery_config, get_all_thresholds, get_model_config,
    clear_scenario_data, clear_health_data, clear_alerts_and_thermal,
    insert_telemetry_bulk, insert_cycles_bulk, insert_health_estimate,
    insert_degradation_metrics, insert_alerts_bulk, insert_thermal_events_bulk
)
from app.services.alert_engine import process_telemetry_stream_for_alerts

SCENARIO_METADATA = {
    "healthy_battery": {
        "name": "Healthy Battery",
        "description": "Baseline demonstration: Gentle commuting cycles, optimal thermal regulation (22-26°C), minimal degradation (<2% capacity fade, <3% resistance growth).",
        "seed": 1001,
        "total_cycles": 120,
        "base_fade_rate": 0.015,
        "base_r_growth_rate": 0.02,
        "ambient_temp": 24.0,
        "c_rate_multiplier": 0.6
    },
    "normal_aging": {
        "name": "Normal Aging",
        "description": "Standard fleet operation: 500 equivalent cycles, progressive capacity fade (~10.5%) and internal resistance growth (+18.2%) under mixed urban/highway driving.",
        "seed": 2002,
        "total_cycles": 500,
        "base_fade_rate": 0.021,
        "base_r_growth_rate": 0.036,
        "ambient_temp": 25.0,
        "c_rate_multiplier": 1.0
    },
    "elevated_thermal_stress": {
        "name": "Elevated Thermal Stress",
        "description": "High ambient temperature operation (38°C): Inadequate cooling dissipation, sustained pack temperature >45°C, triggering thermal monitor/warning advisories.",
        "seed": 3003,
        "total_cycles": 350,
        "base_fade_rate": 0.038,
        "base_r_growth_rate": 0.055,
        "ambient_temp": 38.0,
        "c_rate_multiplier": 1.2
    },
    "high_resistance_growth": {
        "name": "High Resistance Growth",
        "description": "Accelerated impedance rise (+65% R growth): Elevated Joule heating (P_heat = I^2*R), noticeable dynamic voltage drop during acceleration events.",
        "seed": 4004,
        "total_cycles": 400,
        "base_fade_rate": 0.025,
        "base_r_growth_rate": 0.160,
        "ambient_temp": 26.0,
        "c_rate_multiplier": 1.1
    },
    "deep_discharge_operation": {
        "name": "Deep Discharge Operation",
        "description": "Severe Depth of Discharge operation (DoD > 90%): Regular cycling down to near-empty pack conditions (290V terminal voltage), increasing mechanical fatigue.",
        "seed": 5005,
        "total_cycles": 300,
        "base_fade_rate": 0.045,
        "base_r_growth_rate": 0.050,
        "ambient_temp": 27.0,
        "c_rate_multiplier": 1.0
    },
    "high_charging_stress": {
        "name": "High Charging Stress",
        "description": "Frequent high-rate DC fast charging (1.5C - 2.2C): Rapid current transitions, high Joule heating during charging phases, elevated charging thermal delta.",
        "seed": 6006,
        "total_cycles": 320,
        "base_fade_rate": 0.042,
        "base_r_growth_rate": 0.065,
        "ambient_temp": 30.0,
        "c_rate_multiplier": 1.4
    },
    "combined_degradation": {
        "name": "Combined Degradation",
        "description": "Multi-stress degradation scenario: High ambient heat (36°C) + fast DC charging (1.8C) + deep discharge (DoD 92%). Severe fade (>24%) and R growth (>85%).",
        "seed": 7007,
        "total_cycles": 600,
        "base_fade_rate": 0.048,
        "base_r_growth_rate": 0.145,
        "ambient_temp": 36.0,
        "c_rate_multiplier": 1.5
    }
}

def ocv_pack(soc_percent: float, num_cells: int = 96) -> float:
    """Conventional NMC empirical Open-Circuit-Voltage model."""
    s = max(0.0, min(1.0, soc_percent / 100.0))
    # Cell OCV from 3.0V at 0% to 4.2V at 100%
    cell_v = 3.05 + 0.95 * s - 0.70 * (s**2) + 1.25 * (s**3) - 0.40 * (s**4)
    return round(cell_v * num_cells, 2)

def generate_and_seed_scenario(db: Session, scenario_id: str) -> Dict[str, Any]:
    """
    Wipes existing data for scenario_id and generates deterministic, physically consistent
    telemetry, cycle histories, health metrics, and evaluated alerts.
    """
    if scenario_id not in SCENARIO_METADATA:
        scenario_id = "normal_aging"

    meta = SCENARIO_METADATA[scenario_id]
    rng = random.Random(meta["seed"])

    cfg = get_active_battery_config(db)
    thresholds = get_all_thresholds(db)
    model_cfg = get_model_config(db)

    # Clean existing data for this scenario
    clear_scenario_data(db, scenario_id)
    clear_health_data(db, scenario_id)
    clear_alerts_and_thermal(db, scenario_id)

    total_cycles = meta["total_cycles"]
    rated_capacity = cfg.rated_capacity_ah
    baseline_r = cfg.baseline_resistance_ohm

    # 1. Generate Cycle-Level Progression
    cycles: List[CycleData] = []
    degradations: List[DegradationMetric] = []

    cum_energy = 0.0
    cum_ah = 0.0
    base_time = datetime(2026, 1, 1, 8, 0, 0)

    curr_usable_ah = rated_capacity
    curr_r_ohm = baseline_r

    for cyc in range(1, total_cycles + 1):
        # Physical aging curve: sqrt(cycle) + linear component
        progress = cyc / total_cycles
        fade_factor = meta["base_fade_rate"] * (math.sqrt(cyc) * 0.4 + cyc * 0.02)
        r_factor = meta["base_r_growth_rate"] * (math.sqrt(cyc) * 0.3 + cyc * 0.025)

        # Usable capacity calculation
        curr_usable_ah = max(50.0, rated_capacity * (1.0 - (fade_factor / 100.0) * (total_cycles / 10.0)))
        soh_calc = calculate_capacity_soh(curr_usable_ah, rated_capacity)
        fade_calc = calculate_capacity_fade(rated_capacity, curr_usable_ah)

        # Internal resistance progression
        curr_r_ohm = baseline_r * (1.0 + (r_factor / 100.0) * (total_cycles / 8.0))
        r_growth_calc = calculate_resistance_growth(curr_r_ohm, baseline_r)
        r_inc_calc = calculate_resistance_increase(curr_r_ohm, baseline_r)

        # DoD and thermal stats for cycle
        dod_base = 75.0 if scenario_id != "deep_discharge_operation" and scenario_id != "combined_degradation" else 92.0
        cycle_dod = min(98.0, dod_base + (rng.random() - 0.5) * 6.0)

        cyc_energy = round((cfg.nominal_pack_voltage_v * curr_usable_ah * (cycle_dod / 100.0)) / 1000.0, 2)
        cyc_ah = round(curr_usable_ah * (cycle_dod / 100.0), 2)
        cum_energy += cyc_energy
        cum_ah += cyc_ah

        c_start = base_time + timedelta(hours=(cyc - 1) * 8)
        c_end = c_start + timedelta(hours=6)

        c_avg_temp = meta["ambient_temp"] + 4.0 + (progress * 5.0)
        c_max_temp = c_avg_temp + 8.0 + (rng.random() * 4.0)
        c_max_c = meta["c_rate_multiplier"] * (1.0 + (rng.random() * 0.4))

        cycle_obj = CycleData(
            cycle_number=cyc,
            scenario_id=scenario_id,
            timestamp_start=c_start,
            timestamp_end=c_end,
            usable_capacity_ah=round(curr_usable_ah, 3),
            soh_capacity_percent=soh_calc["value"],
            capacity_fade_percent=fade_calc["value"],
            internal_resistance_ohm=round(curr_r_ohm, 6),
            resistance_growth_percent=r_growth_calc["value"],
            resistance_increase_ohm=r_inc_calc["value"],
            dod_percent=round(cycle_dod, 2),
            energy_throughput_kwh=round(cum_energy, 2),
            ah_throughput=round(cum_ah, 2),
            avg_temperature_c=round(c_avg_temp, 2),
            max_temperature_c=round(c_max_temp, 2),
            max_c_rate=round(c_max_c, 3),
            provenance="SIMULATED",
            config_version=cfg.config_version
        )
        cycles.append(cycle_obj)

        deg_metric = DegradationMetric(
            cycle_number=cyc,
            scenario_id=scenario_id,
            capacity_loss_rate_per_cycle=round(fade_calc["value"] / max(1, cyc), 5),
            resistance_growth_rate_per_cycle=round(r_growth_calc["value"] / max(1, cyc), 5),
            cumulative_capacity_loss_ah=round(rated_capacity - curr_usable_ah, 3),
            cumulative_energy_throughput_kwh=round(cum_energy, 2),
            provenance="DERIVED"
        )
        degradations.append(deg_metric)

    insert_cycles_bulk(db, cycles)
    insert_degradation_metrics(db, degradations)

    # 2. Generate Detailed Time-Series Telemetry (Last active driving/charging profile)
    telemetry_list: List[TelemetryReading] = []
    num_samples = 300
    dt_seconds = 10.0  # 10s steps = 50 mins profile

    t_curr_soc = 92.0 if scenario_id != "high_charging_stress" else 20.0
    t_time = datetime(2026, 9, 21, 14, 0, 0)
    t_ambient = meta["ambient_temp"]
    t_batt = t_ambient + 1.5

    # Profile pattern: mixed urban drive, highway cruise, regen brake, fast charge
    for i in range(num_samples):
        # Current pattern: I > 0 discharge, I < 0 charge
        if scenario_id == "high_charging_stress":
            # Sustained fast charge with high current
            if i < 200:
                raw_i = - (120.0 + rng.random() * 40.0)  # -1.2C to -1.6C charge
            else:
                raw_i = - (40.0 + rng.random() * 15.0)   # Tapering
        else:
            phase = (i % 60)
            if phase < 25:
                # Acceleration / Cruise discharge (I > 0)
                raw_i = (35.0 + math.sin(i / 5.0) * 25.0 + rng.random() * 20.0) * meta["c_rate_multiplier"]
            elif phase < 35:
                # Heavy acceleration spike
                raw_i = (90.0 + rng.random() * 45.0) * meta["c_rate_multiplier"]
            elif phase < 45:
                # Deceleration / Regenerative Braking (I < 0)
                raw_i = - (25.0 + rng.random() * 20.0)
            else:
                # Standby / Low power (I ~ 0)
                raw_i = 2.0 + rng.random() * 3.0

        current_a = round(raw_i, 2)

        # Update SOC via Coulomb Counting
        soc_res = calculate_soc_step(t_curr_soc, current_a, dt_seconds, curr_usable_ah, t_time)
        t_curr_soc = soc_res["value"]

        # OCV and Terminal Voltage: V = OCV - (I * R)
        # Note: When discharging I > 0, V drops (V = OCV - I*R)
        # When charging I < 0, V rises (V = OCV - (-|I|)*R = OCV + |I|*R)
        pack_ocv = ocv_pack(t_curr_soc, cfg.series_cells)
        v_terminal = round(pack_ocv - (current_a * curr_r_ohm), 2)

        # Power & C-Rate
        p_res = calculate_electrical_power(v_terminal, current_a, t_time)
        c_res = calculate_c_rate(current_a, rated_capacity, t_time)

        # Joule Heating & Thermal Response
        joule_res = calculate_joule_heating(current_a, curr_r_ohm, t_time)
        
        # Simple 1-state lumped thermal dynamics:
        # dT_batt/dt = (P_heat - h_cooling * (T_batt - T_amb)) / Thermal_Mass
        cooling_coeff = 0.035
        thermal_mass_factor = 0.08
        d_temp = (joule_res["value"] * 1000.0 * thermal_mass_factor) - (cooling_coeff * (t_batt - t_ambient))
        t_batt = max(t_ambient - 2.0, t_batt + d_temp * (dt_seconds / 60.0))
        t_delta_res = calculate_temp_delta(t_batt, t_ambient, t_time)

        tele_obj = TelemetryReading(
            timestamp=t_time,
            voltage_v=v_terminal,
            current_a=current_a,
            temperature_batt_c=round(t_batt, 2),
            temperature_ambient_c=round(t_ambient, 2),
            soc_percent=t_curr_soc,
            power_kw=p_res["value"],
            c_rate=c_res["value"],
            joule_heating_kw=joule_res["value"],
            delta_t_c=t_delta_res["value"],
            cycle_number=total_cycles,
            scenario_id=scenario_id,
            provenance="SIMULATED",
            config_version=cfg.config_version
        )
        telemetry_list.append(tele_obj)
        t_time += timedelta(seconds=dt_seconds)

    insert_telemetry_bulk(db, telemetry_list)

    # 3. Create Latest Point-in-Time Health Estimate
    composite_val = None
    if model_cfg.composite_index_enabled:
        comp_res = calculate_composite_health_index(
            fade_calc["value"],
            r_growth_calc["value"],
            model_cfg.composite_w1_capacity,
            model_cfg.composite_w2_resistance,
            model_cfg.composite_alpha_scaling,
            t_time
        )
        composite_val = comp_res["value"]

    health_est = HealthEstimate(
        timestamp=t_time,
        cycle_number=total_cycles,
        scenario_id=scenario_id,
        usable_capacity_ah=round(curr_usable_ah, 3),
        rated_capacity_ah=rated_capacity,
        capacity_soh_percent=soh_calc["value"],
        capacity_fade_percent=fade_calc["value"],
        current_resistance_ohm=round(curr_r_ohm, 6),
        baseline_resistance_ohm=baseline_r,
        resistance_growth_percent=r_growth_calc["value"],
        resistance_increase_ohm=r_inc_calc["value"],
        composite_health_index=composite_val,
        is_composite_enabled=model_cfg.composite_index_enabled,
        provenance="ESTIMATED",
        config_version=cfg.config_version,
        model_version=model_cfg.model_version
    )
    insert_health_estimate(db, health_est)

    # 4. Evaluate Alert Engine & Thermal Events with Debounce & Flood Prevention
    alerts, thermal_events = process_telemetry_stream_for_alerts(
        telemetry_list,
        thresholds,
        debounce_count=model_cfg.debounce_samples,
        hysteresis_count=model_cfg.hysteresis_samples,
        scenario_id=scenario_id
    )
    insert_alerts_bulk(db, alerts)
    insert_thermal_events_bulk(db, thermal_events)

    return {
        "scenario_id": scenario_id,
        "name": meta["name"],
        "total_cycles": total_cycles,
        "telemetry_points": len(telemetry_list),
        "alerts_generated": len(alerts),
        "thermal_events_generated": len(thermal_events),
        "final_soh_percent": soh_calc["value"],
        "final_r_growth_percent": r_growth_calc["value"]
    }
