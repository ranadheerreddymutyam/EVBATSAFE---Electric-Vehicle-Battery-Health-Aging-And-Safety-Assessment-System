"""
Data import audit logs and persistent technical assessment reports.
"""
from sqlalchemy import Column, Integer, String, Float, DateTime, Text, JSON
from sqlalchemy.sql import func
from app.database import Base

class ImportRun(Base):
    __tablename__ = "import_runs"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    import_id = Column(String(50), unique=True, index=True, nullable=False)
    file_name = Column(String(255), nullable=False)
    file_type = Column(String(20), nullable=False)  # CSV, JSON
    record_count = Column(Integer, default=0)
    schema_version = Column(String(50), default="1.0.0-MATLAB-SCHEMA")
    warnings_json = Column(JSON, default=list)
    errors_json = Column(JSON, default=list)
    status = Column(String(30), default="COMPLETED")  # COMPLETED, REJECTED, PARTIAL
    provenance = Column(String(50), default="SIMULATED")
    created_at = Column(DateTime, server_default=func.now())

class Report(Base):
    __tablename__ = "reports"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    report_id = Column(String(50), unique=True, index=True, nullable=False)
    title = Column(String(255), default="EV-BATSAFE Technical Assessment")
    header_notice = Column(String(255), default="PROTOTYPE ENGINEERING ASSESSMENT")
    scenario_id = Column(String(50), default="normal_aging")
    config_version = Column(String(50), default="v1.0-NMC-96S")
    summary_data = Column(JSON, nullable=False)
    observations_json = Column(JSON, default=list)
    recommendations_json = Column(JSON, default=list)
    methodology_text = Column(Text, default="")
    limitations_text = Column(Text, default="")
    provenance = Column(String(50), default="DERIVED")
    created_at = Column(DateTime, server_default=func.now())
