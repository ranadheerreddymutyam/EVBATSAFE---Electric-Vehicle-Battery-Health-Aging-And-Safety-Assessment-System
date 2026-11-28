"""
CRUD operations for BatteryConfig, ThresholdConfig, ModelConfig.
"""
from sqlalchemy.orm import Session
from typing import Optional, List
from app.models.battery_config import BatteryConfig, ThresholdConfig, ModelConfig
from app.schemas.config import BatteryConfigUpdate, ThresholdConfigUpdate, ModelConfigUpdate

def get_active_battery_config(db: Session) -> Optional[BatteryConfig]:
    cfg = db.query(BatteryConfig).filter(BatteryConfig.is_active == True).first()
    if not cfg:
        cfg = BatteryConfig(
            config_version="v1.0-NMC-96S",
            pack_name="EV Pack NMC-96S1P Demo",
            chemistry="NMC (Lithium Nickel Manganese Cobalt Oxide)",
            series_cells=96,
            parallel_strings=1,
            rated_capacity_ah=100.0,
            nominal_cell_voltage_v=3.7,
            min_cell_voltage_v=2.8,
            max_cell_voltage_v=4.2,
            nominal_pack_voltage_v=355.2,
            baseline_resistance_ohm=0.025,
            model_assumptions="Lumped thermal 1-state model, 1D Coulomb integration, load-step impedance.",
            provenance="PROJECT_DEFINED",
            is_active=True
        )
        db.add(cfg)
        db.commit()
        db.refresh(cfg)
    return cfg

def update_battery_config(db: Session, update_data: BatteryConfigUpdate) -> BatteryConfig:
    cfg = get_active_battery_config(db)
    for key, val in update_data.model_dump(exclude_unset=True).items():
        if val is not None:
            setattr(cfg, key, val)
    if update_data.series_cells or update_data.nominal_cell_voltage_v:
        cfg.nominal_pack_voltage_v = round(cfg.series_cells * cfg.nominal_cell_voltage_v, 2)
    db.commit()
    db.refresh(cfg)
    return cfg

def init_default_thresholds(db: Session):
    defaults = [
        ThresholdConfig(
            parameter_name="temperature_batt_c",
            display_name="Battery Temperature",
            unit="°C",
            normal_min=15.0, normal_max=35.0,
            monitor_min=10.0, monitor_max=45.0,
            warning_min=0.0, warning_max=55.0,
            attention_min=-10.0, attention_max=60.0,
            description="Configured Engineering Reference for cell/pack operating thermal limits."
        ),
        ThresholdConfig(
            parameter_name="delta_t_c",
            display_name="Thermal Delta (ΔT)",
            unit="°C",
            normal_min=0.0, normal_max=8.0,
            monitor_min=0.0, monitor_max=12.0,
            warning_min=0.0, warning_max=18.0,
            attention_min=0.0, attention_max=25.0,
            description="Differential between pack core temperature and ambient."
        ),
        ThresholdConfig(
            parameter_name="c_rate",
            display_name="Discharge/Charge C-Rate",
            unit="C",
            normal_min=0.0, normal_max=1.0,
            monitor_min=0.0, monitor_max=1.5,
            warning_min=0.0, warning_max=2.0,
            attention_min=0.0, attention_max=2.5,
            description="Rate of discharge or charge normalized by rated capacity."
        ),
        ThresholdConfig(
            parameter_name="voltage_v",
            display_name="Pack Terminal Voltage",
            unit="V",
            normal_min=300.0, normal_max=400.0,
            monitor_min=280.0, monitor_max=405.0,
            warning_min=270.0, warning_max=410.0,
            attention_min=260.0, attention_max=415.0,
            description="Total pack voltage across 96S string."
        ),
        ThresholdConfig(
            parameter_name="capacity_soh_percent",
            display_name="Capacity-based SOH",
            unit="%",
            normal_min=90.0, normal_max=100.0,
            monitor_min=80.0, monitor_max=90.0,
            warning_min=70.0, warning_max=80.0,
            attention_min=0.0, attention_max=70.0,
            description="Usable capacity as percentage of rated capacity (End of First Life ref: 80%)."
        ),
        ThresholdConfig(
            parameter_name="resistance_growth_percent",
            display_name="Resistance Growth",
            unit="%",
            normal_min=0.0, normal_max=20.0,
            monitor_min=20.0, monitor_max=50.0,
            warning_min=50.0, warning_max=100.0,
            attention_min=100.0, attention_max=200.0,
            description="Internal resistance increase relative to baseline."
        ),
        ThresholdConfig(
            parameter_name="dod_percent",
            display_name="Depth of Discharge",
            unit="%",
            normal_min=0.0, normal_max=80.0,
            monitor_min=80.0, monitor_max=90.0,
            warning_min=90.0, warning_max=95.0,
            attention_min=95.0, attention_max=100.0,
            description="Cycle operating depth of discharge."
        )
    ]
    for d in defaults:
        existing = db.query(ThresholdConfig).filter(ThresholdConfig.parameter_name == d.parameter_name).first()
        if not existing:
            db.add(d)
    db.commit()

def get_all_thresholds(db: Session) -> List[ThresholdConfig]:
    thresholds = db.query(ThresholdConfig).all()
    if not thresholds:
        init_default_thresholds(db)
        thresholds = db.query(ThresholdConfig).all()
    return thresholds

def get_threshold_by_param(db: Session, param_name: str) -> Optional[ThresholdConfig]:
    return db.query(ThresholdConfig).filter(ThresholdConfig.parameter_name == param_name).first()

def update_threshold(db: Session, param_name: str, update_data: ThresholdConfigUpdate) -> Optional[ThresholdConfig]:
    thresh = get_threshold_by_param(db, param_name)
    if not thresh:
        return None
    for key, val in update_data.model_dump(exclude_unset=True).items():
        if val is not None:
            setattr(thresh, key, val)
    db.commit()
    db.refresh(thresh)
    return thresh

def get_model_config(db: Session) -> ModelConfig:
    m = db.query(ModelConfig).first()
    if not m:
        m = ModelConfig(
            model_key="default",
            model_version="1.0.0-PROTOTYPE",
            debounce_samples=3,
            hysteresis_samples=5,
            composite_index_enabled=False,
            composite_w1_capacity=0.7,
            composite_w2_resistance=0.3,
            composite_alpha_scaling=1.0,
            provenance="PROJECT_DEFINED"
        )
        db.add(m)
        db.commit()
        db.refresh(m)
    return m

def update_model_config(db: Session, update_data: ModelConfigUpdate) -> ModelConfig:
    m = get_model_config(db)
    for key, val in update_data.model_dump(exclude_unset=True).items():
        if val is not None:
            setattr(m, key, val)
    db.commit()
    db.refresh(m)
    return m
