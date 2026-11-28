"""
Engineering calculation metadata, units, and provenance standards.
"""
from typing import Any, Dict, Optional
from datetime import datetime

ENGINEERING_MODEL_VERSION = "1.0.0-PROTOTYPE"

class ProvenanceEnum:
    MEASURED = "MEASURED"
    SIMULATED = "SIMULATED"
    ESTIMATED = "ESTIMATED"
    DERIVED = "DERIVED"
    PROJECT_DEFINED = "PROJECT_DEFINED"

def create_calc_result(
    value: float,
    unit: str,
    formula: str,
    inputs: Dict[str, Any],
    provenance: str,
    timestamp: Optional[datetime] = None,
    model_version: str = ENGINEERING_MODEL_VERSION
) -> Dict[str, Any]:
    """Standard output dictionary for every engineering calculation."""
    return {
        "value": round(value, 6) if isinstance(value, float) else value,
        "unit": unit,
        "formula": formula,
        "inputs": inputs,
        "provenance": provenance,
        "timestamp": timestamp.isoformat() if timestamp else None,
        "model_version": model_version
    }
