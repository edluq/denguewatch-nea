
#!/usr/bin/env bash

# =============================================
# DENGUEWATCH NEA
# Linux and macOS Development Setup
# =============================================

set -Eeuo pipefail

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
STARTED_AT=$(date +%s)
SKIP_TESTS=false

# =============================================
# Helper functions
# =============================================

write_step() {
    printf '\n========================================\n'
    printf '%s\n' "$1"
    printf '========================================\n'
}

fail() {
    printf '\nERROR: %s\n' "$1" >&2
    exit 1
}

assert_command() {
    command -v "$1" >/dev/null 2>&1 \
        || fail "Required command not found: $1"

    printf '[OK] %s\n' "$1"
}

on_exit() {
    local exit_code=$?

    if [[ "$exit_code" -ne 0 ]]; then
        printf '\nSETUP STATUS: FAILED\n' >&2
        printf 'Exit code: %s\n' "$exit_code" >&2
    fi
}

trap on_exit EXIT

# =============================================
# Parse arguments
# =============================================

for argument in "$@"; do
    case "$argument" in
        --skip-tests)
            SKIP_TESTS=true
            ;;
        *)
            fail "Unknown argument: $argument"
            ;;
    esac
done

cd "$PROJECT_ROOT"

write_step "DENGUEWATCH NEA - DEVELOPMENT SETUP"

printf 'Project root: %s\n' "$PROJECT_ROOT"

# =============================================
# 1. Check prerequisites
# =============================================

write_step "1/9 - Checking prerequisites"

assert_command git
assert_command docker

if command -v python3.13 >/dev/null 2>&1; then
    PYTHON_COMMAND="python3.13"
elif command -v python3 >/dev/null 2>&1; then
    PYTHON_COMMAND="python3"
else
    fail "Python 3.13 is required"
fi

"$PYTHON_COMMAND" -c \
    'import sys; sys.exit(0 if sys.version_info[:2] == (3, 13) else 1)' \
    || fail "Python 3.13 is required"

"$PYTHON_COMMAND" --version

docker info --format '{{.ServerVersion}}' \
    || fail "Docker Engine is not running"

docker compose version \
    || fail "Docker Compose is not available"

# =============================================
# 2. Environment configuration
# =============================================

write_step "2/9 - Configuring environment"

if [[ ! -f ".env" ]]; then

    [[ -f ".env.example" ]] \
        || fail ".env.example not found"

    (umask 077; cp .env.example .env)

    printf '.env created from template\n'

    fail "Edit .env and run setup again."

else

    printf '[OK] Existing .env preserved\n'

fi

if grep -q "CAMBIAR_PASSWORD" .env; then
    fail "Replace placeholder passwords in .env"
fi

# =============================================
# 3. Python virtual environment
# =============================================

write_step "3/9 - Preparing Python environment"

if [[ ! -x ".venv/bin/python" ]]; then

    if [[ -e ".venv" ]]; then
        fail "Existing .venv is incompatible. Use a separate Linux clone or recreate the virtual environment."
    fi

    "$PYTHON_COMMAND" -m venv .venv

fi

VENV_PYTHON="$PROJECT_ROOT/.venv/bin/python"

"$VENV_PYTHON" -c \
    'import sys; sys.exit(0 if sys.version_info[:2] == (3, 13) else 1)' \
    || fail "Virtual environment must use Python 3.13"

"$VENV_PYTHON" --version

# =============================================
# 4. Install dependencies
# =============================================

write_step "4/9 - Installing dependencies"

"$VENV_PYTHON" -m pip install -r requirements.txt

"$VENV_PYTHON" -m pip check

# =============================================
# 5. Validate project
# =============================================

write_step "5/9 - Validating project"

"$VENV_PYTHON" -m scripts.verify_environment

docker compose config --quiet

# =============================================
# 6. Start infrastructure
# =============================================

write_step "6/9 - Starting infrastructure"

docker compose up -d --wait --wait-timeout 180

docker compose ps

# =============================================
# 7. Database initialization
# =============================================

write_step "7/9 - Applying migrations and seed"

"$VENV_PYTHON" -m scripts.seed_database

# =============================================
# 8. Database health check
# =============================================

write_step "8/9 - Running database health check"

"$VENV_PYTHON" -m scripts.test_db_connection

# =============================================
# 9. Automated testing
# =============================================

write_step "9/9 - Running automated tests"

if [[ "$SKIP_TESTS" == true ]]; then

    printf 'Automated tests skipped\n'

else

    "$VENV_PYTHON" -m pytest \
        --cov=src \
        --cov-report=term-missing \
        --cov-fail-under=80

fi

# =============================================
# Final report
# =============================================

ELAPSED=$(( $(date +%s) - STARTED_AT ))

write_step "SETUP COMPLETED"

printf 'SETUP STATUS: SUCCESS\n'
printf 'Execution time: %s seconds\n' "$ELAPSED"

printf '\nActivate Python environment:\n'
printf 'source .venv/bin/activate\n'

printf '\nCheck infrastructure:\n'
printf 'docker compose ps\n'

printf '\nRun sample ETL pipeline:\n'
printf 'python -m scripts.run_locations_pipeline\n'

if [[ "$SKIP_TESTS" == true ]]; then
    printf '\nWARNING: Tests were not executed.\n'
fi

exit 0
