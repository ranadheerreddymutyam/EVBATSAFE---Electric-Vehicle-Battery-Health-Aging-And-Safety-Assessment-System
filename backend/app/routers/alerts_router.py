"""
Grouped alert events and acknowledge/resolve actions.
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional, List
from app.database import get_db
from app.schemas.common import APIResponse
from app.schemas.alerts import AlertEventOut, AlertActionRequest
from app.crud.crud_alerts import get_alerts_filtered, update_alert_status

router = APIRouter(prefix="/alerts", tags=["Alerts & Safety"])

@router.get("", response_model=APIResponse[List[AlertEventOut]])
def get_alerts(
    scenario_id: Optional[str] = None,
    status: Optional[str] = None,
    severity: Optional[str] = None,
    parameter: Optional[str] = None,
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db)
):
    alerts = get_alerts_filtered(
        db, scenario_id=scenario_id, status=status, severity=severity, parameter=parameter, limit=limit
    )
    return APIResponse(data=[AlertEventOut.model_validate(a) for a in alerts])

@router.post("/{event_id}/action", response_model=APIResponse[AlertEventOut])
def take_alert_action(event_id: str, req: AlertActionRequest, db: Session = Depends(get_db)):
    updated = update_alert_status(db, event_id, req.status.upper(), req.notes)
    if not updated:
        raise HTTPException(status_code=404, detail=f"Alert event '{event_id}' not found.")
    return APIResponse(data=AlertEventOut.model_validate(updated), message=f"Alert {event_id} marked as {req.status}.")
