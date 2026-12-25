
import os

import psycopg
from dotenv import load_dotenv


load_dotenv()


def get_postgres_connection():
    """Create and return a PostgreSQL database connection."""

    connection_params = {
        "host": os.getenv("POSTGRES_HOST", "localhost"),
        "port": int(os.getenv("POSTGRES_PORT", "5432")),
        "dbname": os.getenv("POSTGRES_DB"),
        "user": os.getenv("POSTGRES_USER"),
        "password": os.getenv("POSTGRES_PASSWORD"),
        "connect_timeout": 5,
    }

    required_params = ("dbname", "user", "password")

    missing_params = [
        param
        for param in required_params
        if not connection_params[param]
    ]

    if missing_params:
        raise ValueError(
            "Missing PostgreSQL environment variables: "
            + ", ".join(missing_params)
        )

    return psycopg.connect(**connection_params)
