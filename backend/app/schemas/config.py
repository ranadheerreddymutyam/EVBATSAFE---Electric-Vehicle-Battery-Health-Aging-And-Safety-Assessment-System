"""
Battery configuration and threshold schemas.
"""
from pydantic import BaseModel, ConfigDict, Field
from typing import Optional, List
from datetime import datetime

class BatteryConfigBase(BaseModel):
    pack_name: str = "EV Pack NMC-96S1P Demo"
    chemistry: str = "NMC (Lithium Nickel Manganese Cobalt Oxide)"
    series_cells: int = 96
    parallel_strings: int = 1
    rated_capacity_ah: float = 100.0
    nominal_cell_voltage_v: float = 3.7
    min_cell_voltage_v: float = 2.8
    max_cell_voltage_v: float = 4.2
    nominal_pack_voltage_v: float = 355.2
    baseline_resistance_ohm: float = 0.025
    model_assumptions: str = "Lumped thermal 1-state model, 1D Coulomb integration, load-step impedance."

class BatteryConfigOut(BatteryConfigBase):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    config_version: str
    provenance: str
    is_active: bool
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

class BatteryConfigUpdate(BaseModel):
    pack_name: Optional[str] = None
    chemistry: Optional[str] = None
    series_cells: Optional[int] = None
    parallel_strings: Optional[int] = None
    rated_capacity_ah: Optional[float] = None
    nominal_cell_voltage_v: Optional[float] = None
    min_cell_voltage_v: Optional[float] = None
    max_cell_voltage_v: Optional[float] = None
    nominal_pack_voltage_v: Optional[float] = None
    baseline_resistance_ohm: Optional[float] = None
    model_assumptions: Optional[str] = None

class ThresholdConfigBase(BaseModel):
    parameter_name: str
    display_name: str
    unit: str
    normal_min: Optional[float] = None
    normal_max: Optional[float] = None
    monitor_min: Optional[float] = None
    monitor_max: Optional[float] = None
    warning_min: Optional[float] = None
    warning_max: Optional[float] = None
    attention_min: Optional[float] = None
    attention_max: Optional[float] = None
    description: Optional[str] = ""

class ThresholdConfigOut(ThresholdConfigBase):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    provenance: str
    is_editable: bool
    updated_at: Optional[datetime] = None

class ThresholdConfigUpdate(BaseModel):
    normal_min: Optional[float] = None
    normal_max: Optional[float] = None
    monitor_min: Optional[float] = None
    monitor_max: Optional[float] = None
    warning_min: Optional[float] = None
    warning_max: Optional[float] = None
    attention_min: Optional[float] = None
    attention_max: Optional[float] = None
    description: Optional[str] = None

class ModelConfigOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    model_key: str
    model_version: str
    debounce_samples: int
    hysteresis_samples: int
    composite_index_enabled: bool
    composite_w1_capacity: float
    composite_w2_resistance: float
    composite_alpha_scaling: float
    provenance: str

class ModelConfigUpdate(BaseModel):
    debounce_samples: Optional[int] = None
    hysteresis_samples: Optional[int] = None
    composite_index_enabled: Optional[bool] = None
    composite_w1_capacity: Optional[float] = None
    composite_w2_resistance: Optional[float] = None
    composite_alpha_scaling: Optional[float] = None
