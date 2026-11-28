"""
Internal Resistance, Resistance Growth %, and Resistance Increase (ΔR).
Only computed at detected load-step transitions:
  R ≈ |ΔV / ΔI|
  Resistance Growth % = ((R_current - R_baseline) / R_baseline) * 100%
  Resistance Increase ΔR = R_current - R_baseline
"""
from typing import Dict, Any, Optional
from datetime import datetime
from .conventions import create_calc_result, ProvenanceEnum

def calculate_resistance_step(
    delta_v: float,
    delta_i: float,
    timestamp: Optional[datetime] = None
) -> Dict[str, Any]:
    """
    Load-step internal resistance estimation: R ≈ |ΔV / ΔI|
    Requires non-zero current step (|ΔI| >= 0.5 A).
    """
    if abs(delta_i) < 0.5:
        raise ValueError("Current transition |ΔI| too small (< 0.5 A) for load-step resistance estimate.")

    r_ohm = abs(delta_v) / abs(delta_i)

    return create_calc_result(
        value=round(r_ohm, 6),
        unit="Ω",
        formula="R ≈ |ΔV / ΔI|",
        inputs={
            "delta_v": delta_v,
            "delta_i": delta_i,
            "r_mohm": round(r_ohm * 1000.0, 3)
        },
        provenance=ProvenanceEnum.ESTIMATED,
        timestamp=timestamp
    )

def calculate_resistance_growth(
    current_r_ohm: float,
    baseline_r_ohm: float,
    timestamp: Optional[datetime] = None
) -> Dict[str, Any]:
    """
    Resistance growth %: ((R_current - R_baseline) / R_baseline) * 100%
    """
    if baseline_r_ohm <= 0.0:
        raise ValueError("Baseline resistance must be strictly positive (> 0 Ω).")

    growth_percent = ((current_r_ohm - baseline_r_ohm) / baseline_r_ohm) * 100.0
    growth_clamped = max(0.0, growth_percent)

    return create_calc_result(
        value=round(growth_clamped, 3),
        unit="%",
        formula="ResistanceGrowth = ((R_current - R_baseline) / R_baseline) * 100",
        inputs={
            "current_r_ohm": current_r_ohm,
            "baseline_r_ohm": baseline_r_ohm,
            "current_r_mohm": round(current_r_ohm * 1000.0, 3),
            "baseline_r_mohm": round(baseline_r_ohm * 1000.0, 3)
        },
        provenance=ProvenanceEnum.DERIVED,
        timestamp=timestamp
    )

def calculate_resistance_increase(
    current_r_ohm: float,
    baseline_r_ohm: float,
    timestamp: Optional[datetime] = None
) -> Dict[str, Any]:
    """
    Resistance increase: ΔR = R_current - R_baseline (Ω / mΩ)
    """
    delta_r_ohm = current_r_ohm - baseline_r_ohm

    return create_calc_result(
        value=round(delta_r_ohm, 6),
        unit="Ω",
        formula="ΔR = R_current - R_baseline",
        inputs={
            "current_r_ohm": current_r_ohm,
            "baseline_r_ohm": baseline_r_ohm,
            "delta_r_mohm": round(delta_r_ohm * 1000.0, 3)
        },
        provenance=ProvenanceEnum.DERIVED,
        timestamp=timestamp
    )
