"""
Battery configuration endpoints.
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.common import APIResponse
from app.schemas.config import BatteryConfigOut, BatteryConfigUpdate
from app.crud.crud_config import get_active_battery_config, update_battery_config

router = APIRouter(prefix="/config", tags=["Configuration"])

@router.get("", response_model=APIResponse[BatteryConfigOut])
def get_config(db: Session = Depends(get_db)):
    cfg = get_active_battery_config(db)
    return APIResponse(data=BatteryConfigOut.model_validate(cfg))

@router.put("", response_model=APIResponse[BatteryConfigOut])
def update_config(update_data: BatteryConfigUpdate, db: Session = Depends(get_db)):
    cfg = update_battery_config(db, update_data)
    return APIResponse(data=BatteryConfigOut.model_validate(cfg), message="Battery configuration updated.")
