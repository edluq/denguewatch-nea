"""
DengueWatch NEA
PostgreSQL logical backup automation.
"""

import re
import shutil
from pathlib import PurePosixPath
import hashlib
import json
import logging
import os
# Required for trusted Docker and PostgreSQL CLI operations.
import subprocess  # nosec B404
import sys

from datetime import datetime, timezone
from pathlib import Path
from time import perf_counter
from uuid import uuid4

from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parents[1]

load_dotenv(BASE_DIR / ".env")

BACKUP_DIR = BASE_DIR / "backups/postgres"
METADATA_DIR = BASE_DIR / "backups/metadata"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)

logger = logging.getLogger(__name__)


def run_command(
    command: list[str],
    capture_output: bool = False,
) -> str:
    """Execute a trusted Docker command."""

    if not command or command[0] != "docker":
        raise ValueError("Unsupported system command")

    docker = shutil.which("docker")

    if docker is None:
        raise RuntimeError("Docker executable not found")

    safe_command = [docker, *command[1:]]

    # Docker arguments are constructed internally.
    result = subprocess.run(  # nosec B603
        safe_command,
        cwd=BASE_DIR,
        shell=False,
        capture_output=capture_output,
        text=True,
        check=True,
        timeout=600,
    )

    return (result.stdout or "").strip()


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


def create_remote_temp_directory() -> str:
    """Create a private temporary directory in PostgreSQL."""

    directory = run_command(
        [
            "docker", "compose", "exec", "-T",
            "postgres",
            "mktemp",
            "-d",
            "-t",
            "denguewatch-backup.XXXXXXXXXX",
        ],
        capture_output=True,
    )

    path = PurePosixPath(directory)

    if (
        not path.is_absolute()
        or ".." in path.parts
        or not re.fullmatch(
            r"denguewatch-backup\.[A-Za-z0-9]{10}",
            path.name,
        )
    ):
        raise RuntimeError(
            "Unexpected temporary directory path"
        )

    return str(path)


def calculate_sha256(file_path: Path) -> str:
    """Calculate the SHA-256 checksum."""

    checksum = hashlib.sha256()

    with file_path.open("rb") as file:
        for block in iter(
            lambda: file.read(1024 * 1024),
            b"",
        ):
            checksum.update(block)

    return checksum.hexdigest()


def main() -> int:
    """Generate and validate a PostgreSQL backup."""

    started_at = perf_counter()

    remote_directory = None
    remote_path = None
    partial_path = None
    metadata_partial = None

    try:
        database_user = validate_database_identifier(
            os.environ["POSTGRES_USER"]
        )

        database_name = validate_database_identifier(
            os.environ["POSTGRES_DB"]
        )

        BACKUP_DIR.mkdir(
            parents=True,
            exist_ok=True,
        )

        METADATA_DIR.mkdir(
            parents=True,
            exist_ok=True,
        )

        timestamp = datetime.now(
            timezone.utc
        ).strftime("%Y%m%d_%H%M%S")

        unique_id = uuid4().hex[:8]

        backup_name = (
            f"denguewatch_{timestamp}_{unique_id}.dump"
        )

        remote_directory = create_remote_temp_directory()

        remote_path = str(
            PurePosixPath(remote_directory) / backup_name
        )

        local_path = BACKUP_DIR / backup_name

        partial_path = BACKUP_DIR / (
            backup_name + ".partial"
        )

        metadata_path = METADATA_DIR / (
            backup_name + ".json"
        )

        metadata_partial = METADATA_DIR / (
            backup_name + ".json.partial"
        )

        logger.info("=" * 50)
        logger.info("DENGUEWATCH NEA - DATABASE BACKUP")
        logger.info("=" * 50)

        logger.info("Database: %s", database_name)

        # 1. Generate backup
        logger.info("Generating PostgreSQL backup")

        run_command([
            "docker", "compose", "exec", "-T",
            "postgres",
            "pg_dump",
            "-U", database_user,
            "-d", database_name,
            "-Fc",
            "-f", remote_path,
        ])

        # 2. Inspect archive catalog
        logger.info("Validating backup catalog")

        run_command([
            "docker", "compose", "exec", "-T",
            "postgres",
            "pg_restore",
            "--list",
            remote_path,
        ])

        # 3. Copy backup to host
        logger.info("Copying backup to host")

        run_command([
            "docker", "compose", "cp",
            f"postgres:{remote_path}",
            str(partial_path),
        ])

        # 4. Validate file
        if not partial_path.is_file():
            raise FileNotFoundError(
                "Backup file was not created"
            )

        size_bytes = partial_path.stat().st_size

        if size_bytes == 0:
            raise ValueError("Backup file is empty")

        checksum = calculate_sha256(partial_path)

        # 5. Prepare metadata
        metadata = {
            "project": "DengueWatch NEA",
            "database": database_name,
            "backup_file": backup_name,
            "backup_type": "logical_full",
            "format": "custom",
            "created_at_utc": datetime.now(
                timezone.utc
            ).isoformat(),
            "size_bytes": size_bytes,
            "sha256": checksum,
            "duration_seconds": round(
                perf_counter() - started_at,
                2,
            ),
            "archive_catalog_checked": True,
            "restore_tested": False,
            "status": "SUCCESS",
        }

        metadata_partial.write_text(
            json.dumps(
                metadata,
                indent=4,
            ),
            encoding="utf-8",
        )

        # 6. Publish completed files
        partial_path.replace(local_path)

        metadata_partial.replace(metadata_path)

        logger.info("Backup: %s", local_path)
        logger.info("Size: %s bytes", size_bytes)
        logger.info("SHA256: %s", checksum)
        logger.info("Metadata: %s", metadata_path)

        logger.info("BACKUP STATUS: SUCCESS")

        return 0

    except Exception:
        logger.exception("Database backup failed")

        logger.error("BACKUP STATUS: FAILED")

        return 1

    finally:
        # Clean up local temporary files
            for temporary_file in (
                partial_path,
                metadata_partial,
            ):
                if temporary_file is not None:
                    try:
                        temporary_file.unlink(
                            missing_ok=True
                        )
                    except OSError:
                        logger.warning(
                            "Could not remove temporary file"
                        )

            # Clean up remote backup file
            if remote_path is not None:
                try:
                    run_command([
                        "docker", "compose", "exec", "-T",
                        "postgres",
                        "rm", "-f", "--", remote_path,
                    ])
                except Exception:
                    logger.warning(
                        "Could not remove container backup"
                    )

            # Clean up remote temporary directory
            if remote_directory is not None:
                try:
                    run_command([
                        "docker", "compose", "exec", "-T",
                        "postgres",
                        "rmdir", "--", remote_directory,
                    ])
                except Exception:
                    logger.warning(
                        "Could not remove temporary directory"
                    )


if __name__ == "__main__":
    sys.exit(main())