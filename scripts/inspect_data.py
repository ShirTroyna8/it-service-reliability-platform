
import csv
from collections import Counter
from pathlib import Path


def inspect_dataset():
    project_root = Path(__file__).resolve().parent.parent
    file_path = project_root / "data" / "sample" / "incidents.csv"

    with file_path.open("r", encoding="utf-8", newline="") as file:
        records = list(csv.DictReader(file))

    print("\n=== DATASET OVERVIEW ===")
    print(f"Total records: {len(records)}")

    incident_ids = [row["incident_id"] for row in records]
    unique_ids = set(incident_ids)

    print(f"Unique incident IDs: {len(unique_ids)}")
    print(f"Duplicate IDs: {len(incident_ids) - len(unique_ids)}")

    print("\n=== SEVERITY DISTRIBUTION ===")
    for severity, count in Counter(
        row["severity"] for row in records
    ).items():
        print(f"{severity}: {count}")

    print("\n=== SERVICE DISTRIBUTION ===")
    for service, count in Counter(
        row["service_name"] for row in records
    ).items():
        print(f"{service}: {count}")

    missing_values = sum(
        1
        for row in records
        for value in row.values()
        if value == ""
    )

    print("\n=== DATA QUALITY ===")
    print(f"Missing values: {missing_values}")

    invalid_statuses = [
        row["incident_id"]
        for row in records
        if row["status"] not in {
            "open", "in_progress", "resolved"
        }
    ]

    print(f"Invalid statuses: {len(invalid_statuses)}")


if __name__ == "__main__":
    inspect_dataset()
