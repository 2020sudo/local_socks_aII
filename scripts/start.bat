@echo off
echo ========================================
echo   Local Proxy Pool System - Startup
echo ========================================
echo.

:: Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python not found, please install Python 3.9+
    pause
    exit /b 1
)

echo [OK] Python detected
echo.

:: Check dependencies
echo [INFO] Checking dependencies...
pip show flask >nul 2>&1
if errorlevel 1 (
    echo [WARN] Missing dependencies, installing...
    pip install -r ..\requirements.txt
    if errorlevel 1 (
        echo [ERROR] Failed to install dependencies
        pause
        exit /b 1
    )
) else (
    echo [OK] Dependencies installed
)
echo.

:: Remind user to start Clash
echo [WARN] Make sure Clash Verge is running with listeners configured
echo.
echo Press any key to start API service...
pause >nul

:: Start API service
echo.
echo [INFO] Starting Proxy Pool API Service...
cd..
python -m api.server

pause
