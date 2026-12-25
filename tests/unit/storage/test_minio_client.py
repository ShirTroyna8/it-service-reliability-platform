
import os
from unittest.mock import MagicMock, patch

import pytest

from storage.minio_client import get_minio_client, upload_file


@patch("storage.minio_client.boto3.client")
def test_get_minio_client_uses_environment_variables(mock_boto_client):
    """Verify that the MinIO client uses configured credentials."""

    with patch.dict(
        os.environ,
        {
            "MINIO_ENDPOINT": "http://localhost:9000",
            "MINIO_ROOT_USER": "test_user",
            "MINIO_ROOT_PASSWORD": "test_password",
        },
    ):
        get_minio_client()

    mock_boto_client.assert_called_once()

    args, kwargs = mock_boto_client.call_args

    assert args == ("s3",)
    assert kwargs["endpoint_url"] == "http://localhost:9000"
    assert kwargs["aws_access_key_id"] == "test_user"
    assert kwargs["aws_secret_access_key"] == "test_password"
    assert kwargs["region_name"] == "us-east-1"


def test_get_minio_client_raises_error_without_credentials():
    """Verify that missing credentials raise a clear error."""

    with patch.dict(
        os.environ,
        {
            "MINIO_ROOT_USER": "",
            "MINIO_ROOT_PASSWORD": "",
        },
    ):
        with pytest.raises(
            ValueError,
            match="MinIO credentials are missing",
        ):
            get_minio_client()


def test_upload_file_uses_filename_when_object_name_is_missing(tmp_path):
    """Verify that upload_file uses the local filename by default."""

    file_path = tmp_path / "incidents.csv"
    file_path.write_text("id,severity\n1,high\n", encoding="utf-8")

    mock_client = MagicMock()

    result = upload_file(
        mock_client,
        str(file_path),
        "reliability-bronze",
    )

    assert result == "incidents.csv"

    mock_client.upload_file.assert_called_once_with(
        str(file_path),
        "reliability-bronze",
        "incidents.csv",
    )


def test_upload_file_uses_custom_object_name(tmp_path):
    """Verify that upload_file supports a custom object name."""

    file_path = tmp_path / "incidents.csv"
    file_path.write_text("id,severity\n1,high\n", encoding="utf-8")

    mock_client = MagicMock()

    result = upload_file(
        mock_client,
        str(file_path),
        "reliability-bronze",
        "incidents/incidents.csv",
    )

    assert result == "incidents/incidents.csv"

    mock_client.upload_file.assert_called_once_with(
        str(file_path),
        "reliability-bronze",
        "incidents/incidents.csv",
    )
