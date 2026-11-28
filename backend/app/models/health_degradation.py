"""
Point-in-time health estimates and degradation rate metrics.
"""
from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime
from sqlalchemy.sql import func
from app.database import Base

class HealthEstimate(Base):
    __tablename__ = "health_estimates"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    timestamp = Column(DateTime, server_default=func.now(), index=True)
    cycle_number = Column(Integer, default=1)
    scenario_id = Column(String(50), default="simulated_default")
    usable_capacity_ah = Column(Float, nullable=False)
    rated_capacity_ah = Column(Float, default=100.0)
    capacity_soh_percent = Column(Float, nullable=False)
    capacity_fade_percent = Column(Float, nullable=False)
    current_resistance_ohm = Column(Float, nullable=False)
    baseline_resistance_ohm = Column(Float, default=0.025)
    resistance_growth_percent = Column(Float, nullable=False)
    resistance_increase_ohm = Column(Float, nullable=False)
    composite_health_index = Column(Float, nullable=True)
    is_composite_enabled = Column(Boolean, default=False)
    provenance = Column(String(50), default="ESTIMATED")
    config_version = Column(String(50), default="v1.0-NMC-96S")
    model_version = Column(String(50), default="1.0.0-PROTOTYPE")

class DegradationMetric(Base):
    __tablename__ = "degradation_metrics"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    cycle_number = Column(Integer, index=True, nullable=False)
    scenario_id = Column(String(50), default="simulated_default")
    capacity_loss_rate_per_cycle = Column(Float, default=0.0)  # % / cycle
    resistance_growth_rate_per_cycle = Column(Float, default=0.0)  # % / cycle
    cumulative_capacity_loss_ah = Column(Float, default=0.0)
    cumulative_energy_throughput_kwh = Column(Float, default=0.0)
    provenance = Column(String(50), default="DERIVED")
    created_at = Column(DateTime, server_default=func.now())
