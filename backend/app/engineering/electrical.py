"""
Electrical power, C-rate, and nominal pack energy calculations.
"""
from typing import Dict, Any, Optional
from datetime import datetime
from .conventions import create_calc_result, ProvenanceEnum

def calculate_electrical_power(
    voltage_v: float,
    current_a: float,
    timestamp: Optional[datetime] = None
) -> Dict[str, Any]:
    """
    Electrical power: P = V * I  (kW)
    I > 0: Discharge (delivering positive power to load)
    I < 0: Charge (receiving negative power from source)
    """
    power_watts = voltage_v * current_a
    power_kw = power_watts / 1000.0

    return create_calc_result(
        value=round(power_kw, 4),
        unit="kW",
        formula="P = (V * I) / 1000",
        inputs={
            "voltage_v": voltage_v,
            "current_a": current_a,
            "sign_convention": "P > 0 discharge, P < 0 charge"
        },
        provenance=ProvenanceEnum.DERIVED,
        timestamp=timestamp
    )

def calculate_c_rate(
    current_a: float,
    rated_capacity_ah: float,
    timestamp: Optional[datetime] = None
) -> Dict[str, Any]:
    """
    C-rate: C = |I| / Q_rated
    Dimensionless (1/h)
    """
    if rated_capacity_ah <= 0.0:
        raise ValueError("Rated capacity must be strictly positive (> 0 Ah).")

    c_rate = abs(current_a) / rated_capacity_ah

    return create_calc_result(
        value=round(c_rate, 4),
        unit="C",
        formula="C = |I| / Q_rated",
        inputs={
            "current_a": current_a,
            "rated_capacity_ah": rated_capacity_ah
        },
        provenance=ProvenanceEnum.DERIVED,
        timestamp=timestamp
    )

def calculate_nominal_energy(
    nominal_voltage_v: float,
    rated_capacity_ah: float,
    timestamp: Optional[datetime] = None
) -> Dict[str, Any]:
    """
    Nominal pack energy: E_nominal = (V_nominal * Q_rated) / 1000  (kWh)
    """
    if nominal_voltage_v <= 0.0 or rated_capacity_ah <= 0.0:
        raise ValueError("Voltage and capacity must be strictly positive.")

    energy_kwh = (nominal_voltage_v * rated_capacity_ah) / 1000.0

    return create_calc_result(
        value=round(energy_kwh, 4),
        unit="kWh",
        formula="E_nominal = (V_nominal * Q_rated) / 1000",
        inputs={
            "nominal_voltage_v": nominal_voltage_v,
            "rated_capacity_ah": rated_capacity_ah
        },
        provenance=ProvenanceEnum.DERIVED,
        timestamp=timestamp
    )
