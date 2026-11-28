"""
Telemetry and Cycle historical endpoints.
"""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import Optional, List
from datetime import datetime
from app.database import get_db
from app.schemas.common import APIResponse, PaginatedData
from app.schemas.telemetry import TelemetryReadingOut, CycleDataOut
from app.crud.crud_telemetry import (
    get_latest_telemetry, get_telemetry_history, get_telemetry_count, get_all_cycles
)

router = APIRouter(prefix="/telemetry", tags=["Telemetry"])

@router.get("/latest", response_model=APIResponse[TelemetryReadingOut])
def get_latest(scenario_id: Optional[str] = None, db: Session = Depends(get_db)):
    latest = get_latest_telemetry(db, scenario_id)
    if not latest:
        raise HTTPException(status_code=404, detail="No telemetry available.")
    return APIResponse(data=TelemetryReadingOut.model_validate(latest))

@router.get("/history", response_model=APIResponse[PaginatedData[TelemetryReadingOut]])
def get_history(
    scenario_id: Optional[str] = None,
    cycle_number: Optional[int] = None,
    start_time: Optional[datetime] = None,
    end_time: Optional[datetime] = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(100, ge=10, le=1000),
    db: Session = Depends(get_db)
):
    offset = (page - 1) * page_size
    readings = get_telemetry_history(
        db, scenario_id=scenario_id, cycle_number=cycle_number,
        start_time=start_time, end_time=end_time, limit=page_size, offset=offset
    )
    total = get_telemetry_count(db, scenario_id=scenario_id, cycle_number=cycle_number)
    items = [TelemetryReadingOut.model_validate(r) for r in readings]
    pages = (total + page_size - 1) // page_size if total > 0 else 1

    return APIResponse(data=PaginatedData(
        items=items, total=total, page=page, page_size=page_size, pages=pages
    ))

@router.get("/cycles", response_model=APIResponse[List[CycleDataOut]])
def get_cycles(scenario_id: Optional[str] = None, db: Session = Depends(get_db)):
    cycles = get_all_cycles(db, scenario_id)
    return APIResponse(data=[CycleDataOut.model_validate(c) for c in cycles])
