"""
Settings, Threshold configurations, and Model parameter endpoints.
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.schemas.common import APIResponse
from app.schemas.config import (
    ThresholdConfigOut, ThresholdConfigUpdate, ModelConfigOut, ModelConfigUpdate
)
from app.crud.crud_config import (
    get_all_thresholds, update_threshold, get_model_config, update_model_config
)

router = APIRouter(prefix="/settings", tags=["Settings & Model Info"])

@router.get("/thresholds", response_model=APIResponse[List[ThresholdConfigOut]])
def get_thresholds(db: Session = Depends(get_db)):
    thresholds = get_all_thresholds(db)
    return APIResponse(data=[ThresholdConfigOut.model_validate(t) for t in thresholds])

@router.put("/thresholds/{parameter_name}", response_model=APIResponse[ThresholdConfigOut])
def edit_threshold(parameter_name: str, update_data: ThresholdConfigUpdate, db: Session = Depends(get_db)):
    thresh = update_threshold(db, parameter_name, update_data)
    if not thresh:
        raise HTTPException(status_code=404, detail=f"Threshold parameter '{parameter_name}' not found.")
    return APIResponse(data=ThresholdConfigOut.model_validate(thresh), message=f"Threshold '{parameter_name}' updated.")

@router.get("/model", response_model=APIResponse[ModelConfigOut])
def get_model(db: Session = Depends(get_db)):
    model_cfg = get_model_config(db)
    return APIResponse(data=ModelConfigOut.model_validate(model_cfg))

@router.put("/model", response_model=APIResponse[ModelConfigOut])
def edit_model(update_data: ModelConfigUpdate, db: Session = Depends(get_db)):
    model_cfg = update_model_config(db, update_data)
    return APIResponse(data=ModelConfigOut.model_validate(model_cfg), message="Model parameters updated.")
