"""
Degradation analysis schemas.
"""
from pydantic import BaseModel, ConfigDict
from typing import Optional, List
from datetime import datetime
from .telemetry import CycleDataOut

class DegradationMetricOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    cycle_number: int
    scenario_id: str
    capacity_loss_rate_per_cycle: float
    resistance_growth_rate_per_cycle: float
    cumulative_capacity_loss_ah: float
    cumulative_energy_throughput_kwh: float
    provenance: str

class DegradationAnalysisOut(BaseModel):
    cycles: List[CycleDataOut]
    metrics: List[DegradationMetricOut]
    current_capacity_fade_percent: float
    current_resistance_growth_percent: float
    total_energy_throughput_kwh: float
    total_ah_throughput: float
    avg_capacity_loss_rate: float
    avg_resistance_growth_rate: float
