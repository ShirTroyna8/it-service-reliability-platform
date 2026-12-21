
import csv
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path


SERVICES = [
    "payment-service",
    "authentication-service",
    "customer-api",
    "notification-service",
    "database-service",
]

TEAMS = [
    "NOC",
    "Backend",
    "Infrastructure",
    "Database",
    "Cloud",
]

SEVERITIES = ["low", "medium", "high", "critical"]
STATUSES = ["open", "in_progress", "resolved"]


def generate_incidents(count=500, seed=42):
    """Generate reproducible synthetic IT incident records."""

    random.seed(seed)

    incidents = []
    now = datetime.now(timezone.utc)

    for i in range(1, count + 1):
        status = random.choices(
            STATUSES,
            weights=[0.15, 0.20, 0.65],
            k=1,
        )[0]

        resolution_time = (
            random.randint(5, 480)
            if status == "resolved"
            else None
        )

        incident = {
            "incident_id": f"INC-{i:06d}",
            "timestamp": (
                now - timedelta(
                    minutes=random.randint(0, 30 * 24 * 60)
                )
            ).isoformat(),
            "service_name": random.choice(SERVICES),
            "severity": random.choices(
                SEVERITIES,
                weights=[0.40, 0.35, 0.18, 0.07],
                k=1,
            )[0],
            "team": random.choice(TEAMS),
            "status": status,
            "resolution_time_minutes": resolution_time,
        }

        incidents.append(incident)

    return incidents


def save_to_csv(incidents):
    """Save generated incidents to the sample data directory."""

    project_root = Path(__file__).resolve().parent.parent
    output_path = project_root / "data" / "sample" / "incidents.csv"

    output_path.parent.mkdir(parents=True, exist_ok=True)

    with output_path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=incidents[0].keys(),
        )
        writer.writeheader()
        writer.writerows(incidents)

    print(f"Generated {len(incidents)} incidents.")
    print(f"Output file: {output_path}")


if __name__ == "__main__":
    incidents = generate_incidents(count=500)
    save_to_csv(incidents)
