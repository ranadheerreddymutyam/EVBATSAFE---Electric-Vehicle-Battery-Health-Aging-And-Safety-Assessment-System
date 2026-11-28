"""
Coulomb Counting (SOC Estimation) and Depth of Discharge (DoD).
Sign Convention:
  I > 0: Discharge (SOC decreases)
  I < 0: Charge (SOC increases)
Formula:
  SOC(t) = SOC(t0) - (∫ I dt) / (Q_rated * 3600) * 100%
"""
from typing import Dict, Any, Optional
from datetime import datetime
from .conventions import create_calc_result, ProvenanceEnum

def calculate_soc_step(
    soc_prev: float,
    current_a: float,
    dt_seconds: float,
    rated_capacity_ah: float,
    timestamp: Optional[datetime] = None
) -> Dict[str, Any]:
    """
    Calculates the next SOC step via Coulomb integration.
    SOC in %, current_a in Amperes (I > 0 discharge, I < 0 charge),
    dt_seconds in seconds, rated_capacity_ah in Ah.
    """
    if rated_capacity_ah <= 0.0:
        raise ValueError("Rated capacity must be strictly positive (> 0 Ah).")
    if dt_seconds < 0.0:
        raise ValueError("Time step dt cannot be negative.")

    # Ah transferred = (I * dt) / 3600
    # For I > 0 (discharge), delta_ah is positive, so SOC decreases
    delta_ah = (current_a * dt_seconds) / 3600.0
    delta_soc_percent = (delta_ah / rated_capacity_ah) * 100.0
    next_soc = soc_prev - delta_soc_percent

    # Bound physically to [0.0, 100.0] %
    next_soc_clamped = max(0.0, min(100.0, next_soc))

    return create_calc_result(
        value=round(next_soc_clamped, 4),
        unit="%",
        formula="SOC(t) = SOC(t0) - (I * dt) / (Q_rated * 3600) * 100",
        inputs={
            "soc_prev_percent": soc_prev,
            "current_a": current_a,
            "dt_seconds": dt_seconds,
            "rated_capacity_ah": rated_capacity_ah,
            "sign_convention": "I > 0 discharge, I < 0 charge"
        },
        provenance=ProvenanceEnum.ESTIMATED,
        timestamp=timestamp
    )

def calculate_dod(
    soc_max: float,
    soc_min: float,
    timestamp: Optional[datetime] = None
) -> Dict[str, Any]:
    """
    Depth of Discharge (DoD) per cycle segment:
    DoD = SOC_max - SOC_min
    """
    dod = max(0.0, soc_max - soc_min)
    return create_calc_result(
        value=round(dod, 4),
        unit="%",
        formula="DoD = SOC_max - SOC_min",
        inputs={"soc_max_percent": soc_max, "soc_min_percent": soc_min},
        provenance=ProvenanceEnum.DERIVED,
        timestamp=timestamp
    )
