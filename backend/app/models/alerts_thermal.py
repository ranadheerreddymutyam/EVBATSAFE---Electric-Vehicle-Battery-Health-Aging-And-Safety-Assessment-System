"""
Alert events with flood-prevention debouncing and thermal event logs.
"""
from sqlalchemy import Column, Integer, String, Float, DateTime, Text, Index
from sqlalchemy.sql import func
from app.database import Base

class AlertEvent(Base):
    __tablename__ = "alert_events"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    event_id = Column(String(50), unique=True, index=True, nullable=False)
    parameter = Column(String(50), nullable=False)
    severity = Column(String(20), nullable=False)  # NORMAL, MONITOR, WARNING, ATTENTION
    status = Column(String(20), default="ACTIVE")  # ACTIVE, ACKNOWLEDGED, RESOLVED
    start_time = Column(DateTime, nullable=False)
    end_time = Column(DateTime, nullable=True)
    duration_seconds = Column(Integer, default=0)
    occurrence_count = Column(Integer, default=1)
    min_observed_value = Column(Float, nullable=False)
    max_observed_value = Column(Float, nullable=False)
    unit = Column(String(20), default="")
    threshold_reference = Column(String(100), default="Configured Engineering Reference")
    threshold_value = Column(Float, nullable=False)
    deviation = Column(Float, default=0.0)
    engineering_explanation = Column(Text, default="")
    recommended_consideration = Column(Text, default="Non-binding engineering advisory. Inspect telemetry and operating envelope.")
    scenario_id = Column(String(50), default="simulated_default")
    provenance = Column(String(50), default="DERIVED")
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    __table_args__ = (
        Index("idx_alert_status_severity", "status", "severity"),
    )

class ThermalEvent(Base):
    __tablename__ = "thermal_events"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    event_id = Column(String(50), unique=True, index=True, nullable=False)
    event_type = Column(String(50), default="ELEVATED_TEMPERATURE")
    severity = Column(String(20), default="WARNING")
    start_time = Column(DateTime, nullable=False)
    end_time = Column(DateTime, nullable=True)
    peak_temperature_c = Column(Float, nullable=False)
    peak_delta_t_c = Column(Float, nullable=False)
    peak_joule_heating_kw = Column(Float, default=0.0)
    cycle_number = Column(Integer, default=1)
    scenario_id = Column(String(50), default="simulated_default")
    notes = Column(Text, default="")
    provenance = Column(String(50), default="DERIVED")
    created_at = Column(DateTime, server_default=func.now())
