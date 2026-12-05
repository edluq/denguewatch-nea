"""
DengueWatch NEA
Development database initialization.
"""

import logging
import os
import re
import shutil
import subprocess  # nosec B404
import sys

from pathlib import Path
from time import perf_counter

from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parents[1]

load_dotenv(BASE_DIR / ".env")

SQL_FILES = [
    BASE_DIR / "database/migrations/001_create_sandbox.sql",
    BASE_DIR / "database/seeds/01_seed_localidades.sql",
]

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)

logger = logging.getLogger(__name__)

def validate_database_identifier(value: str) -> str:
    """Validate project database and role identifiers."""

    if not re.fullmatch(
        r"[A-Za-z_][A-Za-z0-9_]{0,62}",
        value,
    ):
        raise ValueError(
            "Invalid database or role identifier"
        )

    return value

def execute_sql_file(
    sql_file: Path,
    database_user: str,
    database_name: str,
) -> None:
    """Execute an approved local SQL file through Docker."""

    sql_file = sql_file.resolve()

    allowed_files = {
        path.resolve()
        for path in SQL_FILES
    }

    if sql_file not in allowed_files:
        raise ValueError("SQL file is not approved")

    if not sql_file.is_file():
        raise FileNotFoundError(
            f"SQL file not found: {sql_file}"
        )

    if sql_file.stat().st_size == 0:
        raise ValueError(
            f"SQL file is empty: {sql_file}"
        )

    database_user = validate_database_identifier(
        database_user
    )

    database_name = validate_database_identifier(
        database_name
    )

    docker = shutil.which("docker")

    if docker is None:
        raise RuntimeError("Docker executable not found")

    logger.info("Executing: %s", sql_file.name)

    command = [
        docker,
        "compose",
        "exec",
        "-T",
        "postgres",
        "psql",
        "-X",
        "-U",
        database_user,
        "-d",
        database_name,
        "-v",
        "ON_ERROR_STOP=1",
        "-f",
        "-",
    ]

    with sql_file.open("rb") as sql_stream:

        # Approved SQL files and validated command arguments.
        subprocess.run(  # nosec B603
            command,
            stdin=sql_stream,
            cwd=BASE_DIR,
            shell=False,
            check=True,
            timeout=120,
        )

    logger.info(
        "SQL execution completed: %s",
        sql_file.name,
    )


def main() -> int:
    """Initialize the development database."""

    started_at = perf_counter()

    logger.info("=" * 50)
    logger.info("DENGUEWATCH NEA - DATABASE SEED")
    logger.info("=" * 50)

    try:
        app_env = os.getenv("APP_ENV", "").lower()

        if app_env not in {"development", "test", "testing"}:
            raise RuntimeError(
                "Database seed is only allowed "
                "in development or testing environments"
            )

        database_user = os.environ["POSTGRES_USER"]
        database_name = os.environ["POSTGRES_DB"]

        logger.info("Environment: %s", app_env)
        logger.info("Database: %s", database_name)

        for sql_file in SQL_FILES:
            execute_sql_file(
                sql_file,
                database_user,
                database_name,
            )

        elapsed = perf_counter() - started_at

        logger.info(
            "Execution time: %.2f seconds",
            elapsed,
        )

        logger.info("SEED STATUS: SUCCESS")

        return 0

    except Exception:
        logger.exception(
            "Database initialization failed"
        )

        logger.error("SEED STATUS: FAILED")

        return 1


if __name__ == "__main__":
    sys.exit(main())