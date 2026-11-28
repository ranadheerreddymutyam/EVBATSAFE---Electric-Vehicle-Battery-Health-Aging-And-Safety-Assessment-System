"""
Historical analytics multi-signal querying and CSV export.
"""
from fastapi import APIRouter, Depends, Query, Response
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from typing import Optional, List
from datetime import datetime
import io
import csv
from app.database import get_db
from app.schemas.common import APIResponse, PaginatedData
from app.schemas.telemetry import TelemetryReadingOut
from app.crud.crud_telemetry import get_telemetry_history, get_telemetry_count

router = APIRouter(prefix="/analytics", tags=["Historical Analytics"])

@router.get("/query", response_model=APIResponse[PaginatedData[TelemetryReadingOut]])
def query_historical_signals(
    scenario_id: Optional[str] = None,
    cycle_number: Optional[int] = None,
    start_time: Optional[datetime] = None,
    end_time: Optional[datetime] = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(200, ge=10, le=1000),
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

@router.get("/export/csv")
def export_historical_csv(
    scenario_id: Optional[str] = None,
    cycle_number: Optional[int] = None,
    db: Session = Depends(get_db)
):
    readings = get_telemetry_history(db, scenario_id=scenario_id, cycle_number=cycle_number, limit=5000)
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow([
        "timestamp", "voltage_v", "current_a", "temperature_batt_c", "temperature_ambient_c",
        "soc_percent", "power_kw", "c_rate", "joule_heating_kw", "delta_t_c", "cycle_number", "provenance"
    ])
    for r in readings:
        writer.writerow([
            r.timestamp.isoformat(), r.voltage_v, r.current_a, r.temperature_batt_c, r.temperature_ambient_c,
            r.soc_percent, r.power_kw, r.c_rate, r.joule_heating_kw, r.delta_t_c, r.cycle_number, r.provenance
        ])
    output.seek(0)
    return StreamingResponse(
        io.BytesIO(output.getvalue().encode("utf-8")),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename=ev_batsafe_telemetry_{scenario_id or 'all'}.csv"}
    )
