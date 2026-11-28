"""
Degradation analysis endpoints.
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import Optional
from app.database import get_db
from app.schemas.common import APIResponse
from app.schemas.degradation import DegradationAnalysisOut
from app.services.calculation_service import get_degradation_analysis_service

router = APIRouter(prefix="/degradation", tags=["Degradation Analysis"])

@router.get("/analysis", response_model=APIResponse[DegradationAnalysisOut])
def get_degradation_analysis(scenario_id: Optional[str] = None, db: Session = Depends(get_db)):
    data = get_degradation_analysis_service(db, scenario_id)
    return APIResponse(data=data)
