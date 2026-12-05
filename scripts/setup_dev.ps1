
# =============================================
# DENGUEWATCH NEA
# Windows Development Environment Setup
# Compatible with PowerShell 5.1
# =============================================

param(
    [switch]$SkipTests
)

$ErrorActionPreference = "Stop"

$ProjectRoot = Split-Path -Parent $PSScriptRoot
$OriginalLocation = Get-Location
$StartedAt = Get-Date

# =============================================
# Helper functions
# =============================================

function Write-Step {
    param([string]$Message)

    Write-Host ""
    Write-Host "========================================" -ForegroundColor Cyan
    Write-Host $Message -ForegroundColor Cyan
    Write-Host "========================================" -ForegroundColor Cyan
}

function Assert-ExitCode {
    param([string]$Message)

    if ($LASTEXITCODE -ne 0) {
        throw "$Message (Exit code: $LASTEXITCODE)"
    }
}

function Assert-Command {
    param([string]$Command)

    if (-not (Get-Command $Command -ErrorAction SilentlyContinue)) {
        throw "Required command not found: $Command"
    }

    Write-Host "[OK] $Command" -ForegroundColor Green
}

# =============================================
# Main setup
# =============================================

try {

    Set-Location $ProjectRoot

    Write-Step "DENGUEWATCH NEA - DEVELOPMENT SETUP"

    Write-Host "Project root: $ProjectRoot"

    # -----------------------------------------
    # 1. Check prerequisites
    # -----------------------------------------

    Write-Step "1/9 - Checking prerequisites"

    Assert-Command "git"
    Assert-Command "docker"

    if (Get-Command py -ErrorAction SilentlyContinue) {

        $PythonCommand = "py"
        $PythonArguments = @("-3.13")

    }
    elseif (Get-Command python -ErrorAction SilentlyContinue) {

        $PythonCommand = "python"
        $PythonArguments = @()

    }
    else {

        throw "Python 3.13 is required"

    }

    & $PythonCommand @PythonArguments -c "import sys; sys.exit(0 if sys.version_info[:2] == (3, 13) else 1)"

    Assert-ExitCode "Python 3.13 is required"

    & $PythonCommand @PythonArguments --version

    Assert-ExitCode "Python validation failed"

    docker info --format "{{.ServerVersion}}"

    Assert-ExitCode "Docker Engine is not running"

    docker compose version

    Assert-ExitCode "Docker Compose is not available"

    # -----------------------------------------
    # 2. Environment configuration
    # -----------------------------------------

    Write-Step "2/9 - Configuring environment"

    if (-not (Test-Path ".env")) {

        if (-not (Test-Path ".env.example")) {

            throw ".env.example not found"

        }

        Copy-Item ".env.example" ".env"

        Write-Host ".env created from template" -ForegroundColor Yellow

        Write-Host "Configure your local credentials before continuing."

        throw "Edit .env and run setup again."

    }
    else {

        Write-Host "[OK] Existing .env preserved" -ForegroundColor Green

    }

    if (Select-String -Path ".env" -Pattern "CAMBIAR_PASSWORD" -Quiet) {

        throw "Replace placeholder passwords in .env"

    }

    # -----------------------------------------
    # 3. Python virtual environment
    # -----------------------------------------

    Write-Step "3/9 - Preparing Python environment"

    if (-not (Test-Path ".venv\Scripts\python.exe")) {

        & $PythonCommand @PythonArguments -m venv .venv

        Assert-ExitCode "Virtual environment creation failed"

    }

    $VenvPython = Join-Path $ProjectRoot ".venv\Scripts\python.exe"

    & $VenvPython -c "import sys; sys.exit(0 if sys.version_info[:2] == (3, 13) else 1)"

    Assert-ExitCode "Virtual environment must use Python 3.13"

    & $VenvPython --version

    Assert-ExitCode "Virtual environment validation failed"

    # -----------------------------------------
    # 4. Install dependencies
    # -----------------------------------------

    Write-Step "4/9 - Installing dependencies"

    & $VenvPython -m pip install -r requirements.txt

    Assert-ExitCode "Dependency installation failed"

    & $VenvPython -m pip check

    Assert-ExitCode "Dependency validation failed"

    # -----------------------------------------
    # 5. Validate project
    # -----------------------------------------

    Write-Step "5/9 - Validating project"

    & $VenvPython -m scripts.verify_environment

    Assert-ExitCode "Environment validation failed"

    docker compose config --quiet

    Assert-ExitCode "Docker Compose configuration is invalid"

    # -----------------------------------------
    # 6. Start infrastructure
    # -----------------------------------------

    Write-Step "6/9 - Starting infrastructure"

    docker compose up -d --wait --wait-timeout 180

    Assert-ExitCode "Docker Compose startup failed"

    docker compose ps

    Assert-ExitCode "Container status check failed"

    # -----------------------------------------
    # 7. Database initialization
    # -----------------------------------------

    Write-Step "7/9 - Applying migrations and seed"

    & $VenvPython -m scripts.seed_database

    Assert-ExitCode "Database initialization failed"

    # -----------------------------------------
    # 8. Database health check
    # -----------------------------------------

    Write-Step "8/9 - Running database health check"

    & $VenvPython -m scripts.test_db_connection

    Assert-ExitCode "Database health check failed"

    # -----------------------------------------
    # 9. Automated testing
    # -----------------------------------------

    Write-Step "9/9 - Running automated tests"

    if ($SkipTests) {

        Write-Host "Automated tests skipped" -ForegroundColor Yellow

    }
    else {

        & $VenvPython -m pytest `
            --cov=src `
            --cov-report=term-missing `
            --cov-fail-under=80

        Assert-ExitCode "Automated tests failed"

    }

    # -----------------------------------------
    # Final report
    # -----------------------------------------

    $Elapsed = (Get-Date) - $StartedAt

    Write-Step "SETUP COMPLETED"

    Write-Host "SETUP STATUS: SUCCESS" -ForegroundColor Green

    Write-Host "Execution time: $($Elapsed.TotalSeconds) seconds"

    Write-Host ""
    Write-Host "Activate Python environment:"
    Write-Host ".\.venv\Scripts\Activate.ps1"

    Write-Host ""
    Write-Host "Check infrastructure:"
    Write-Host "docker compose ps"

    Write-Host ""
    Write-Host "Run sample ETL pipeline:"
    Write-Host "python -m scripts.run_locations_pipeline"

    if ($SkipTests) {

        Write-Host "WARNING: Tests were not executed." -ForegroundColor Yellow

    }

    exit 0

}
catch {

    Write-Host ""
    Write-Host "SETUP STATUS: FAILED" -ForegroundColor Red

    Write-Host $_.Exception.Message -ForegroundColor Red

    exit 1

}
finally {

    Set-Location $OriginalLocation

}
