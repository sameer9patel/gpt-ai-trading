@echo off
title Atlas AI Crypto Terminal 2.0 (24x7)
cd /d "%~dp0AI_Trading_Agent_Localhost_v2_Crypto"

echo ======================================================
echo       Starting Atlas AI Crypto Terminal 2.0...
echo   (24/7 Global Crypto Feed ^| Autonomous Algorithmic Desk)
echo ======================================================
echo Dashboard URL: http://127.0.0.1:8001
echo.

start "" cmd /c "timeout /t 2 /nobreak >nul & start http://127.0.0.1:8001"

"..\AI_Trading_Agent_Localhost_v1\.venv\Scripts\python.exe" -m uvicorn app:app --host 127.0.0.1 --port 8001

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo [ERROR] Crypto Server encountered an error.
    pause
)
