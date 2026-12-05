
"""
DengueWatch NEA
Development environment verification.
"""

import sys
import time
import shutil
import logging
import platform
# Required for trusted Git and Docker CLI commands.
import subprocess  # nosec B404


from pathlib import Path


BASE_DIR = Path(__file__).resolve().parents[1]

REQUIRED_PYTHON = (3, 13)

REQUIRED_FILES = [
    ".env.example",
    "docker-compose.yml",
    "requirements.txt",
    "requirements/base.txt",
    "requirements/dev.txt",
    "requirements/analytics.txt",
    "database/init/01_init_database.sql",
    "database/migrations/001_create_sandbox.sql",
    "database/seeds/01_seed_localidades.sql",
    "scripts/test_db_connection.py",
    "scripts/seed_database.py",
    "scripts/backup_database.py",
    "pytest.ini",
]

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)

logger = logging.getLogger(__name__)


def run_command(command: list[str]) -> str:
    """Execute a trusted system command and return its output."""

    if not command or command[0] not in {"git", "docker"}:
        raise ValueError("Unsupported system command")

    executable = shutil.which(command[0])

    if executable is None:
        raise RuntimeError(
            f"Executable not found: {command[0]}"
        )

    safe_command = [executable, *command[1:]]

    # Arguments are generated internally and are not shell expressions.
    result = subprocess.run(  # nosec B603
        safe_command,
        cwd=BASE_DIR,
        shell=False,
        capture_output=True,
        text=True,
        check=True,
        timeout=30,
    )

    return result.stdout.strip()


def verify_python() -> None:
    """Validate the Python version."""

    current_version = sys.version_info[:2]

    if current_version != REQUIRED_PYTHON:
        raise RuntimeError(
            "Python 3.13 is required. "
            f"Detected: {platform.python_version()}"
        )

    logger.info(
        "[OK] Python: %s",
        platform.python_version(),
    )


def verify_command(
    executable: str,
    arguments: list[str],
) -> None:
    """Verify that a system executable is available."""

    if shutil.which(executable) is None:
        raise RuntimeError(
            f"Executable not found: {executable}"
        )

    version = run_command(
        [executable, *arguments]
    )

    logger.info("[OK] %s", version)


def verify_docker_engine() -> None:
    """Verify connectivity with Docker Engine."""

    version = run_command([
        "docker",
        "info",
        "--format",
        "{{.ServerVersion}}",
    ])

    logger.info(
        "[OK] Docker Engine: %s",
        version,
    )


def verify_docker_compose() -> None:
    """Verify Docker Compose availability."""

    version = run_command([
        "docker",
        "compose",
        "version",
    ])

    logger.info("[OK] %s", version)


def verify_project_files() -> None:
    """Verify required repository files."""

    missing_files = [
        filename
        for filename in REQUIRED_FILES
        if not (BASE_DIR / filename).is_file()
        or (BASE_DIR / filename).stat().st_size == 0
    ]

    if missing_files:
        raise RuntimeError(
            "Missing or empty project files: "
            + ", ".join(missing_files)
        )

    logger.info(
        "[OK] Required project files: %s",
        len(REQUIRED_FILES),
    )


def main() -> int:

    start_time = time.perf_counter()
    failures = 0

    logger.info("=" * 65)
    logger.info("DENGUEWATCH NEA - ENVIRONMENT CHECK")
    logger.info("=" * 65)

    logger.info(
        "Operating system: %s",
        platform.system(),
    )

    logger.info(
        "Architecture: %s",
        platform.machine(),
    )

    checks = [
        ("Python", verify_python),
        (
            "Git",
            lambda: verify_command(
                "git", ["--version"]
            ),
        ),
        (
            "Docker CLI",
            lambda: verify_command(
                "docker", ["--version"]
            ),
        ),
        ("Docker Engine", verify_docker_engine),
        ("Docker Compose", verify_docker_compose),
        ("Project files", verify_project_files),
    ]

    for check_name, check_function in checks:

        try:
            check_function()

        except Exception as error:

            failures += 1

            logger.error(
                "[FAILED] %s: %s",
                check_name,
                error,
            )

    elapsed = time.perf_counter() - start_time

    logger.info("=" * 65)

    if failures:
        logger.error(
            "ENVIRONMENT STATUS: FAILED"
        )
        logger.error(
            "Failed checks: %s",
            failures,
        )
    else:
        logger.info(
            "ENVIRONMENT STATUS: READY"
        )

    logger.info(
        "Execution time: %.3f seconds",
        elapsed,
    )

    logger.info("=" * 65)

    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
