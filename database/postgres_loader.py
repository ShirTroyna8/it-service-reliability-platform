
import csv
from pathlib import Path

from psycopg.types.json import Jsonb

from database.postgres_client import get_postgres_connection


INSERT_INCIDENT_SQL = """
    INSERT INTO incidents (
        incident_id,
        timestamp,
        service_name,
        severity,
        team,
        status,
        resolution_time_minutes
    )
    VALUES (
        %(incident_id)s,
        %(timestamp)s,
        %(service_name)s,
        %(severity)s,
        %(team)s,
        %(status)s,
        %(resolution_time_minutes)s
    )
    ON CONFLICT (incident_id)
    DO UPDATE SET
        timestamp = EXCLUDED.timestamp,
        service_name = EXCLUDED.service_name,
        severity = EXCLUDED.severity,
        team = EXCLUDED.team,
        status = EXCLUDED.status,
        resolution_time_minutes = EXCLUDED.resolution_time_minutes
    WHERE (
        incidents.timestamp,
        incidents.service_name,
        incidents.severity,
        incidents.team,
        incidents.status,
        incidents.resolution_time_minutes
    ) IS DISTINCT FROM (
        EXCLUDED.timestamp,
        EXCLUDED.service_name,
        EXCLUDED.severity,
        EXCLUDED.team,
        EXCLUDED.status,
        EXCLUDED.resolution_time_minutes
    );
"""


def load_incidents(csv_path: str | Path) -> dict:
    """Load validated incident records from CSV into PostgreSQL.

    Existing records are updated only when their data changes.
    """

    csv_path = Path(csv_path)

    if not csv_path.exists():
        raise FileNotFoundError(f"CSV file not found: {csv_path}")

    if csv_path.stat().st_size == 0:
        raise ValueError(f"CSV file is empty: {csv_path}")

    inserted_or_updated = 0

    with csv_path.open("r", encoding="utf-8", newline="") as csv_file:
        reader = csv.DictReader(csv_file)

        required_columns = {
            "incident_id",
            "timestamp",
            "service_name",
            "severity",
            "team",
            "status",
            "resolution_time_minutes",
        }

        if not reader.fieldnames or not required_columns.issubset(
            reader.fieldnames
        ):
            raise ValueError("CSV is missing required columns.")

        with get_postgres_connection() as connection:
            with connection.cursor() as cursor:
                for row in reader:
                    resolution_time = row["resolution_time_minutes"].strip()

                    record = {
                        "incident_id": row["incident_id"].strip(),
                        "timestamp": row["timestamp"].strip(),
                        "service_name": row["service_name"].strip(),
                        "severity": row["severity"].strip(),
                        "team": row["team"].strip(),
                        "status": row["status"].strip(),
                        "resolution_time_minutes": (
                            int(resolution_time)
                            if resolution_time
                            else None
                        ),
                    }

                    cursor.execute(INSERT_INCIDENT_SQL, record)

                    if cursor.rowcount > 0:
                        inserted_or_updated += 1

    return {
        "processed": reader.line_num - 1,
        "inserted_or_updated": inserted_or_updated,
    }
