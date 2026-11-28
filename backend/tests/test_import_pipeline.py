"""
Unit tests for CSV/JSON import pipeline validation and parsing.
"""
from app.services.import_service import validate_import_data

def test_valid_csv_validation():
    valid_csv = (
        "timestamp,voltage,current,temperature_batt,temperature_ambient,soc,cycle_number\n"
        "2026-09-21T10:00:00,380.0,20.0,25.0,24.0,90.0,1\n"
        "2026-09-21T10:00:10,378.0,40.0,25.5,24.0,89.9,1\n"
    ).encode("utf-8")

    res = validate_import_data(valid_csv, "test.csv", "csv")
    assert res["is_valid"] is True
    assert res["record_count"] == 2
    assert len(res["errors"]) == 0

def test_missing_column_rejection():
    # Missing temperature_ambient
    bad_csv = (
        "timestamp,voltage,current,temperature_batt\n"
        "2026-09-21T10:00:00,380.0,20.0,25.0\n"
    ).encode("utf-8")

    res = validate_import_data(bad_csv, "bad.csv", "csv")
    assert res["is_valid"] is False
    assert any("temperature_ambient" in e for e in res["errors"])

def test_duplicate_timestamp_warning():
    dup_csv = (
        "timestamp,voltage,current,temperature_batt,temperature_ambient\n"
        "2026-09-21T10:00:00,380.0,20.0,25.0,24.0\n"
        "2026-09-21T10:00:00,380.0,20.0,25.0,24.0\n"
    ).encode("utf-8")

    res = validate_import_data(dup_csv, "dup.csv", "csv")
    assert res["is_valid"] is True
    assert any("Duplicate timestamp" in w for w in res["warnings"])
