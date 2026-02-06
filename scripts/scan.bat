@echo off
echo ========================================
echo   Proxy Pool Port Scanner
echo ========================================
echo.

set /p START_PORT="Start port (default: 10000): "
if "%START_PORT%"=="" set START_PORT=10000

set /p END_PORT="End port (default: 10050): "
if "%END_PORT%"=="" set END_PORT=10050

echo.
echo [INFO] Scanning ports %START_PORT% - %END_PORT%
echo.

cd..
python -c "from core.scanner import scan_port_range, save_pool; proxies = scan_port_range(%START_PORT%, %END_PORT%, max_workers=10); save_pool(proxies) if proxies else print('[WARN] No valid proxies found')"

echo.
echo [OK] Scan complete! Results saved to data/pool.json
echo.
pause
