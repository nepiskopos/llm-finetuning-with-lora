@echo off
setlocal enabledelayedexpansion

REM Get the directory where this script is located
set "SCRIPT_DIR=%~dp0"
REM Get the project root directory (two levels up from scripts/windows)
for %%i in ("%SCRIPT_DIR%..\..") do set "PROJECT_ROOT=%%~fi"
REM Get the docker directory
set "DOCKER_DIR=%PROJECT_ROOT%\docker"

echo ========================================
echo 🔧 System Setup Check
echo ========================================
echo.

echo Checking essential files...
if exist "%PROJECT_ROOT%\app\main.py" (
    echo ✅ AI application found
) else (
    echo ❌ AI application missing
    pause
    exit /b 1
)

if exist "%DOCKER_DIR%\Dockerfile" (
    echo ✅ Docker configuration found
) else (
    echo ❌ Docker configuration missing
    pause
    exit /b 1
)

if exist "%DOCKER_DIR%\docker-compose.yml" (
    echo ✅ Docker Compose found
) else (
    echo ❌ Docker Compose missing
    pause
    exit /b 1
)

echo.
echo Checking Docker installation...
docker --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Docker is not installed
    echo Please install Docker Desktop from https://www.docker.com/products/docker-desktop
    pause
    exit /b 1
) else (
    echo ✅ Docker is installed
)

docker info >nul 2>&1
if errorlevel 1 (
    echo ⚠️  Docker is not running
    echo Please start Docker Desktop
) else (
    echo ✅ Docker is running
)

echo.
echo Checking model files...
if exist "%PROJECT_ROOT%\..\milestone2_finetuning\adapters\adapter_model.safetensors" (
    echo ✅ AI model files found
) else (
    echo ⚠️  AI model files not found
    echo Make sure milestone2 is completed before using the AI
)

echo.
echo ========================================
echo ✅ Setup check completed!
echo ========================================
echo.
echo Next steps:
echo 1. Make sure Docker Desktop is running
echo 2. Run: scripts\windows\run-cpu.bat
echo 3. Run: scripts\windows\chat.bat
echo.
