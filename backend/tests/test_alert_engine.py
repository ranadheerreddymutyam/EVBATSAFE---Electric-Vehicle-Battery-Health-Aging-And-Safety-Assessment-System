"""
Unit tests for alert debounce, hysteresis, and flood prevention logic.
"""
from datetime import datetime, timedelta
from app.models.telemetry import TelemetryReading
from app.models.battery_config import ThresholdConfig
from app.services.alert_engine import process_telemetry_stream_for_alerts

def test_alert_debounce_prevents_single_sample_spike():
    # Single sample over-temperature spike (50°C) followed by normal (25°C)
    # Debounce requires 3 consecutive samples -> Should NOT trigger alert
    thresh = [ThresholdConfig(
        parameter_name="temperature_batt_c", display_name="Temp", unit="°C",
        normal_min=15.0, normal_max=35.0,
        monitor_min=10.0, monitor_max=45.0,
        warning_min=0.0, warning_max=55.0,
        attention_min=-10.0, attention_max=60.0
    )]

    t0 = datetime(2026, 9, 21, 12, 0, 0)
    readings = [
        TelemetryReading(timestamp=t0, voltage_v=350.0, current_a=20.0, temperature_batt_c=25.0, temperature_ambient_c=25.0, soc_percent=80.0, power_kw=7.0, c_rate=0.2, joule_heating_kw=0.01, delta_t_c=0.0),
        TelemetryReading(timestamp=t0+timedelta(seconds=10), voltage_v=350.0, current_a=20.0, temperature_batt_c=50.0, temperature_ambient_c=25.0, soc_percent=79.9, power_kw=7.0, c_rate=0.2, joule_heating_kw=0.01, delta_t_c=25.0), # spike 1
        TelemetryReading(timestamp=t0+timedelta(seconds=20), voltage_v=350.0, current_a=20.0, temperature_batt_c=50.0, temperature_ambient_c=25.0, soc_percent=79.8, power_kw=7.0, c_rate=0.2, joule_heating_kw=0.01, delta_t_c=25.0), # spike 2
        TelemetryReading(timestamp=t0+timedelta(seconds=30), voltage_v=350.0, current_a=20.0, temperature_batt_c=25.0, temperature_ambient_c=25.0, soc_percent=79.7, power_kw=7.0, c_rate=0.2, joule_heating_kw=0.01, delta_t_c=0.0), # recovered
    ]

    alerts, _ = process_telemetry_stream_for_alerts(readings, thresh, debounce_count=3, hysteresis_count=5)
    temp_alerts = [a for a in alerts if a.parameter == "temperature_batt_c"]
    assert len(temp_alerts) == 0

def test_sustained_violation_groups_into_one_event():
    # 10 consecutive samples in violation (52°C) -> Should create exactly 1 grouped event, NOT 10 events
    thresh = [ThresholdConfig(
        parameter_name="temperature_batt_c", display_name="Temp", unit="°C",
        normal_min=15.0, normal_max=35.0,
        monitor_min=10.0, monitor_max=45.0,
        warning_min=0.0, warning_max=55.0,
        attention_min=-10.0, attention_max=60.0
    )]

    t0 = datetime(2026, 9, 21, 12, 0, 0)
    readings = []
    for i in range(10):
        readings.append(TelemetryReading(
            timestamp=t0 + timedelta(seconds=i*10),
            voltage_v=350.0, current_a=20.0,
            temperature_batt_c=48.0 + (i * 0.5), # all > 45°C
            temperature_ambient_c=25.0, soc_percent=80.0,
            power_kw=7.0, c_rate=0.2, joule_heating_kw=0.01, delta_t_c=25.0
        ))

    alerts, _ = process_telemetry_stream_for_alerts(readings, thresh, debounce_count=3, hysteresis_count=5)
    temp_alerts = [a for a in alerts if a.parameter == "temperature_batt_c"]
    assert len(temp_alerts) == 1
    assert temp_alerts[0].occurrence_count == 10
    assert temp_alerts[0].min_observed_value == 48.0
    assert temp_alerts[0].max_observed_value == 52.5
