"""
MATLAB & external dataset import boundary.
"""
from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException
from fastapi.responses import Response, JSONResponse
from sqlalchemy.orm import Session
from typing import List
import json
from app.database import get_db
from app.schemas.common import APIResponse
from app.schemas.import_export import ImportValidationResult, ImportRunOut
from app.crud.crud_reports import get_import_runs
from app.services.import_service import validate_import_data, execute_import_pipeline

router = APIRouter(prefix="/import", tags=["MATLAB / Data Import"])

@router.post("/preview", response_model=APIResponse[ImportValidationResult])
async def preview_import_file(file: UploadFile = File(...)):
    contents = await file.read()
    file_type = "csv" if file.filename.endswith(".csv") else "json"
    result = validate_import_data(contents, file.filename, file_type)
    return APIResponse(data=ImportValidationResult.model_validate(result))

@router.post("/execute")
async def execute_import(
    file: UploadFile = File(...),
    target_scenario_id: str = Form("imported_custom"),
    db: Session = Depends(get_db)
):
    contents = await file.read()
    file_type = "csv" if file.filename.endswith(".csv") else "json"
    result = execute_import_pipeline(db, contents, file.filename, file_type, target_scenario_id)
    if not result.get("success"):
        return JSONResponse(status_code=400, content={"status": "error", "message": "Import validation failed.", "details": result})
    return {"status": "success", "data": result, "message": f"Imported {result['record_count']} telemetry records."}

@router.get("/runs", response_model=APIResponse[List[ImportRunOut]])
def list_import_runs(db: Session = Depends(get_db)):
    runs = get_import_runs(db)
    return APIResponse(data=[ImportRunOut.model_validate(r) for r in runs])

@router.get("/template/csv")
def download_sample_csv():
    sample = (
        "timestamp,voltage,current,temperature_batt,temperature_ambient,soc,cycle_number\n"
        "2026-09-21T10:00:00,380.5,25.4,24.8,23.5,85.0,1\n"
        "2026-09-21T10:00:10,378.2,50.1,25.2,23.5,84.8,1\n"
        "2026-09-21T10:00:20,382.0,-15.2,25.4,23.5,84.9,1\n"
        "2026-09-21T10:00:30,379.8,10.0,25.5,23.5,84.8,1\n"
    )
    return Response(
        content=sample,
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=sample_ev_batsafe_telemetry.csv"}
    )

@router.get("/template/schema")
def download_schema_definition():
    schema = {
        "$schema": "http://json-schema.org/draft-07/schema#",
        "title": "EV-BATSAFE MATLAB/Simulink Telemetry Export Schema",
        "version": "1.0.0-MATLAB-SCHEMA",
        "description": "Standard schema for importing pack-level EV battery simulation or test telemetry into EV-BATSAFE.",
        "sign_convention": "I > 0: Discharge (current leaving battery), I < 0: Charge (current entering battery), I = 0: Rest",
        "required_fields": [
            {"name": "timestamp", "type": "string (ISO 8601)", "description": "Sample timestamp e.g. 2026-09-21T10:00:00"},
            {"name": "voltage", "type": "number (V)", "description": "Pack terminal voltage across series string"},
            {"name": "current", "type": "number (A)", "description": "Signed current (I > 0 discharge, I < 0 charge)"},
            {"name": "temperature_batt", "type": "number (°C)", "description": "Battery pack core/case temperature"},
            {"name": "temperature_ambient", "type": "number (°C)", "description": "Ambient environmental temperature"}
        ],
        "optional_fields": [
            {"name": "soc", "type": "number (%)", "description": "State of Charge [0.0 - 100.0]"},
            {"name": "cycle_number", "type": "integer", "description": "Cycle iteration sequence number"},
            {"name": "config_version", "type": "string", "description": "Battery pack configuration version"}
        ]
    }
    return Response(
        content=json.dumps(schema, indent=2),
        media_type="application/json",
        headers={"Content-Disposition": "attachment; filename=ev_batsafe_schema_definition.json"}
    )
