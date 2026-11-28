"""
SQLAlchemy 2.0 Database Models for EV-BATSAFE.
"""
from app.database import Base
from .battery_config import BatteryConfig, ThresholdConfig, ModelConfig
from .telemetry import TelemetryReading, CycleData
from .health_degradation import HealthEstimate, DegradationMetric
from .alerts_thermal import AlertEvent, ThermalEvent
from .imports_reports import ImportRun, Report

__all__ = [
    "Base",
    "BatteryConfig",
    "ThresholdConfig",
    "ModelConfig",
    "TelemetryReading",
    "CycleData",
    "HealthEstimate",
    "DegradationMetric",
    "AlertEvent",
    "ThermalEvent",
    "ImportRun",
    "Report"
]
