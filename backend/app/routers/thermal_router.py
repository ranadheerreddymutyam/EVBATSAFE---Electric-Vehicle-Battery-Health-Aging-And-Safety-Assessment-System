"""
Thermal and operating conditions endpoints.
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import Optional, List
from app.database import get_db
from app.schemas.common import APIResponse
from app.schemas.thermal import ThermalStatsOut, ThermalEventOut
from app.crud.crud_alerts import get_thermal_events
from app.services.calculation_service import get_thermal_stats_service

router = APIRouter(prefix="/thermal", tags=["Thermal & Operating Conditions"])

@router.get("/stats", response_model=APIResponse[ThermalStatsOut])
def get_thermal_stats(scenario_id: Optional[str] = None, db: Session = Depends(get_db)):
    try:
        data = get_thermal_stats_service(db, scenario_id)
        return APIResponse(data=data)
    except ValueError as ve:
        raise HTTPException(status_code=404, detail=str(ve))

@router.get("/events", response_model=APIResponse[List[ThermalEventOut]])
def get_thermal_event_list(scenario_id: Optional[str] = None, limit: int = 50, db: Session = Depends(get_db)):
    events = get_thermal_events(db, scenario_id, limit)
    return APIResponse(data=[ThermalEventOut.model_validate(e) for e in events])
