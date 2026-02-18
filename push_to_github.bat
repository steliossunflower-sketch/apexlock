@echo off
cd /d "%~dp0"

echo ApexLock - Push to GitHub
echo.
echo Before running, create a new repository on GitHub:
echo   1. Go to https://github.com/new
echo   2. Name it: apexlock (or your choice)
echo   3. Do NOT initialize with README
echo   4. Copy the repository URL
echo.

set /p REPO_URL="Paste your GitHub repo URL (e.g. https://github.com/username/apexlock.git): "

if "%REPO_URL%"=="" (
    echo No URL provided. Exiting.
    pause
    exit /b 1
)

echo.
echo Adding remote and pushing...
git remote add origin %REPO_URL% 2>nul
git remote set-url origin %REPO_URL% 2>nul
git push -u origin main

echo.
echo Done. If push succeeded, go to share.streamlit.io to deploy.
pause
