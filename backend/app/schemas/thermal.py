"""
Thermal and operating conditions schemas.
"""
from pydantic import BaseModel, ConfigDict
from typing import Optional, List, Dict
from datetime import datetime

class ThermalEventOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    event_id: str
    event_type: str
    severity: str
    start_time: datetime
    end_time: Optional[datetime] = None
    peak_temperature_c: float
    peak_delta_t_c: float
    peak_joule_heating_kw: float
    cycle_number: int
    scenario_id: str
    notes: str
    provenance: str

class ThermalStatsOut(BaseModel):
    current_temp_c: float
    min_temp_c: float
    avg_temp_c: float
    max_temp_c: float
    current_ambient_c: float
    current_delta_t_c: float
    max_delta_t_c: float
    current_joule_heating_kw: float
    max_joule_heating_kw: float
    current_power_kw: float
    current_c_rate: float
    avg_c_rate: float
    current_dod_percent: float
    operating_state: str
    recent_events: List[ThermalEventOut]
