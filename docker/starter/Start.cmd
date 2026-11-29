@echo off
setlocal
cd /d "%~dp0\..\.."
docker info >nul 2>&1
if errorlevel 1 (
  echo Bitte Docker Desktop installieren/starten und erneut versuchen.
  pause
  exit /b 1
)
docker compose -f docker/starter/compose.yaml up --build -d --wait
if errorlevel 1 (
  echo Start fehlgeschlagen. Siehe docker compose -f docker/starter/compose.yaml logs
  pause
  exit /b 1
)
echo Siveron: http://127.0.0.1:5555
pause
