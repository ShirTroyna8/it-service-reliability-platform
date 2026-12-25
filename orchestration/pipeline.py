import logging
from pathlib import Path

from database.postgres_loader import load_incidents
from ingestion.pipeline import run_ingestion
from storage.minio_client import get_minio_client, upload_file


logger = logging.getLogger(__name__)


def run_full_pipeline(
    input_path,
    output_dir,
    bucket_name="reliability-bronze",
):
    """
    Run the complete data pipeline:
    1. Upload raw input data to MinIO.
    2. Validate and process incidents.
    3. Load valid incidents into PostgreSQL.
    """

    input_path = Path(input_path)
    output_dir = Path(output_dir)

    if not input_path.is_file():
        raise FileNotFoundError(
            f"Input file not found: {input_path}"
        )

    logger.info("Starting full data pipeline.")

    # Step 1: Upload the original raw file to MinIO.
    minio_client = get_minio_client()

    object_name = f"incidents/{input_path.name}"

    uploaded_object = upload_file(
        minio_client,
        str(input_path),
        bucket_name,
        object_name,
    )

    logger.info(
        "Raw file uploaded to MinIO: %s",
        uploaded_object,
    )

    # Step 2: Validate and process the input data.
    ingestion_result = run_ingestion(
        input_path,
        output_dir,
    )

    logger.info(
        "Ingestion completed: %s accepted, %s rejected.",
        ingestion_result["accepted_records"],
        ingestion_result["rejected_records"],
    )

    # Step 3: Load only validated records into PostgreSQL.
    database_result = load_incidents(
        ingestion_result["valid_file"]
    )

    logger.info(
        "PostgreSQL load completed: %s records processed.",
        database_result["processed"],
    )

    return {
        "ingestion": ingestion_result,
        "minio": {
            "bucket": bucket_name,
            "object_name": uploaded_object,
        },
        "database": database_result,
    }
