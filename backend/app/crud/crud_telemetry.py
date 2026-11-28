"""
CRUD operations for TelemetryReading and CycleData.
"""
from sqlalchemy.orm import Session
from typing import Optional, List
from datetime import datetime
from app.models.telemetry import TelemetryReading, CycleData

def get_latest_telemetry(db: Session, scenario_id: Optional[str] = None) -> Optional[TelemetryReading]:
    q = db.query(TelemetryReading)
    if scenario_id:
        q = q.filter(TelemetryReading.scenario_id == scenario_id)
    return q.order_by(TelemetryReading.timestamp.desc()).first()

def get_telemetry_history(
    db: Session,
    scenario_id: Optional[str] = None,
    cycle_number: Optional[int] = None,
    start_time: Optional[datetime] = None,
    end_time: Optional[datetime] = None,
    limit: int = 500,
    offset: int = 0
) -> List[TelemetryReading]:
    q = db.query(TelemetryReading)
    if scenario_id:
        q = q.filter(TelemetryReading.scenario_id == scenario_id)
    if cycle_number:
        q = q.filter(TelemetryReading.cycle_number == cycle_number)
    if start_time:
        q = q.filter(TelemetryReading.timestamp >= start_time)
    if end_time:
        q = q.filter(TelemetryReading.timestamp <= end_time)
    return q.order_by(TelemetryReading.timestamp.asc()).offset(offset).limit(limit).all()

def get_telemetry_count(
    db: Session,
    scenario_id: Optional[str] = None,
    cycle_number: Optional[int] = None
) -> int:
    q = db.query(TelemetryReading)
    if scenario_id:
        q = q.filter(TelemetryReading.scenario_id == scenario_id)
    if cycle_number:
        q = q.filter(TelemetryReading.cycle_number == cycle_number)
    return q.count()

def get_all_cycles(db: Session, scenario_id: Optional[str] = None) -> List[CycleData]:
    q = db.query(CycleData)
    if scenario_id:
        q = q.filter(CycleData.scenario_id == scenario_id)
    return q.order_by(CycleData.cycle_number.asc()).all()

def insert_telemetry_bulk(db: Session, readings: List[TelemetryReading]):
    db.bulk_save_objects(readings)
    db.commit()

def insert_cycles_bulk(db: Session, cycles: List[CycleData]):
    db.bulk_save_objects(cycles)
    db.commit()

def clear_scenario_data(db: Session, scenario_id: str):
    db.query(TelemetryReading).filter(TelemetryReading.scenario_id == scenario_id).delete()
    db.query(CycleData).filter(CycleData.scenario_id == scenario_id).delete()
    db.commit()
