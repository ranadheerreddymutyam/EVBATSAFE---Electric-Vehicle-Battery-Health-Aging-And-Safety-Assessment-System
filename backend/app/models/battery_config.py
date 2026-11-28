"""
Battery Configuration, Threshold Configuration, and Model Metadata entities.
"""
from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, Text
from sqlalchemy.sql import func
from app.database import Base

class BatteryConfig(Base):
    __tablename__ = "battery_config"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    config_version = Column(String(50), unique=True, index=True, nullable=False, default="v1.0-NMC-96S")
    pack_name = Column(String(100), default="EV Pack NMC-96S1P Demo")
    chemistry = Column(String(100), default="NMC (Lithium Nickel Manganese Cobalt Oxide)")
    series_cells = Column(Integer, default=96)
    parallel_strings = Column(Integer, default=1)
    rated_capacity_ah = Column(Float, default=100.0)
    nominal_cell_voltage_v = Column(Float, default=3.7)
    min_cell_voltage_v = Column(Float, default=2.8)
    max_cell_voltage_v = Column(Float, default=4.2)
    nominal_pack_voltage_v = Column(Float, default=355.2)
    baseline_resistance_ohm = Column(Float, default=0.025)
    model_assumptions = Column(Text, default="Lumped thermal 1-state model, 1D Coulomb integration, load-step impedance.")
    provenance = Column(String(50), default="PROJECT_DEFINED")
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

class ThresholdConfig(Base):
    __tablename__ = "threshold_config"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    parameter_name = Column(String(50), unique=True, index=True, nullable=False)
    display_name = Column(String(100), nullable=False)
    unit = Column(String(20), nullable=False)
    normal_min = Column(Float, nullable=True)
    normal_max = Column(Float, nullable=True)
    monitor_min = Column(Float, nullable=True)
    monitor_max = Column(Float, nullable=True)
    warning_min = Column(Float, nullable=True)
    warning_max = Column(Float, nullable=True)
    attention_min = Column(Float, nullable=True)
    attention_max = Column(Float, nullable=True)
    description = Column(Text, default="")
    provenance = Column(String(50), default="PROJECT_DEFINED")
    is_editable = Column(Boolean, default=True)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

class ModelConfig(Base):
    __tablename__ = "model_config"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    model_key = Column(String(50), unique=True, index=True, nullable=False)
    model_version = Column(String(50), default="1.0.0-PROTOTYPE")
    debounce_samples = Column(Integer, default=3)
    hysteresis_samples = Column(Integer, default=5)
    composite_index_enabled = Column(Boolean, default=False)
    composite_w1_capacity = Column(Float, default=0.7)
    composite_w2_resistance = Column(Float, default=0.3)
    composite_alpha_scaling = Column(Float, default=1.0)
    provenance = Column(String(50), default="PROJECT_DEFINED")
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
