"""
Global Application Configuration for EV-BATSAFE.
"""
from pydantic_settings import BaseSettings
from pydantic import ConfigDict
import os

_BACKEND_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
_DB_PATH = os.path.join(_BACKEND_DIR, "ev_batsafe.db").replace("\\", "/")

class Settings(BaseSettings):
    model_config = ConfigDict(extra="allow")

    PROJECT_NAME: str = "EV-BATSAFE"
    VERSION: str = "1.0.0-PROTOTYPE"
    DESCRIPTION: str = "Electric Vehicle Battery Health, Aging and Safety Assessment System"
    API_V1_STR: str = "/api"
    
    # Absolute Database URL
    DATABASE_URL: str = f"sqlite:///{_DB_PATH}"
    
    # Active Scenario
    DEFAULT_SCENARIO: str = "normal_aging"
    
    # Physical/Engineering Constants (Default NMC 96S1P)
    DEFAULT_CHEMISTRY: str = "NMC (Lithium Nickel Manganese Cobalt Oxide)"
    DEFAULT_SERIES_CELLS: int = 96
    DEFAULT_PARALLEL_STRINGS: int = 1
    DEFAULT_RATED_CAPACITY_AH: float = 100.0
    DEFAULT_NOMINAL_CELL_VOLTAGE_V: float = 3.7
    DEFAULT_MIN_CELL_VOLTAGE_V: float = 2.8
    DEFAULT_MAX_CELL_VOLTAGE_V: float = 4.2
    DEFAULT_BASELINE_RESISTANCE_OHM: float = 0.025  # 25 mOhm
    
    # Alert Engine Parameters
    DEBOUNCE_CONSECUTIVE_SAMPLES: int = 3
    HYSTERESIS_RECOVERY_SAMPLES: int = 5
    
    # Composite Health Index Settings
    COMPOSITE_INDEX_ENABLED: bool = False
    COMPOSITE_W1_CAPACITY: float = 0.7
    COMPOSITE_W2_RESISTANCE: float = 0.3
    COMPOSITE_ALPHA_SCALING: float = 1.0

settings = Settings()
