"""
Report generation and output schemas.
"""
from pydantic import BaseModel, ConfigDict
from typing import Optional, List, Dict, Any
from datetime import datetime
from .config import BatteryConfigOut
from .health import HealthEstimateOut
from .thermal import ThermalStatsOut
from .alerts import AlertEventOut

class ReportSummaryData(BaseModel):
    battery_config: BatteryConfigOut
    health_estimate: HealthEstimateOut
    thermal_stats: ThermalStatsOut
    active_alerts: List[AlertEventOut]
    total_cycles_analyzed: int
    key_metrics_table: List[Dict[str, Any]]
    methodology_assumptions: List[str]
    limitations: List[str]
    recommended_monitoring: List[str]

class ReportOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    report_id: str
    title: str
    header_notice: str
    scenario_id: str
    config_version: str
    summary_data: Dict[str, Any]
    observations_json: List[str]
    recommendations_json: List[str]
    methodology_text: str
    limitations_text: str
    provenance: str
    created_at: datetime
