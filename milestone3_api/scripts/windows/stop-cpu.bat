@echo off

REM Get the directory where this script is located
set "SCRIPT_DIR=%~dp0"
REM Get the project root directory (two levels up from scripts/windows)
for %%i in ("%SCRIPT_DIR%..\..") do set "PROJECT_ROOT=%%~fi"
REM Get the docker directory
set "DOCKER_DIR=%PROJECT_ROOT%\docker"

echo ========================================
echo 🛑 Stopping Your AI Assistant
echo ========================================
echo.

echo 🔍 Checking Docker...
docker info >nul 2>&1
if errorlevel 1 (
    echo ❌ Docker is not running!
    echo No AI services to stop.
    pause
    exit /b 1
)

echo ✅ Docker is running!

echo.
echo 🛑 Stopping your AI assistant...
cd /d "%DOCKER_DIR%"
docker-compose down llm-api-cpu

if errorlevel 1 (
    echo.
    echo ❌ Failed to stop your AI!
    echo.
    echo Common solutions:
    echo - Try running as administrator
    echo - Restart Docker Desktop
    echo - Restart your computer
    pause
    exit /b 1
)

echo.
echo ✅ Your AI assistant has been stopped!
echo.
echo 💡 To start your AI again: scripts\windows\run-cpu.bat
echo 💡 Or use the old script: scripts\windows\start.bat
echo.

cd /d "%PROJECT_ROOT%"