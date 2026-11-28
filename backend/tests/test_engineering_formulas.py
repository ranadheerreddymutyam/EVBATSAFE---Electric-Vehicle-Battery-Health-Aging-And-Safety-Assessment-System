"""
Unit tests for all deterministic engineering calculations.
Validates against hand-computed reference values and edge cases.
"""
import pytest
from app.engineering.coulomb_counting import calculate_soc_step, calculate_dod
from app.engineering.electrical import calculate_c_rate, calculate_electrical_power, calculate_nominal_energy
from app.engineering.thermal_joule import calculate_joule_heating, calculate_temp_delta
from app.engineering.health_soh import calculate_capacity_fade, calculate_capacity_soh
from app.engineering.resistance import calculate_resistance_step, calculate_resistance_growth, calculate_resistance_increase
from app.engineering.composite_health import calculate_composite_health_index

def test_coulomb_counting_discharge_sign_convention():
    # 100 Ah rated capacity, 50 A discharge (I > 0) for 3600 seconds (1 hour)
    # Transferred Ah = 50 * 3600 / 3600 = 50 Ah
    # ΔSOC = 50 / 100 * 100 = 50%
    # Next SOC = 100% - 50% = 50%
    res = calculate_soc_step(soc_prev=100.0, current_a=50.0, dt_seconds=3600.0, rated_capacity_ah=100.0)
    assert res["value"] == 50.0
    assert res["unit"] == "%"
    assert res["provenance"] == "ESTIMATED"

def test_coulomb_counting_charge_sign_convention():
    # 100 Ah rated capacity, -25 A charge (I < 0) for 1800 seconds (0.5 hour)
    # Transferred Ah = -25 * 1800 / 3600 = -12.5 Ah
    # Next SOC = 50.0 - (-12.5) = 62.5%
    res = calculate_soc_step(soc_prev=50.0, current_a=-25.0, dt_seconds=1800.0, rated_capacity_ah=100.0)
    assert res["value"] == 62.5

def test_coulomb_counting_clamping_and_guards():
    # Clamping at 100% and 0%
    res_high = calculate_soc_step(soc_prev=95.0, current_a=-100.0, dt_seconds=3600.0, rated_capacity_ah=100.0)
    assert res_high["value"] == 100.0

    res_low = calculate_soc_step(soc_prev=10.0, current_a=200.0, dt_seconds=3600.0, rated_capacity_ah=100.0)
    assert res_low["value"] == 0.0

    # Zero capacity guard
    with pytest.raises(ValueError):
        calculate_soc_step(soc_prev=50.0, current_a=10.0, dt_seconds=10.0, rated_capacity_ah=0.0)

def test_depth_of_discharge():
    res = calculate_dod(soc_max=95.0, soc_min=15.0)
    assert res["value"] == 80.0
    assert res["unit"] == "%"

def test_electrical_power():
    # V = 350 V, I = 100 A (discharge) -> P = 35 kW
    res = calculate_electrical_power(voltage_v=350.0, current_a=100.0)
    assert res["value"] == 35.0
    assert res["unit"] == "kW"

    # V = 380 V, I = -50 A (charge) -> P = -19 kW
    res_charge = calculate_electrical_power(voltage_v=380.0, current_a=-50.0)
    assert res_charge["value"] == -19.0

def test_c_rate():
    # I = -150 A (fast charge), Q = 100 Ah -> 1.5 C
    res = calculate_c_rate(current_a=-150.0, rated_capacity_ah=100.0)
    assert res["value"] == 1.5
    assert res["unit"] == "C"

def test_nominal_energy():
    # V_nom = 355.2 V, Q = 100 Ah -> 35.52 kWh
    res = calculate_nominal_energy(nominal_voltage_v=355.2, rated_capacity_ah=100.0)
    assert res["value"] == 35.52
    assert res["unit"] == "kWh"

def test_joule_heating():
    # I = 100 A, R = 0.025 Ω -> P_heat = 100^2 * 0.025 = 250 W = 0.25 kW
    res = calculate_joule_heating(current_a=100.0, internal_resistance_ohm=0.025)
    assert res["value"] == 0.25
    assert res["unit"] == "kW"

    # I = -100 A (charging) -> P_heat = (-100)^2 * 0.025 = 0.25 kW (always positive dissipation)
    res_neg = calculate_joule_heating(current_a=-100.0, internal_resistance_ohm=0.025)
    assert res_neg["value"] == 0.25

def test_temperature_delta():
    res = calculate_temp_delta(temperature_batt_c=38.5, temperature_ambient_c=25.0)
    assert res["value"] == 13.5
    assert res["unit"] == "°C"

def test_capacity_soh_and_fade():
    # Q_usable = 82.5 Ah, Q_rated = 100 Ah -> SOH = 82.5%
    soh_res = calculate_capacity_soh(usable_capacity_ah=82.5, rated_capacity_ah=100.0)
    assert soh_res["value"] == 82.5

    # Fade from 100 Ah to 82.5 Ah -> Fade = 17.5%
    fade_res = calculate_capacity_fade(initial_capacity_ah=100.0, current_capacity_ah=82.5)
    assert fade_res["value"] == 17.5

def test_resistance_growth_and_step():
    # Load step: ΔV = 2.5 V, ΔI = 50.0 A -> R = 0.050 Ω (50 mΩ)
    step_res = calculate_resistance_step(delta_v=2.5, delta_i=50.0)
    assert step_res["value"] == 0.05

    # Resistance growth: R_baseline = 0.025 Ω, R_current = 0.035 Ω -> +40.0% growth
    growth_res = calculate_resistance_growth(current_r_ohm=0.035, baseline_r_ohm=0.025)
    assert growth_res["value"] == 40.0

    # Resistance increase: ΔR = 0.010 Ω
    inc_res = calculate_resistance_increase(current_r_ohm=0.035, baseline_r_ohm=0.025)
    assert inc_res["value"] == 0.01

def test_composite_health_index():
    # Capacity fade = 10%, Resistance growth = 20%, w1 = 0.7, w2 = 0.3, alpha = 1.0
    # Penalty = (0.7 * 10) + (0.3 * 20 * 1.0) = 7 + 6 = 13
    # Health Index = 100 - 13 = 87.0
    comp_res = calculate_composite_health_index(
        capacity_fade_percent=10.0, resistance_growth_percent=20.0,
        w1_capacity_weight=0.7, w2_resistance_weight=0.3, alpha_scaling=1.0
    )
    assert comp_res["value"] == 87.0
    assert comp_res["provenance"] == "PROJECT_DEFINED"
    assert "PROJECT-DEFINED COMPOSITE" in comp_res["inputs"]["classification_notice"]
