
import os

import boto3
from botocore.client import Config
from dotenv import load_dotenv


load_dotenv()


def get_minio_client():
    """Create and return an S3-compatible MinIO client."""

    endpoint_url = os.getenv("MINIO_ENDPOINT", "http://localhost:9000")
    access_key = os.getenv("MINIO_ROOT_USER")
    secret_key = os.getenv("MINIO_ROOT_PASSWORD")

    if not access_key or not secret_key:
        raise ValueError(
            "MinIO credentials are missing from environment variables."
        )

    return boto3.client(
        "s3",
        endpoint_url=endpoint_url,
        aws_access_key_id=access_key,
        aws_secret_access_key=secret_key,
        config=Config(signature_version="s3v4"),
        region_name="us-east-1",
    )


def upload_file(client, file_path, bucket_name, object_name=None):
    """Upload a local file to a MinIO bucket."""

    if object_name is None:
        object_name = os.path.basename(file_path)

    client.upload_file(
        file_path,
        bucket_name,
        object_name,
    )

    return object_name
