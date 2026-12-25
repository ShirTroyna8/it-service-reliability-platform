
import csv
from unittest.mock import MagicMock, patch

import pytest

from database.postgres_loader import load_incidents


FIELDNAMES = [
    "incident_id",
    "timestamp",
    "service_name",
    "severity",
    "team",
    "status",
    "resolution_time_minutes",
]


@pytest.fixture
def sample_csv(tmp_path):
    csv_path = tmp_path / "incidents.csv"

    rows = [
        {
            "incident_id": "INC-000001",
            "timestamp": "2026-12-25T08:00:00+00:00",
            "service_name": "authentication-service",
            "severity": "high",
            "team": "NOC",
            "status": "resolved",
            "resolution_time_minutes": "30",
        },
        {
            "incident_id": "INC-000002",
            "timestamp": "2026-12-25T09:00:00+00:00",
            "service_name": "payment-service",
            "severity": "critical",
            "team": "NOC",
            "status": "open",
            "resolution_time_minutes": "",
        },
    ]

    with csv_path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=FIELDNAMES)
        writer.writeheader()
        writer.writerows(rows)

    return csv_path


def create_mock_connection(rowcount):
    mock_connection = MagicMock()
    mock_cursor = MagicMock()
    mock_cursor.rowcount = rowcount

    mock_connection.__enter__.return_value = mock_connection
    mock_connection.cursor.return_value.__enter__.return_value = mock_cursor

    return mock_connection, mock_cursor


def test_load_incidents_success(sample_csv):
    mock_connection, mock_cursor = create_mock_connection(1)

    with patch(
        "database.postgres_loader.get_postgres_connection",
        return_value=mock_connection,
    ):
        result = load_incidents(sample_csv)

    assert result["processed"] == 2
    assert result["inserted_or_updated"] == 2
    assert mock_cursor.execute.call_count == 2
    mock_connection.__exit__.assert_called_once()


def test_load_incidents_unchanged_records(sample_csv):
    mock_connection, mock_cursor = create_mock_connection(0)

    with patch(
        "database.postgres_loader.get_postgres_connection",
        return_value=mock_connection,
    ):
        result = load_incidents(sample_csv)

    assert result["processed"] == 2
    assert result["inserted_or_updated"] == 0


def test_load_incidents_file_not_found(tmp_path):
    missing_file = tmp_path / "missing.csv"

    with pytest.raises(FileNotFoundError):
        load_incidents(missing_file)


def test_load_incidents_empty_file(tmp_path):
    empty_file = tmp_path / "empty.csv"
    empty_file.write_text("", encoding="utf-8")

    with pytest.raises(ValueError, match="CSV file is empty"):
        load_incidents(empty_file)


def test_load_incidents_missing_columns(tmp_path):
    invalid_file = tmp_path / "invalid.csv"
    invalid_file.write_text(
        "incident_id,timestamp\nINC-000001,2026-12-25T08:00:00+00:00\n",
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="CSV is missing required columns"):
        load_incidents(invalid_file)
