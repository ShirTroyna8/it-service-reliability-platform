
from datetime import datetime


VALID_SEVERITIES = {"low", "medium", "high", "critical"}
VALID_STATUSES = {"open", "in_progress", "resolved"}


def validate_incident(incident):
    errors = []

    required_fields = [
        "incident_id",
        "timestamp",
        "service_name",
        "severity",
        "team",
        "status",
    ]

    # Check required fields
    for field in required_fields:
        if not incident.get(field):
            errors.append(f"Missing required field: {field}")

    # Validate severity
    if incident.get("severity") not in VALID_SEVERITIES:
        errors.append("Invalid severity")

    # Validate status
    status = incident.get("status")

    if status not in VALID_STATUSES:
        errors.append("Invalid status")

    # Validate timestamp
    try:
        datetime.fromisoformat(incident["timestamp"])
    except (ValueError, TypeError, KeyError):
        errors.append("Invalid timestamp")

    # Validate resolution time
    resolution_time = incident.get("resolution_time_minutes")

    if status == "resolved":
        if resolution_time in (None, ""):
            errors.append("Resolved incident must have a resolution time")
        else:
            try:
                if float(resolution_time) <= 0:
                    errors.append("Resolution time must be positive")
            except (ValueError, TypeError):
                errors.append("Invalid resolution time")

    elif resolution_time not in (None, ""):
        errors.append("Unresolved incident cannot have a resolution time")

    return errors
