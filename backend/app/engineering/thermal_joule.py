"""
Thermal calculations: Joule Heating (P_heat = I^2 * R) and Delta T.
Explicitly distinct from Electrical Power P = V * I in UI and calculations.
"""
from typing import Dict, Any, Optional
from datetime import datetime
from .conventions import create_calc_result, ProvenanceEnum

def calculate_joule_heating(
    current_a: float,
    internal_resistance_ohm: float,
    timestamp: Optional[datetime] = None
) -> Dict[str, Any]:
    """
    Joule heating dissipation: P_heat = I^2 * R  (Watts and kW)
    Always non-negative because I^2 >= 0 and R >= 0.
    """
    if internal_resistance_ohm < 0.0:
        raise ValueError("Internal resistance cannot be negative.")

    joule_watts = (current_a ** 2) * internal_resistance_ohm
    joule_kw = joule_watts / 1000.0

    return create_calc_result(
        value=round(joule_kw, 6),
        unit="kW",
        formula="P_heat = (I^2 * R) / 1000",
        inputs={
            "current_a": current_a,
            "internal_resistance_ohm": internal_resistance_ohm,
            "internal_resistance_mohm": round(internal_resistance_ohm * 1000.0, 3)
        },
        provenance=ProvenanceEnum.DERIVED,
        timestamp=timestamp
    )

def calculate_temp_delta(
    temperature_batt_c: float,
    temperature_ambient_c: float,
    timestamp: Optional[datetime] = None
) -> Dict[str, Any]:
    """
    Temperature differential: ΔT = T_batt - T_ambient (°C)
    """
    delta_t = temperature_batt_c - temperature_ambient_c

    return create_calc_result(
        value=round(delta_t, 3),
        unit="°C",
        formula="ΔT = T_batt - T_ambient",
        inputs={
            "temperature_batt_c": temperature_batt_c,
            "temperature_ambient_c": temperature_ambient_c
        },
        provenance=ProvenanceEnum.DERIVED,
        timestamp=timestamp
    )
