@echo off
cd /d "%~dp0"

echo ApexLock - API + Streamlit
echo.

if "%OPENAI_API_KEY%"=="" (
    echo WARNING: OPENAI_API_KEY not set. Set it for claim generation.
    echo Example: set OPENAI_API_KEY=sk-xxx
    echo.
)

echo Installing dependencies (first run only)...
pip install -e . -q 2>nul

echo.
echo Starting API on http://localhost:8000
echo Starting Streamlit on http://localhost:8501
echo.
echo Two windows will open. Close them to stop.
echo.

start "ApexLock API" cmd /k "cd /d %~dp0 && uvicorn apexlock.api.main:app --host 0.0.0.0 --port 8000"
timeout /t 3 /nobreak >nul
start "ApexLock UI" cmd /k "cd /d %~dp0 && streamlit run apexlock/ui/app.py --server.port 8501 --server.address 0.0.0.0"

echo Both started. Close this window when done.
pause
