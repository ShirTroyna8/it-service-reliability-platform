
import pytest

from orchestration import pipeline


def test_run_full_pipeline_success(mocker, tmp_path):
    input_file = tmp_path / "incidents.csv"
    input_file.write_text(
        "incident_id\nINC-001\n",
        encoding="utf-8",
    )

    valid_file = tmp_path / "valid_incidents.csv"

    ingestion_result = {
        "total_records": 1,
        "accepted_records": 1,
        "rejected_records": 0,
        "acceptance_rate": 100.0,
        "rejection_rate": 0.0,
        "valid_file": valid_file,
        "rejected_file": tmp_path / "rejected_incidents.csv",
        "rejection_reasons": {},
    }

    database_result = {
        "processed": 1,
        "inserted_or_updated": 1,
    }

    mock_client = mocker.Mock()
    calls = mocker.Mock()

    mocker.patch.object(
        pipeline,
        "get_minio_client",
        return_value=mock_client,
    )

    upload_mock = mocker.patch.object(
        pipeline,
        "upload_file",
        return_value="incidents/incidents.csv",
    )
    calls.attach_mock(upload_mock, "upload")

    ingestion_mock = mocker.patch.object(
        pipeline,
        "run_ingestion",
        return_value=ingestion_result,
    )
    calls.attach_mock(ingestion_mock, "ingestion")

    database_mock = mocker.patch.object(
        pipeline,
        "load_incidents",
        return_value=database_result,
    )
    calls.attach_mock(database_mock, "database")

    result = pipeline.run_full_pipeline(
        input_file,
        tmp_path / "processed",
    )

    assert result["ingestion"] == ingestion_result

    assert result["minio"] == {
        "bucket": "reliability-bronze",
        "object_name": "incidents/incidents.csv",
    }

    assert result["database"] == database_result

    upload_mock.assert_called_once_with(
        mock_client,
        str(input_file),
        "reliability-bronze",
        "incidents/incidents.csv",
    )

    ingestion_mock.assert_called_once_with(
        input_file,
        tmp_path / "processed",
    )

    database_mock.assert_called_once_with(valid_file)

    assert [item[0] for item in calls.mock_calls] == [
        "upload",
        "ingestion",
        "database",
    ]


def test_run_full_pipeline_stops_when_minio_upload_fails(
    mocker,
    tmp_path,
):
    input_file = tmp_path / "incidents.csv"
    input_file.write_text(
        "incident_id\nINC-001\n",
        encoding="utf-8",
    )

    mock_client = mocker.Mock()

    mocker.patch.object(
        pipeline,
        "get_minio_client",
        return_value=mock_client,
    )

    mocker.patch.object(
        pipeline,
        "upload_file",
        side_effect=RuntimeError("MinIO upload failed"),
    )

    ingestion_mock = mocker.patch.object(
        pipeline,
        "run_ingestion",
    )

    database_mock = mocker.patch.object(
        pipeline,
        "load_incidents",
    )

    with pytest.raises(
        RuntimeError,
        match="MinIO upload failed",
    ):
        pipeline.run_full_pipeline(
            input_file,
            tmp_path / "processed",
        )

    ingestion_mock.assert_not_called()
    database_mock.assert_not_called()


def test_run_full_pipeline_stops_when_ingestion_fails(
    mocker,
    tmp_path,
):
    input_file = tmp_path / "incidents.csv"
    input_file.write_text(
        "incident_id\nINC-001\n",
        encoding="utf-8",
    )

    mocker.patch.object(
        pipeline,
        "get_minio_client",
        return_value=mocker.Mock(),
    )

    mocker.patch.object(
        pipeline,
        "upload_file",
        return_value="incidents/incidents.csv",
    )

    mocker.patch.object(
        pipeline,
        "run_ingestion",
        side_effect=RuntimeError("Ingestion failed"),
    )

    database_mock = mocker.patch.object(
        pipeline,
        "load_incidents",
    )

    with pytest.raises(
        RuntimeError,
        match="Ingestion failed",
    ):
        pipeline.run_full_pipeline(
            input_file,
            tmp_path / "processed",
        )

    database_mock.assert_not_called()


def test_run_full_pipeline_rejects_missing_input_file(
    mocker,
    tmp_path,
):
    missing_file = tmp_path / "missing.csv"

    minio_mock = mocker.patch.object(
        pipeline,
        "get_minio_client",
    )

    ingestion_mock = mocker.patch.object(
        pipeline,
        "run_ingestion",
    )

    database_mock = mocker.patch.object(
        pipeline,
        "load_incidents",
    )

    with pytest.raises(
        FileNotFoundError,
        match="Input file not found",
    ):
        pipeline.run_full_pipeline(
            missing_file,
            tmp_path / "processed",
        )

    minio_mock.assert_not_called()
    ingestion_mock.assert_not_called()
    database_mock.assert_not_called()
