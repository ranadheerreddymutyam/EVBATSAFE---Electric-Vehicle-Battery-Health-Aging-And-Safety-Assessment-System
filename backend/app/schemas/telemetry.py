"""
Telemetry and Cycle data schemas.
"""
from pydantic import BaseModel, ConfigDict
from typing import Optional, List
from datetime import datetime

class TelemetryReadingOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    timestamp: datetime
    voltage_v: float
    current_a: float
    temperature_batt_c: float
    temperature_ambient_c: float
    soc_percent: float
    power_kw: float
    c_rate: float
    joule_heating_kw: float
    delta_t_c: float
    cycle_number: int
    scenario_id: str
    provenance: str
    config_version: str

class CycleDataOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    cycle_number: int
    scenario_id: str
    timestamp_start: datetime
    timestamp_end: datetime
    usable_capacity_ah: float
    soh_capacity_percent: float
    capacity_fade_percent: float
    internal_resistance_ohm: float
    resistance_growth_percent: float
    resistance_increase_ohm: float
    dod_percent: float
    energy_throughput_kwh: float
    ah_throughput: float
    avg_temperature_c: float
    max_temperature_c: float
    max_c_rate: float
    provenance: str
    config_version: str
