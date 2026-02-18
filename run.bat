@echo off
cd /d "%~dp0"

echo ApexLock - Verification layer for LLM outputs
echo.

if "%OPENAI_API_KEY%"=="" (
    echo WARNING: OPENAI_API_KEY not set. Set it for claim generation.
    echo Example: set OPENAI_API_KEY=your_key
    echo.
)

echo Starting API on http://localhost:8000
echo Docs: http://localhost:8000/docs
echo.
echo Press Ctrl+C to stop.
echo.

uvicorn apexlock.api.main:app --host 0.0.0.0 --port 8000
