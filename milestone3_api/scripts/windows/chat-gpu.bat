@echo off
setlocal enabledelayedexpansion

REM Get the directory where this script is located
set "SCRIPT_DIR=%~dp0"
REM Get the project root directory (two levels up from scripts/windows)
for %%i in ("%SCRIPT_DIR%..\..") do set "PROJECT_ROOT=%%~fi"

echo ========================================
echo 💬 Chat with Your AI Assistant (GPU)
echo ========================================
echo.

REM Check if API is running
echo 🔍 Checking if your AI is ready...
curl -s http://localhost:8001/health >nul 2>&1
if errorlevel 1 (
    echo ❌ Your AI is not running!
    echo.
    echo Please start your AI first:
    echo   scripts\windows\run-gpu.bat
    echo.
    echo Or use CPU version:
    echo   scripts\windows\run-cpu.bat
    pause
    exit /b 1
)

echo ✅ Your AI is ready to chat with GPU acceleration!
echo.
echo 💡 Just type your message and press Enter to chat!
echo 💡 Type 'quit', 'exit', or 'bye' when you're done.
echo 💡 Type 'help' for more options.
echo.

:chat_loop
echo.
set /p "user_input=You: "

REM Check for exit commands
if /i "%user_input%"=="quit" goto :end_chat
if /i "%user_input%"=="exit" goto :end_chat
if /i "%user_input%"=="bye" goto :end_chat

REM Check for help command
if /i "%user_input%"=="help" (
    echo.
    echo Available commands:
    echo   help     - Show this help message
    echo   quit     - End the conversation
    echo   exit     - End the conversation
    echo   bye      - End the conversation
    echo   clear    - Clear the screen
    echo.
    goto :chat_loop
)

REM Check for clear command
if /i "%user_input%"=="clear" (
    cls
    echo ========================================
    echo 💬 Chat with Your AI Assistant (GPU)
    echo ========================================
    echo.
    echo 💡 Just type your message and press Enter to chat!
    echo 💡 Type 'quit', 'exit', or 'bye' when you're done.
    echo 💡 Type 'help' for more options.
    echo.
    goto :chat_loop
)

REM Skip empty input
if "%user_input%"=="" goto :chat_loop

echo 🤖 AI: Thinking...
echo.

REM Send the request and save response to temporary file
set "temp_file=%TEMP%\ai_chat_%RANDOM%.json"
curl -X POST "http://localhost:8001/generate" ^
  -H "Content-Type: application/json" ^
  -d "{\"prompt\": \"%user_input%\", \"max_length\": 150, \"temperature\": 0.8}" ^
  --silent ^
  --show-error > "%temp_file%"

if errorlevel 1 (
    echo Sorry, I'm having trouble connecting to the AI service.
    if exist "%temp_file%" del "%temp_file%"
    goto :chat_loop
)

REM Display the response
if exist "%temp_file%" (
    powershell -Command "try { $response = Get-Content '%temp_file%' | ConvertFrom-Json; Write-Host $response.text -ForegroundColor Green; } catch { Write-Host 'Sorry, I couldn''t generate a response.' -ForegroundColor Red; }"
    del "%temp_file%"
) else (
    echo Sorry, I couldn't generate a response.
)

goto :chat_loop

:end_chat
echo.
echo 👋 Goodbye! Thanks for chatting with me!
echo.
