"""
CRUD operations for ImportRun and Report.
"""
from sqlalchemy.orm import Session
from typing import Optional, List
from app.models.imports_reports import ImportRun, Report

def create_import_run(db: Session, run: ImportRun) -> ImportRun:
    db.add(run)
    db.commit()
    db.refresh(run)
    return run

def get_import_runs(db: Session, limit: int = 50) -> List[ImportRun]:
    return db.query(ImportRun).order_by(ImportRun.created_at.desc()).limit(limit).all()

def create_report(db: Session, report: Report) -> Report:
    db.add(report)
    db.commit()
    db.refresh(report)
    return report

def get_all_reports(db: Session, scenario_id: Optional[str] = None, limit: int = 50) -> List[Report]:
    q = db.query(Report)
    if scenario_id:
        q = q.filter(Report.scenario_id == scenario_id)
    return q.order_by(Report.created_at.desc()).limit(limit).all()

def get_report_by_id(db: Session, report_id: str) -> Optional[Report]:
    return db.query(Report).filter(Report.report_id == report_id).first()
