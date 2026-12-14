@echo off
setlocal
title AI Trading Terminal
set "APP_DIR=%~dp0AI_Trading_Agent_Localhost_v1"
set "PYTHON=%APP_DIR%\.venv\Scripts\python.exe"
set "URL=http://127.0.0.1:8001/"

echo ======================================================
echo           Starting AI Trading Terminal...
echo ======================================================
echo Dashboard URL: %URL%
echo.

if not exist "%PYTHON%" (
    echo [WARN] Project Python environment not found; using system Python.
    set "PYTHON=python"
)

:: A copied virtual environment can exist but point to Python on another computer.
"%PYTHON%" --version >nul 2>&1
if errorlevel 1 (
    echo [WARN] Project Python environment is unusable; using system Python.
    set "PYTHON=python"
)

"%PYTHON%" --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python was not found. Install Python 3.10 or newer and try again.
    pause
    exit /b 1
)

"%PYTHON%" -c "import fastapi, uvicorn, httpx, dotenv, dhanhq" >nul 2>&1
if errorlevel 1 (
    echo [ERROR] The selected Python is missing one or more app dependencies.
    echo Install the packages from "%APP_DIR%\requirements.txt" and try again.
    pause
    exit /b 1
)

cd /d "%APP_DIR%"

powershell -NoProfile -Command "try { $response = Invoke-WebRequest -UseBasicParsing -Uri 'http://127.0.0.1:8001/' -TimeoutSec 2; if ($response.StatusCode -eq 200) { exit 0 } } catch {}; exit 1"
if not errorlevel 1 (
    echo [INFO] AI Trading Terminal is already active.
    echo Opening dashboard in your default browser...
    start "" "%URL%"
    exit /b 0
)

echo Starting the local backend and dashboard...
start "" powershell.exe -NoProfile -WindowStyle Hidden -Command "$url = 'http://127.0.0.1:8001/'; for ($i = 0; $i -lt 90; $i++) { try { $response = Invoke-WebRequest -UseBasicParsing -Uri $url -TimeoutSec 2; if ($response.StatusCode -eq 200) { Start-Process $url; exit 0 } } catch {}; Start-Sleep -Seconds 1 }"

"%PYTHON%" -m uvicorn app:app --host 127.0.0.1 --port 8001

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo [ERROR] Server encountered an error.
    pause
)
