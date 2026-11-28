"""
Time-series telemetry readings and cycle summaries.
"""
from sqlalchemy import Column, Integer, String, Float, DateTime, Index
from sqlalchemy.sql import func
from app.database import Base

class TelemetryReading(Base):
    __tablename__ = "telemetry"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    timestamp = Column(DateTime, index=True, nullable=False)
    voltage_v = Column(Float, nullable=False)
    current_a = Column(Float, nullable=False)
    temperature_batt_c = Column(Float, nullable=False)
    temperature_ambient_c = Column(Float, nullable=False)
    soc_percent = Column(Float, nullable=False)
    power_kw = Column(Float, nullable=False)
    c_rate = Column(Float, nullable=False)
    joule_heating_kw = Column(Float, nullable=False)
    delta_t_c = Column(Float, nullable=False)
    cycle_number = Column(Integer, index=True, default=1)
    scenario_id = Column(String(50), index=True, default="simulated_default")
    provenance = Column(String(50), default="SIMULATED")
    config_version = Column(String(50), default="v1.0-NMC-96S")
    created_at = Column(DateTime, server_default=func.now())

    __table_args__ = (
        Index("idx_telemetry_time_scenario", "scenario_id", "timestamp"),
    )

class CycleData(Base):
    __tablename__ = "cycle_data"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    cycle_number = Column(Integer, index=True, nullable=False)
    scenario_id = Column(String(50), index=True, default="simulated_default")
    timestamp_start = Column(DateTime, nullable=False)
    timestamp_end = Column(DateTime, nullable=False)
    usable_capacity_ah = Column(Float, nullable=False)
    soh_capacity_percent = Column(Float, nullable=False)
    capacity_fade_percent = Column(Float, nullable=False)
    internal_resistance_ohm = Column(Float, nullable=False)
    resistance_growth_percent = Column(Float, nullable=False)
    resistance_increase_ohm = Column(Float, nullable=False)
    dod_percent = Column(Float, nullable=False)
    energy_throughput_kwh = Column(Float, default=0.0)
    ah_throughput = Column(Float, default=0.0)
    avg_temperature_c = Column(Float, default=25.0)
    max_temperature_c = Column(Float, default=25.0)
    max_c_rate = Column(Float, default=1.0)
    provenance = Column(String(50), default="SIMULATED")
    config_version = Column(String(50), default="v1.0-NMC-96S")
    created_at = Column(DateTime, server_default=func.now())

    __table_args__ = (
        Index("idx_cycle_scenario_num", "scenario_id", "cycle_number"),
    )
