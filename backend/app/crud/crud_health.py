"""
CRUD operations for HealthEstimate and DegradationMetric.
"""
from sqlalchemy.orm import Session
from typing import Optional, List
from app.models.health_degradation import HealthEstimate, DegradationMetric

def get_latest_health_estimate(db: Session, scenario_id: Optional[str] = None) -> Optional[HealthEstimate]:
    q = db.query(HealthEstimate)
    if scenario_id:
        q = q.filter(HealthEstimate.scenario_id == scenario_id)
    return q.order_by(HealthEstimate.timestamp.desc()).first()

def get_degradation_metrics(db: Session, scenario_id: Optional[str] = None) -> List[DegradationMetric]:
    q = db.query(DegradationMetric)
    if scenario_id:
        q = q.filter(DegradationMetric.scenario_id == scenario_id)
    return q.order_by(DegradationMetric.cycle_number.asc()).all()

def insert_health_estimate(db: Session, estimate: HealthEstimate) -> HealthEstimate:
    db.add(estimate)
    db.commit()
    db.refresh(estimate)
    return estimate

def insert_degradation_metrics(db: Session, metrics: List[DegradationMetric]):
    db.bulk_save_objects(metrics)
    db.commit()

def clear_health_data(db: Session, scenario_id: str):
    db.query(HealthEstimate).filter(HealthEstimate.scenario_id == scenario_id).delete()
    db.query(DegradationMetric).filter(DegradationMetric.scenario_id == scenario_id).delete()
    db.commit()
