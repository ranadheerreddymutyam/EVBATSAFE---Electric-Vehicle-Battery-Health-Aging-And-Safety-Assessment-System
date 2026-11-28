"""
Integration tests for FastAPI REST API endpoints.
"""
import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_root_endpoint():
    resp = client.get("/")
    assert resp.status_code == 200
    data = resp.json()
    assert data["system"] == "EV-BATSAFE"
    assert data["classification"] == "SIMULATED / DEMONSTRATION DATA"

def test_config_endpoints():
    resp = client.get("/api/config")
    assert resp.status_code == 200
    assert resp.json()["data"]["series_cells"] == 96

def test_health_overview():
    resp = client.get("/api/health/overview")
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert "headline_condition" in data
    assert "health_estimate" in data
    assert "latest_reading" in data
    assert data["cell_level_status"] == "Not available in current pack-level dataset"

def test_degradation_analysis():
    resp = client.get("/api/degradation/analysis")
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert len(data["cycles"]) > 0
    assert "current_capacity_fade_percent" in data

def test_thermal_stats():
    resp = client.get("/api/thermal/stats")
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert "current_temp_c" in data
    assert "current_joule_heating_kw" in data

def test_scenarios_listing_and_switch():
    resp = client.get("/api/scenarios")
    assert resp.status_code == 200
    scenarios = resp.json()["data"]
    assert len(scenarios) == 7

    # Switch to healthy_battery
    switch_resp = client.post("/api/scenarios/switch", json={"scenario_id": "healthy_battery"})
    assert switch_resp.status_code == 200
    assert switch_resp.json()["data"]["scenario_id"] == "healthy_battery"

def test_reports_generation_and_export():
    gen_resp = client.post("/api/reports/generate?scenario_id=healthy_battery")
    assert gen_resp.status_code == 200
    report_data = gen_resp.json()["data"]
    report_id = report_data["report_id"]
    assert report_data["header_notice"] == "PROTOTYPE ENGINEERING ASSESSMENT"

    # Test HTML export
    html_resp = client.get(f"/api/reports/{report_id}/export/html")
    assert html_resp.status_code == 200
    assert "EV-BATSAFE Technical Assessment" in html_resp.text

    # Test CSV export
    csv_resp = client.get(f"/api/reports/{report_id}/export/csv")
    assert csv_resp.status_code == 200
    assert "EV-BATSAFE PROTOTYPE ENGINEERING ASSESSMENT" in csv_resp.text
