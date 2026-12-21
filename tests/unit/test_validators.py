
import pytest

from ingestion.validators import validate_incident


@pytest.fixture
def valid_incident():
    return {
        "incident_id": "INC-001",
        "timestamp": "2026-12-21T10:00:00+00:00",
        "service_name": "payment-service",
        "severity": "high",
        "team": "NOC",
        "status": "resolved",
        "resolution_time_minutes": 30,
    }


def test_valid_incident(valid_incident):
    assert validate_incident(valid_incident) == []


def test_invalid_severity(valid_incident):
    valid_incident["severity"] = "urgent"

    errors = validate_incident(valid_incident)

    assert "Invalid severity" in errors


def test_invalid_timestamp(valid_incident):
    valid_incident["timestamp"] = "not-a-date"

    errors = validate_incident(valid_incident)

    assert "Invalid timestamp" in errors


def test_resolved_incident_without_resolution_time(valid_incident):
    valid_incident["resolution_time_minutes"] = None

    errors = validate_incident(valid_incident)

    assert "Resolved incident must have a resolution time" in errors


def test_unresolved_incident_without_resolution_time(valid_incident):
    valid_incident["status"] = "open"
    valid_incident["resolution_time_minutes"] = None

    errors = validate_incident(valid_incident)

    assert errors == []
