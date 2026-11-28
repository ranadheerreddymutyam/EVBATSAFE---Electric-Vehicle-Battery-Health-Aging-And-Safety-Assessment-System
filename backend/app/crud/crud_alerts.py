"""
CRUD operations for AlertEvent and ThermalEvent.
"""
from sqlalchemy.orm import Session
from typing import Optional, List
from datetime import datetime
from app.models.alerts_thermal import AlertEvent, ThermalEvent

def get_alerts_filtered(
    db: Session,
    scenario_id: Optional[str] = None,
    status: Optional[str] = None,
    severity: Optional[str] = None,
    parameter: Optional[str] = None,
    limit: int = 100,
    offset: int = 0
) -> List[AlertEvent]:
    q = db.query(AlertEvent)
    if scenario_id:
        q = q.filter(AlertEvent.scenario_id == scenario_id)
    if status:
        q = q.filter(AlertEvent.status == status)
    if severity:
        q = q.filter(AlertEvent.severity == severity)
    if parameter:
        q = q.filter(AlertEvent.parameter == parameter)
    return q.order_by(AlertEvent.created_at.desc()).offset(offset).limit(limit).all()

def get_alert_by_event_id(db: Session, event_id: str) -> Optional[AlertEvent]:
    return db.query(AlertEvent).filter(AlertEvent.event_id == event_id).first()

def update_alert_status(db: Session, event_id: str, new_status: str, notes: Optional[str] = None) -> Optional[AlertEvent]:
    alert = get_alert_by_event_id(db, event_id)
    if not alert:
        return None
    alert.status = new_status
    if notes:
        alert.engineering_explanation += f" [User Note: {notes}]"
    if new_status == "RESOLVED" and not alert.end_time:
        alert.end_time = datetime.utcnow()
    db.commit()
    db.refresh(alert)
    return alert

def get_thermal_events(db: Session, scenario_id: Optional[str] = None, limit: int = 100) -> List[ThermalEvent]:
    q = db.query(ThermalEvent)
    if scenario_id:
        q = q.filter(ThermalEvent.scenario_id == scenario_id)
    return q.order_by(ThermalEvent.start_time.desc()).limit(limit).all()

def insert_alerts_bulk(db: Session, alerts: List[AlertEvent]):
    db.bulk_save_objects(alerts)
    db.commit()

def insert_thermal_events_bulk(db: Session, events: List[ThermalEvent]):
    db.bulk_save_objects(events)
    db.commit()

def clear_alerts_and_thermal(db: Session, scenario_id: str):
    db.query(AlertEvent).filter(AlertEvent.scenario_id == scenario_id).delete()
    db.query(ThermalEvent).filter(ThermalEvent.scenario_id == scenario_id).delete()
    db.commit()
