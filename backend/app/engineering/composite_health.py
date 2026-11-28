"""
Optional Project-Defined Composite Battery Health Index.
OFF by default in settings.
Formula:
  HealthIndex = 100 - [w1 * CapacityFade + w2 * (ResistanceGrowth * alpha)]
  with w1 + w2 = 1.0 (default w1 = 0.7, w2 = 0.3, alpha = 1.0)
CRITICAL BOUNDARY: NEVER label this "SOH".
Always badge as: "PROJECT-DEFINED COMPOSITE BATTERY HEALTH INDEX" with formula and weights visible.
"""
from typing import Dict, Any, Optional
from datetime import datetime
from .conventions import create_calc_result, ProvenanceEnum

def calculate_composite_health_index(
    capacity_fade_percent: float,
    resistance_growth_percent: float,
    w1_capacity_weight: float = 0.7,
    w2_resistance_weight: float = 0.3,
    alpha_scaling: float = 1.0,
    timestamp: Optional[datetime] = None
) -> Dict[str, Any]:
    """
    Project-defined composite health index calculation.
    """
    if abs((w1_capacity_weight + w2_resistance_weight) - 1.0) > 1e-4:
        raise ValueError("Weights w1 and w2 must sum to 1.0 (w1 + w2 = 1.0).")

    weighted_penalty = (w1_capacity_weight * capacity_fade_percent) +                        (w2_resistance_weight * (resistance_growth_percent * alpha_scaling))
    health_index = max(0.0, min(100.0, 100.0 - weighted_penalty))

    return create_calc_result(
        value=round(health_index, 2),
        unit="Index (0-100)",
        formula="HealthIndex = 100 - [w1 * CapacityFade + w2 * (ResistanceGrowth * alpha)]",
        inputs={
            "capacity_fade_percent": capacity_fade_percent,
            "resistance_growth_percent": resistance_growth_percent,
            "w1_capacity_weight": w1_capacity_weight,
            "w2_resistance_weight": w2_resistance_weight,
            "alpha_scaling": alpha_scaling,
            "classification_notice": "PROJECT-DEFINED COMPOSITE BATTERY HEALTH INDEX (NOT STANDARDIZED SOH)"
        },
        provenance=ProvenanceEnum.PROJECT_DEFINED,
        timestamp=timestamp
    )
