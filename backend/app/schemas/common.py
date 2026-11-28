"""
Common Pydantic v2 schemas and response wrappers.
"""
from pydantic import BaseModel, ConfigDict, Field
from typing import Generic, TypeVar, Optional, List, Any, Dict
from datetime import datetime
from enum import Enum

T = TypeVar("T")

class ProvenanceType(str, Enum):
    MEASURED = "MEASURED"
    SIMULATED = "SIMULATED"
    ESTIMATED = "ESTIMATED"
    DERIVED = "DERIVED"
    PROJECT_DEFINED = "PROJECT_DEFINED"

class SeverityEnum(str, Enum):
    NORMAL = "NORMAL"
    MONITOR = "MONITOR"
    WARNING = "WARNING"
    ATTENTION = "ATTENTION"

class AlertStatusEnum(str, Enum):
    ACTIVE = "ACTIVE"
    ACKNOWLEDGED = "ACKNOWLEDGED"
    RESOLVED = "RESOLVED"

class CalculationResultOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    value: float
    unit: str
    formula: str
    inputs: Dict[str, Any]
    provenance: str
    timestamp: Optional[str] = None
    model_version: str

class ResponseMeta(BaseModel):
    timestamp: str = Field(default_factory=lambda: datetime.utcnow().isoformat())
    model_version: str = "1.0.0-PROTOTYPE"
    config_version: str = "v1.0-NMC-96S"
    scenario_id: str = "normal_aging"
    data_classification: str = "SIMULATED / DEMONSTRATION DATA"
    legal_notice: str = "Non-binding engineering decision-support tool. Not a BMS replacement. Configured Engineering Reference."

class APIResponse(BaseModel, Generic[T]):
    status: str = "success"
    data: T
    meta: ResponseMeta = Field(default_factory=ResponseMeta)
    message: Optional[str] = None

class PaginatedData(BaseModel, Generic[T]):
    items: List[T]
    total: int
    page: int
    page_size: int
    pages: int
