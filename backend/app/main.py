"""
FastAPI Main Application Entrypoint for EV-BATSAFE.
"""
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import logging

from app.config import settings
from app.database import Base, engine, SessionLocal
from app.crud.crud_config import init_default_thresholds, get_active_battery_config, get_model_config
from app.services.scenario_engine import generate_and_seed_scenario, SCENARIO_METADATA
from app.crud.crud_telemetry import get_latest_telemetry

from app.routers import (
    config_router, telemetry_router, health_router, degradation_router,
    thermal_router, alerts_router, analytics_router, import_router,
    reports_router, settings_router, scenarios_router
)

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger("ev_batsafe")

# Initialize DB Tables
Base.metadata.create_all(bind=engine)

def init_app_state():
    """Initializes default tables, config, thresholds, and seeds all 7 scenarios."""
    db = SessionLocal()
    try:
        get_active_battery_config(db)
        init_default_thresholds(db)
        get_model_config(db)
        
        # Pre-seed scenarios if not present
        for sc_id in SCENARIO_METADATA.keys():
            existing = get_latest_telemetry(db, sc_id)
            if not existing:
                logger.info(f"Seeding scenario '{sc_id}' into database...")
                generate_and_seed_scenario(db, sc_id)
        logger.info("All scenarios initialized successfully.")
    finally:
        db.close()

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting EV-BATSAFE Backend...")
    init_app_state()
    yield
    logger.info("Shutting down EV-BATSAFE Backend...")

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description=settings.DESCRIPTION,
    openapi_url="/api/openapi.json",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Global error handling request {request.url}: {str(exc)}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "status": "error",
            "message": "Internal server processing error in EV-BATSAFE calculation pipeline.",
            "detail": str(exc)
        }
    )

app.include_router(config_router.router, prefix=settings.API_V1_STR)
app.include_router(telemetry_router.router, prefix=settings.API_V1_STR)
app.include_router(health_router.router, prefix=settings.API_V1_STR)
app.include_router(degradation_router.router, prefix=settings.API_V1_STR)
app.include_router(thermal_router.router, prefix=settings.API_V1_STR)
app.include_router(alerts_router.router, prefix=settings.API_V1_STR)
app.include_router(analytics_router.router, prefix=settings.API_V1_STR)
app.include_router(import_router.router, prefix=settings.API_V1_STR)
app.include_router(reports_router.router, prefix=settings.API_V1_STR)
app.include_router(settings_router.router, prefix=settings.API_V1_STR)
app.include_router(scenarios_router.router, prefix=settings.API_V1_STR)

@app.get("/")
def root():
    return {
        "system": settings.PROJECT_NAME,
        "version": settings.VERSION,
        "status": "operational",
        "description": settings.DESCRIPTION,
        "docs_url": "/api/docs",
        "sign_convention": "I > 0: Discharge, I < 0: Charge, I = 0: Rest",
        "classification": "SIMULATED / DEMONSTRATION DATA"
    }
