@echo off
title AI Trading Terminal
cd /d "d:\AI AGENTS\gpt ai trading\AI_Trading_Agent_Localhost_v1"

echo ======================================================
echo           Starting AI Trading Terminal...
echo ======================================================
echo Dashboard URL: http://127.0.0.1:8001
echo.

:: Check if server is already running on port 8001
netstat -ano | findstr :8001 | findstr LISTENING >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    echo [INFO] AI Trading Terminal is already active on http://127.0.0.1:8001
    echo Opening dashboard in your default browser...
    start http://127.0.0.1:8001
    timeout /t 2 /nobreak >nul
    exit /b 0
)

:: Launch browser in background once server initializes
start "" cmd /c "timeout /t 2 /nobreak >nul & start http://127.0.0.1:8001"

:: Start FastAPI / Uvicorn server
".venv\Scripts\python.exe" -m uvicorn app:app --host 127.0.0.1 --port 8001

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo [ERROR] Server encountered an error.
    pause
)
