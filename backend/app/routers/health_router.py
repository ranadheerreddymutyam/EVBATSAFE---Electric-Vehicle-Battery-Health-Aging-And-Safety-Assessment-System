"""
Battery health and overview endpoints.
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional
from app.database import get_db
from app.schemas.common import APIResponse, CalculationResultOut
from app.schemas.health import BatteryOverviewOut, HealthEstimateOut
from app.crud.crud_health import get_latest_health_estimate
from app.services.calculation_service import get_battery_overview_service
from app.engineering.coulomb_counting import calculate_soc_step
from app.engineering.resistance import calculate_resistance_step
from app.crud.crud_config import get_active_battery_config

router = APIRouter(prefix="/health", tags=["Battery Health"])

@router.get("/overview", response_model=APIResponse[BatteryOverviewOut])
def get_overview(scenario_id: Optional[str] = None, db: Session = Depends(get_db)):
    try:
        data = get_battery_overview_service(db, scenario_id)
        return APIResponse(data=data)
    except ValueError as ve:
        raise HTTPException(status_code=404, detail=str(ve))

@router.get("/estimate", response_model=APIResponse[HealthEstimateOut])
def get_estimate(scenario_id: Optional[str] = None, db: Session = Depends(get_db)):
    est = get_latest_health_estimate(db, scenario_id)
    if not est:
        raise HTTPException(status_code=404, detail="No health estimate record available.")
    return APIResponse(data=HealthEstimateOut.model_validate(est))

@router.get("/calculate/soc-step", response_model=APIResponse[CalculationResultOut])
def calculate_single_soc_step(
    soc_prev: float = Query(..., ge=0.0, le=100.0),
    current_a: float = Query(...),
    dt_seconds: float = Query(1.0, gt=0.0),
    db: Session = Depends(get_db)
):
    cfg = get_active_battery_config(db)
    res = calculate_soc_step(soc_prev, current_a, dt_seconds, cfg.rated_capacity_ah)
    return APIResponse(data=CalculationResultOut.model_validate(res))

@router.get("/calculate/resistance-step", response_model=APIResponse[CalculationResultOut])
def calculate_single_r_step(
    delta_v: float = Query(...),
    delta_i: float = Query(...)
):
    try:
        res = calculate_resistance_step(delta_v, delta_i)
        return APIResponse(data=CalculationResultOut.model_validate(res))
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
