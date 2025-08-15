@echo off
setlocal enabledelayedexpansion

REM Get the directory where this script is located
set "SCRIPT_DIR=%~dp0"
REM Get the project root directory (two levels up from scripts/windows)
for %%i in ("%SCRIPT_DIR%..\..") do set "PROJECT_ROOT=%%~fi"
REM Get the docker directory
set "DOCKER_DIR=%PROJECT_ROOT%\docker"

echo ========================================
echo 🤖 Starting Your AI Assistant
echo ========================================
echo.

echo 🔍 Checking if Docker is ready...
docker info >nul 2>&1
if errorlevel 1 (
    echo ❌ Docker is not running!
    echo.
    echo Please start Docker Desktop and try again.
    echo You can download it from: https://docker.com
    pause
    exit /b 1
)

echo ✅ Docker is ready!

echo.
echo 🔧 Setting up your AI...
if not exist "%DOCKER_DIR%\.env" (
    echo Creating your AI configuration...
    copy "%DOCKER_DIR%\env.example" "%DOCKER_DIR%\.env"
    echo ✅ Configuration created
)

REM Fix common path issues
powershell -Command "if ((Get-Content '%DOCKER_DIR%\.env') -match 'MILESTONE2_PATH=../milestone2_finetuning') { (Get-Content '%DOCKER_DIR%\.env') -replace 'MILESTONE2_PATH=../milestone2_finetuning', 'MILESTONE2_PATH=../../milestone2_finetuning' | Set-Content '%DOCKER_DIR%\.env'; Write-Host '✅ Fixed AI model path' }"

echo.
echo 🚀 Starting your AI assistant...
cd /d "%DOCKER_DIR%"
docker-compose --profile cpu up -d

if errorlevel 1 (
    echo.
    echo ❌ Failed to start your AI!
    echo.
    echo Common solutions:
    echo - Make sure Docker Desktop is running
    echo - Close other programs to free up memory
    echo - Restart your computer and try again
    pause
    exit /b 1
)

echo.
echo ⏳ Your AI is starting up...
echo This may take a few minutes on first run.
timeout /t 10 /nobreak >nul

echo.
echo 🔍 Checking if your AI is ready...
curl -s http://localhost:8000/health >nul 2>&1
if errorlevel 1 (
    echo ⚠️  Your AI is still starting up...
    echo This is normal for the first time.
    echo You can try chatting in a moment.
) else (
    echo ✅ Your AI is ready to chat!
)

echo.
echo ========================================
echo 🎉 Your AI Assistant is Ready!
echo ========================================
echo.
echo 💬 To start chatting: scripts\windows\chat.bat
echo 🌐 Web interface: http://localhost:8000/docs
echo 🛑 To stop AI: scripts\windows\stop.bat
echo.
