# IT Service Reliability Data Platform

An end-to-end data engineering project for ingesting, validating, storing, transforming, and analyzing synthetic IT/NOC incident data.

## Project status

**Phase:** Project foundation  
**Status:** In progress

This repository is being developed incrementally. The first milestone defines the project scope, target architecture, and engineering principles before implementation begins.

## Business problem

IT operations teams receive event and incident data from monitoring systems, service platforms, and infrastructure metrics. Fragmented or inconsistent data makes it difficult to understand service reliability, incident trends, and operational performance.

This project will build a reproducible data platform that turns raw operational events into trusted analytical datasets.

## Goals

- Ingest synthetic events, CSV files, and later a public API.
- Validate schemas, timestamps, required fields, and data quality rules.
- Store raw data separately from curated analytical data.
- Make pipeline runs repeatable and idempotent.
- Transform data into analytics-ready models.
- Orchestrate workflows with scheduling, retries, and logging.
- Automate tests through continuous integration.
- Develop locally first, then add an optional cloud-storage integration.

## Target architecture

```text
Synthetic Events / CSV / Public API
              |
              v
       Python Ingestion
       - Extract
       - Validate
       - Log errors
              |
              v
       MinIO Object Storage
           Bronze / Raw
              |
              v
        PostgreSQL Staging
              |
              v
        dbt Transformations
        Staging -> Marts
              |
              v
       Reliability Analytics
       - Incident volume
       - MTTR
       - Severity trends
       - Service reliability

       Apache Airflow
  Orchestration, retries, monitoring

Cross-cutting: Docker Compose, Pytest, GitHub Actions
Future cloud extension: Amazon S3
```

## Planned technology stack

| Area | Technology |
|---|---|
| Language | Python |
| Relational database | PostgreSQL |
| Object storage | MinIO (local), Amazon S3 (later) |
| Transformation | dbt |
| Orchestration | Apache Airflow |
| Containers | Docker, Docker Compose |
| Testing | Pytest |
| CI | GitHub Actions |
| Version control | Git, GitHub |

## Initial data model

The synthetic event dataset is planned to include:

| Field | Description |
|---|---|
| `event_id` | Unique event identifier |
| `timestamp` | Time the event was recorded |
| `service_name` | Affected service |
| `severity` | Incident severity |
| `event_type` | Event category |
| `cpu_usage` | CPU utilization percentage |
| `memory_usage` | Memory utilization percentage |
| `response_time_ms` | Response time in milliseconds |
| `incident_status` | Current or final incident status |
| `resolution_time_minutes` | Time required to resolve the incident |
| `team` | Responsible operations team |

All project data will be synthetic or public. Employer data, production logs, credentials, and personally identifiable information must not be committed.

## Planned pipeline

1. Generate or retrieve source events.
2. Extract records from supported sources.
3. Validate and standardize records.
4. Persist raw source data in the Bronze layer.
5. Load validated records into PostgreSQL staging tables.
6. Transform staging data into analytics models with dbt.
7. Run application and data quality tests.
8. Orchestrate and monitor the workflow with Airflow.
9. Publish reliability metrics for analysis.

## Engineering principles

- **Idempotency:** rerunning a pipeline must not create duplicate records.
- **Data quality:** invalid records are identified and handled explicitly.
- **Separation of concerns:** extraction, validation, storage, transformation, and orchestration remain independently testable.
- **Secure configuration:** secrets and environment-specific settings are never hardcoded.
- **Observability:** pipeline runs provide useful logs and measurable outcomes.
- **Incremental delivery:** every milestone leaves the repository understandable and documented.

## Local development

Prerequisites:

- Python 3.11 or newer
- Git
- Docker Desktop with Docker Compose

Detailed setup and run commands will be added as implementation is introduced. The project is designed to run locally first; cloud integration is a later milestone.

## Planned repository structure

The repository will grow in stages. Planned high-level areas:

```text
config/                 Application configuration
data/sample/            Small synthetic sample datasets
docs/                   Architecture and engineering documentation
ingestion/              Extraction, generation, and validation
storage/                Object-storage and database clients
transformations/        dbt project and analytical models
orchestration/          Airflow DAGs
tests/                  Unit and integration tests
cloud/                  Optional cloud integration
scripts/                Developer and pipeline entry points
.github/workflows/      Continuous integration
```

## Roadmap

- [x] Create repository and define project scope.
- [x] Document target architecture and engineering principles.
- [ ] Establish local Python project and configuration.
- [ ] Implement synthetic event generation and ingestion.
- [ ] Add data validation and idempotent loading.
- [ ] Integrate MinIO and PostgreSQL.
- [ ] Build dbt models and data quality tests.
- [ ] Orchestrate the pipeline with Airflow.
- [ ] Add automated tests and GitHub Actions.
- [ ] Add optional Amazon S3 integration and final documentation.

## License

MIT License. See [LICENSE](LICENSE).
