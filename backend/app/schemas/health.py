"""
Health overview and detailed estimates schemas.
"""
from pydantic import BaseModel, ConfigDict
from typing import Optional, List, Dict, Any
from datetime import datetime
from .telemetry import TelemetryReadingOut
from .config import BatteryConfigOut

class HealthEstimateOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    timestamp: datetime
    cycle_number: int
    scenario_id: str
    usable_capacity_ah: float
    rated_capacity_ah: float
    capacity_soh_percent: float
    capacity_fade_percent: float
    current_resistance_ohm: float
    baseline_resistance_ohm: float
    resistance_growth_percent: float
    resistance_increase_ohm: float
    composite_health_index: Optional[float] = None
    is_composite_enabled: bool
    provenance: str
    config_version: str
    model_version: str

class BatteryOverviewOut(BaseModel):
    headline_condition: str
    latest_reading: TelemetryReadingOut
    health_estimate: HealthEstimateOut
    battery_config: BatteryConfigOut
    active_alerts_count: int
    total_cycles: int
    operating_state: str  # DISCHARGING, CHARGING, STANDBY
    electrical_power_kw: float
    joule_heating_kw: float
    c_rate: float
    temperature_delta_c: float
    cell_level_status: str = "Not available in current pack-level dataset"
    rul_status: str = "Not available in current pack-level dataset"
    soe_sop_status: str = "Not available in current pack-level dataset"
    sei_plating_status: str = "Not available in current pack-level dataset"
    safety_score_status: str = "Not available in current pack-level dataset"
