
import csv
import pytest

from ingestion.pipeline import run_ingestion


def create_input_file(tmp_path, record=None):
    input_file = tmp_path / "input.csv"

    fieldnames = [
        "incident_id",
        "timestamp",
        "service_name",
        "severity",
        "team",
        "status",
        "resolution_time_minutes",
    ]

    if record is None:
        record = {
            "incident_id": "INC-TEST-001",
            "timestamp": "2026-12-21T10:00:00+00:00",
            "service_name": "authentication-service",
            "severity": "high",
            "team": "NOC",
            "status": "resolved",
            "resolution_time_minutes": "30",
        }

    with input_file.open(
        "w", encoding="utf-8", newline=""
    ) as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerow(record)

    return input_file


def test_pipeline_accepts_valid_records(tmp_path):
    input_file = create_input_file(tmp_path)
    output_dir = tmp_path / "output"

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
    record = {
        "incident_id": "INC-TEST-002",
        "timestamp": "2026-12-21T10:00:00+00:00",
        "service_name": "authentication-service",
        "severity": "urgent",
        "team": "NOC",
        "status": "resolved",
        "resolution_time_minutes": "30",
    }

    input_file = create_input_file(tmp_path, record)
    output_dir = tmp_path / "output"

    run_ingestion(input_file, output_dir)

    with (output_dir / "rejected_incidents.csv").open(
        "r", encoding="utf-8", newline=""
    ) as file:
        rejected_records = list(csv.DictReader(file))

    assert len(rejected_records) == 1
    assert "Invalid severity" in rejected_records[0]["validation_errors"]


def test_pipeline_raises_error_for_missing_file(tmp_path):
    input_file = tmp_path / "missing.csv"
    output_dir = tmp_path / "output"

    with pytest.raises(FileNotFoundError):
        run_ingestion(input_file, output_dir)


def test_pipeline_raises_error_for_empty_file(tmp_path):
    input_file = tmp_path / "empty.csv"
    output_dir = tmp_path / "output"

    input_file.write_text("", encoding="utf-8")

    with pytest.raises(
        ValueError,
        match="Input CSV is empty or has no header"
    ):
        run_ingestion(input_file, output_dir)


def test_pipeline_raises_error_when_output_write_fails(
    tmp_path, monkeypatch, caplog
):
    input_file = create_input_file(tmp_path)
    output_dir = tmp_path / "output"

    original_open = type(output_dir).open

    def failing_open(path, *args, **kwargs):
        if path.name == "valid_incidents.csv.tmp":
            raise PermissionError(
                "Simulated write permission error"
            )

        return original_open(path, *args, **kwargs)

    monkeypatch.setattr(
        type(output_dir), "open", failing_open
    )

    with pytest.raises(
        PermissionError,
        match="Simulated write permission error"
    ):
        run_ingestion(input_file, output_dir)

    assert (
        "Failed to write or publish ingestion output files."
        in caplog.text
    )

    assert not (
        output_dir / "valid_incidents.csv.tmp"
    ).exists()

    assert not (
        output_dir / "rejected_incidents.csv.tmp"
    ).exists()

def test_pipeline_preserves_existing_outputs_when_write_fails(
    tmp_path, monkeypatch
):
    input_file = create_input_file(tmp_path)
    output_dir = tmp_path / "output"
    output_dir.mkdir()

    valid_path = output_dir / "valid_incidents.csv"
    rejected_path = output_dir / "rejected_incidents.csv"

    old_valid_content = "old valid data\n"
    old_rejected_content = "old rejected data\n"

    valid_path.write_text(old_valid_content, encoding="utf-8")
    rejected_path.write_text(old_rejected_content, encoding="utf-8")

    original_open = type(output_dir).open

    def failing_open(path, *args, **kwargs):
        if path.name == "valid_incidents.csv.tmp":
            raise PermissionError("Simulated write failure")

        return original_open(path, *args, **kwargs)

    monkeypatch.setattr(type(output_dir), "open", failing_open)

    with pytest.raises(PermissionError):
        run_ingestion(input_file, output_dir)

    assert valid_path.read_text(encoding="utf-8") == old_valid_content
    assert rejected_path.read_text(encoding="utf-8") == old_rejected_content

    assert not (output_dir / "valid_incidents.csv.tmp").exists()
    assert not (output_dir / "rejected_incidents.csv.tmp").exists()


def test_pipeline_rejects_duplicate_incident_ids(tmp_path):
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

    records = [
        {
            "incident_id": "INC-001",
            "timestamp": "2026-12-21T10:00:00+00:00",
            "service_name": "authentication-service",
            "severity": "high",
            "team": "NOC",
            "status": "resolved",
            "resolution_time_minutes": "30",
        },
        {
            "incident_id": "INC-001",
            "timestamp": "2026-12-21T10:05:00+00:00",
            "service_name": "authentication-service",
            "severity": "high",
            "team": "NOC",
            "status": "resolved",
            "resolution_time_minutes": "35",
        },
    ]

    with input_file.open(
        "w", encoding="utf-8", newline=""
    ) as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(records)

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
    assert len(rejected_records) == 1

    assert valid_records[0]["incident_id"] == "INC-001"

    assert (
        "Duplicate incident_id"
        in rejected_records[0]["validation_errors"]
    )


def test_pipeline_records_all_rejection_reasons_for_duplicate_invalid_record(
    tmp_path,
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

    records = [
        {
            "incident_id": "INC-001",
            "timestamp": "2026-12-21T10:00:00+00:00",
            "service_name": "authentication-service",
            "severity": "high",
            "team": "NOC",
            "status": "resolved",
            "resolution_time_minutes": "30",
        },
        {
            "incident_id": "INC-001",
            "timestamp": "2026-12-21T10:05:00+00:00",
            "service_name": "authentication-service",
            "severity": "urgent",
            "team": "NOC",
            "status": "resolved",
            "resolution_time_minutes": "35",
        },
    ]

    with input_file.open(
        "w", encoding="utf-8", newline=""
    ) as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(records)

    run_ingestion(input_file, output_dir)

    with (output_dir / "rejected_incidents.csv").open(
        "r", encoding="utf-8", newline=""
    ) as file:
        rejected_records = list(csv.DictReader(file))

    assert len(rejected_records) == 1

    errors = rejected_records[0]["validation_errors"]

    assert "Invalid severity" in errors
    assert "Duplicate incident_id" in errors


def test_pipeline_is_idempotent_across_repeated_runs(tmp_path):
    input_file = create_input_file(tmp_path)
    output_dir = tmp_path / "output"

    # First ingestion run
    run_ingestion(input_file, output_dir)

    valid_path = output_dir / "valid_incidents.csv"
    rejected_path = output_dir / "rejected_incidents.csv"

    first_valid_output = valid_path.read_bytes()
    first_rejected_output = rejected_path.read_bytes()

    # Second ingestion run using the same input
    run_ingestion(input_file, output_dir)

    second_valid_output = valid_path.read_bytes()
    second_rejected_output = rejected_path.read_bytes()

    # Verify that both outputs remain identical
    assert first_valid_output == second_valid_output
    assert first_rejected_output == second_rejected_output
