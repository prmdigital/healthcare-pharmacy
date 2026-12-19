@echo off
REM Builds the Healthcare Pharmacy website and opens it in your browser.
REM Double-click this file. Close this window to stop the site.
cd /d "%~dp0"
python build.py
if errorlevel 1 (
  echo.
  echo Build failed. Is Python installed? https://www.python.org/downloads/
  pause
  exit /b 1
)
echo.
echo Healthcare Pharmacy is running at http://127.0.0.1:8080
echo Close this window to stop it.
start "" http://127.0.0.1:8080/index.html
python -m http.server 8080 --bind 127.0.0.1 --directory dist
