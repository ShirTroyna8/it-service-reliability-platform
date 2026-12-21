
import csv
from pathlib import Path


def create_test_dataset():
    root = Path(__file__).resolve().parent.parent

    source = root / "data" / "sample" / "incidents.csv"
    output = root / "data" / "sample" / "incidents_test.csv"

    with source.open("r", encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)
        fieldnames = reader.fieldnames
        records = list(reader)

    # Inject five different data quality issues
    records[0]["severity"] = "urgent"
    records[1]["timestamp"] = "not-a-date"
    records[2]["team"] = ""
    records[3]["status"] = "resolved"
    records[3]["resolution_time_minutes"] = ""
    records[4]["status"] = "open"
    records[4]["resolution_time_minutes"] = "30"

    with output.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(records)

    print(f"Test dataset created: {output}")
    print("Injected 5 intentional data quality issues.")


if __name__ == "__main__":
    create_test_dataset()
