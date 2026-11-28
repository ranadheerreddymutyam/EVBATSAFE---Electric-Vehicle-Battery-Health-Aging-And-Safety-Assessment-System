"""
Alert events and management schemas.
"""
from pydantic import BaseModel, ConfigDict
from typing import Optional, List
from datetime import datetime

class AlertEventOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    event_id: str
    parameter: str
    severity: str
    status: str
    start_time: datetime
    end_time: Optional[datetime] = None
    duration_seconds: int
    occurrence_count: int
    min_observed_value: float
    max_observed_value: float
    unit: str
    threshold_reference: str
    threshold_value: float
    deviation: float
    engineering_explanation: str
    recommended_consideration: str
    scenario_id: str
    provenance: str
    created_at: datetime
    updated_at: Optional[datetime] = None

class AlertActionRequest(BaseModel):
    status: str  # ACKNOWLEDGED, RESOLVED
    notes: Optional[str] = None
