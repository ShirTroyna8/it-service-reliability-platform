import csv

from ingestion.pipeline import run_ingestion


def test_pipeline_accepts_valid_records(tmp_path):
    input_file = tmp_path / "input.csv"
    output_dir = tmp_path / "output"

    fieldnames = [
        "incident_id",
        "timestamp",
        "service_name",
        "severity",
        "team",
        "status",
        "resolution_time_minutes",
    ]

    record = {
        "incident_id": "INC-TEST-001",
        "timestamp": "2026-12-21T10:00:00+00:00",
        "service_name": "authentication-service",
        "severity": "high",
        "team": "NOC",
        "status": "resolved",
        "resolution_time_minutes": "30",
    }

    with input_file.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerow(record)

    run_ingestion(input_file, output_dir)

    with (output_dir / "valid_incidents.csv").open(
        "r", encoding="utf-8", newline=""
    ) as file:
        valid_records = list(csv.DictReader(file))

    with (output_dir / "rejected_incidents.csv").open(
        "r", encoding="utf-8", newline=""
    ) as file:
        rejected_records = list(csv.DictReader(file))

    assert len(valid_records) == 1
    assert len(rejected_records) == 0


def test_pipeline_rejects_invalid_records(tmp_path):
    input_file = tmp_path / "input.csv"
    output_dir = tmp_path / "output"

    fieldnames = [
        "incident_id",
        "timestamp",
        "service_name",
        "severity",
        "team",
        "status",
        "resolution_time_minutes",
    ]

    record = {
        "incident_id": "INC-TEST-002",
        "timestamp": "2026-12-21T10:00:00+00:00",
        "service_name": "authentication-service",
        "severity": "urgent",
        "team": "NOC",
        "status": "resolved",
        "resolution_time_minutes": "30",
    }

    with input_file.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerow(record)

    run_ingestion(input_file, output_dir)

    with (output_dir / "rejected_incidents.csv").open(
        "r", encoding="utf-8", newline=""
    ) as file:
        rejected_records = list(csv.DictReader(file))

    assert len(rejected_records) == 1
    assert "Invalid severity" in rejected_records[0]["validation_errors"]

import pytest


def test_pipeline_raises_error_for_missing_file(tmp_path):
    input_file = tmp_path / "missing.csv"
    output_dir = tmp_path / "output"

    with pytest.raises(FileNotFoundError):
        run_ingestion(input_file, output_dir)


def test_pipeline_raises_error_for_empty_file(tmp_path):
    input_file = tmp_path / "empty.csv"
    output_dir = tmp_path / "output"

    input_file.write_text("", encoding="utf-8")

    with pytest.raises(ValueError, match="Input CSV is empty or has no header"):
        run_ingestion(input_file, output_dir)

def test_pipeline_raises_error_when_output_write_fails(
    tmp_path, monkeypatch
):
    input_file = tmp_path / "input.csv"
    output_dir = tmp_path / "output"

    fieldnames = [
        "incident_id",
        "timestamp",
        "service_name",
        "severity",
        "team",
        "status",
        "resolution_time_minutes",
    ]

    record = {
        "incident_id": "INC-TEST-003",
        "timestamp": "2026-12-21T10:00:00+00:00",
        "service_name": "authentication-service",
        "severity": "high",
        "team": "NOC",
        "status": "resolved",
        "resolution_time_minutes": "30",
    }

    with input_file.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerow(record)

    original_open = type(output_dir).open

    def failing_open(path, *args, **kwargs):
        if path.name == "valid_incidents.csv":
            raise PermissionError("Simulated write permission error")

        return original_open(path, *args, **kwargs)

    monkeypatch.setattr(type(output_dir), "open", failing_open)

    with pytest.raises(PermissionError, match="Simulated write permission error"):
        run_ingestion(input_file, output_dir)