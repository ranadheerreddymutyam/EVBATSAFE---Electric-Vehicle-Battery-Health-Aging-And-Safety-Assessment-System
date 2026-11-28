"""
Capacity-based State of Health (SOH) and Capacity Fade.
Conventional transparent definitions:
  Capacity-based SOH % = (Q_usable / Q_rated) * 100%
  Capacity Fade % = ((Q_initial - Q_current) / Q_initial) * 100%
"""
from typing import Dict, Any, Optional
from datetime import datetime
from .conventions import create_calc_result, ProvenanceEnum

def calculate_capacity_soh(
    usable_capacity_ah: float,
    rated_capacity_ah: float,
    timestamp: Optional[datetime] = None
) -> Dict[str, Any]:
    """
    Capacity-based SOH %: (Q_usable / Q_rated) * 100
    """
    if rated_capacity_ah <= 0.0:
        raise ValueError("Rated capacity must be strictly positive (> 0 Ah).")

    soh_percent = (usable_capacity_ah / rated_capacity_ah) * 100.0
    soh_clamped = max(0.0, min(100.0, soh_percent))

    return create_calc_result(
        value=round(soh_clamped, 3),
        unit="%",
        formula="SOH_capacity = (Q_usable / Q_rated) * 100",
        inputs={
            "usable_capacity_ah": usable_capacity_ah,
            "rated_capacity_ah": rated_capacity_ah
        },
        provenance=ProvenanceEnum.ESTIMATED,
        timestamp=timestamp
    )

def calculate_capacity_fade(
    initial_capacity_ah: float,
    current_capacity_ah: float,
    timestamp: Optional[datetime] = None
) -> Dict[str, Any]:
    """
    Capacity fade %: ((Q_initial - Q_current) / Q_initial) * 100
    """
    if initial_capacity_ah <= 0.0:
        raise ValueError("Initial capacity must be strictly positive (> 0 Ah).")

    fade_percent = ((initial_capacity_ah - current_capacity_ah) / initial_capacity_ah) * 100.0
    fade_clamped = max(0.0, fade_percent)

    return create_calc_result(
        value=round(fade_clamped, 3),
        unit="%",
        formula="CapacityFade = ((Q_initial - Q_current) / Q_initial) * 100",
        inputs={
            "initial_capacity_ah": initial_capacity_ah,
            "current_capacity_ah": current_capacity_ah
        },
        provenance=ProvenanceEnum.DERIVED,
        timestamp=timestamp
    )
