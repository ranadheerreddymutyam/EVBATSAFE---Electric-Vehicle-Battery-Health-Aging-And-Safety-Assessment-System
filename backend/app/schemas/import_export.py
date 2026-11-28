"""
Data import and export schemas.
"""
from pydantic import BaseModel, ConfigDict
from typing import Optional, List, Dict, Any
from datetime import datetime

class ImportPreviewRow(BaseModel):
    timestamp: str
    voltage_v: float
    current_a: float
    temperature_batt_c: float
    temperature_ambient_c: float
    soc_percent: Optional[float] = None
    cycle_number: Optional[int] = 1

class ImportValidationResult(BaseModel):
    is_valid: bool
    record_count: int
    schema_version: str
    detected_columns: List[str]
    missing_required_columns: List[str]
    sample_preview: List[Dict[str, Any]]
    warnings: List[str]
    errors: List[str]
    provenance: str = "SIMULATED"

class ImportRunOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    import_id: str
    file_name: str
    file_type: str
    record_count: int
    schema_version: str
    warnings_json: List[str]
    errors_json: List[str]
    status: str
    provenance: str
    created_at: datetime
