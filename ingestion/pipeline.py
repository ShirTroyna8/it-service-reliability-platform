
import csv
import logging
from collections import Counter
from pathlib import Path

from ingestion.validators import validate_incident


logger = logging.getLogger(__name__)


def write_csv(records, fieldnames, file_path):
    """Write records to a CSV file."""

    with file_path.open(
        "w", encoding="utf-8", newline=""
    ) as file:
        writer = csv.DictWriter(
            file, fieldnames=fieldnames
        )
        writer.writeheader()
        writer.writerows(records)


def run_ingestion(input_path, output_dir):
    """Read, validate, deduplicate, and safely publish incident records."""

    input_path = Path(input_path)
    output_dir = Path(output_dir)

    logger.info("Starting ingestion process.")
    logger.info("Input file: %s", input_path)

    output_dir.mkdir(parents=True, exist_ok=True)

    valid_records = []
    rejected_records = []
    rejection_reasons = Counter()
    seen_incident_ids = set()

    # Read, validate, and deduplicate source records
    try:
        with input_path.open(
            "r", encoding="utf-8", newline=""
        ) as file:
            reader = csv.DictReader(file)
            fieldnames = reader.fieldnames

            if not fieldnames:
                raise ValueError(
                    "Input CSV is empty or has no header."
                )

            for row in reader:
                errors = validate_incident(row)

                incident_id = row.get("incident_id")

                # Check for duplicates independently of validation errors
                if (
                    incident_id
                    and incident_id in seen_incident_ids
                ):
                    errors.append("Duplicate incident_id")

                if errors:
                    rejected_row = row.copy()
                    rejected_row["validation_errors"] = "; ".join(errors)

                    rejected_records.append(rejected_row)
                    rejection_reasons.update(errors)

                else:
                    valid_records.append(row)
                    seen_incident_ids.add(incident_id)

    except Exception:
        logger.exception(
            "Failed to read or validate input file."
        )
        raise

    # Define final and temporary output paths
    valid_path = output_dir / "valid_incidents.csv"
    rejected_path = output_dir / "rejected_incidents.csv"

    valid_temp_path = output_dir / "valid_incidents.csv.tmp"
    rejected_temp_path = output_dir / "rejected_incidents.csv.tmp"

    rejected_fields = fieldnames + ["validation_errors"]

    try:
        # Write both temporary files first
        write_csv(
            valid_records,
            fieldnames,
            valid_temp_path
        )

        write_csv(
            rejected_records,
            rejected_fields,
            rejected_temp_path
        )

        # Publish the completed files
        valid_temp_path.replace(valid_path)
        rejected_temp_path.replace(rejected_path)

    except OSError:
        logger.exception(
            "Failed to write or publish ingestion output files."
        )
        raise

    finally:
        # Clean up temporary files if they still exist
        for temp_path in (
            valid_temp_path,
            rejected_temp_path
        ):
            try:
                temp_path.unlink(missing_ok=True)
            except OSError:
                logger.exception(
                    "Failed to clean up temporary file: %s",
                    temp_path
                )

    # Calculate quality metrics
    total = len(valid_records) + len(rejected_records)
    accepted = len(valid_records)
    rejected = len(rejected_records)

    acceptance_rate = (
        accepted / total * 100 if total else 0
    )

    rejection_rate = (
        rejected / total * 100 if total else 0
    )

    # Print ingestion report
    print("\n=== DATA QUALITY REPORT ===")
    print(f"Total records:       {total}")
    print(f"Accepted records:    {accepted}")
    print(f"Rejected records:    {rejected}")
    print(f"Acceptance rate:     {acceptance_rate:.2f}%")
    print(f"Rejection rate:      {rejection_rate:.2f}%")

    print("\n=== REJECTION REASONS ===")

    if rejection_reasons:
        for reason, count in rejection_reasons.most_common():
            print(f"{reason}: {count}")
    else:
        print("No rejected records.")

    print(f"\nValid output: {valid_path}")
    print(f"Rejected output: {rejected_path}")

    # Log ingestion summary
    logger.info("Total records: %d", total)
    logger.info("Accepted records: %d", accepted)
    logger.info("Rejected records: %d", rejected)

    if rejected:
        logger.warning(
            "%d records were rejected during validation.",
            rejected
        )

    logger.info(
        "Ingestion process completed successfully."
    )


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )

    project_root = Path(__file__).resolve().parent.parent

    input_file = (
        project_root / "data" / "sample" / "incidents.csv"
    )

    output_directory = (
        project_root / "data" / "processed"
    )

    run_ingestion(input_file, output_directory)
