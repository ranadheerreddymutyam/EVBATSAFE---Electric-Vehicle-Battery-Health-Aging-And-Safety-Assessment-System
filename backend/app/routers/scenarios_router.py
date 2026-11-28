"""
Scenario selection and data regeneration endpoints.
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Dict, Any, List
from app.database import get_db
from app.schemas.common import APIResponse
from app.services.scenario_engine import generate_and_seed_scenario, SCENARIO_METADATA

router = APIRouter(prefix="/scenarios", tags=["Deterministic Synthetic Scenarios"])

class ScenarioItemOut(BaseModel):
    scenario_id: str
    name: str
    description: str
    total_cycles: int
    ambient_temp_c: float
    seed: int

class ScenarioSwitchRequest(BaseModel):
    scenario_id: str

@router.get("", response_model=APIResponse[List[ScenarioItemOut]])
def list_scenarios():
    items = [
        ScenarioItemOut(
            scenario_id=k,
            name=v["name"],
            description=v["description"],
            total_cycles=v["total_cycles"],
            ambient_temp_c=v["ambient_temp"],
            seed=v["seed"]
        )
        for k, v in SCENARIO_METADATA.items()
    ]
    return APIResponse(data=items)

@router.post("/switch", response_model=APIResponse[Dict[str, Any]])
def switch_scenario(req: ScenarioSwitchRequest, db: Session = Depends(get_db)):
    if req.scenario_id not in SCENARIO_METADATA:
        raise HTTPException(status_code=400, detail=f"Unknown scenario ID '{req.scenario_id}'. Available: {list(SCENARIO_METADATA.keys())}")
    
    result = generate_and_seed_scenario(db, req.scenario_id)
    return APIResponse(data=result, message=f"Scenario switched to '{result['name']}'. Telemetry and calculations updated.")
