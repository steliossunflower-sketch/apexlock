@echo off
cd /d "%~dp0"

REM Load .env if exists
if exist .env (
    for /f "usebackq tokens=1,* delims==" %%a in (".env") do set "%%a=%%b"
)

echo ApexLock - Streamlit Demo
echo.
echo Starting on http://localhost:8505
echo Open this URL in your browser.
echo Press Ctrl+C to stop.
echo.

start http://localhost:8505

streamlit run apexlock/ui/app.py --server.port 8505 --server.address localhost
