@echo off
cd /d "%~dp0"
title Lumen - Fehlersuche
echo Startet Lumen mit sichtbarem Fenster, damit Fehlermeldungen zu sehen sind.
echo.
if not exist ".venv\Scripts\python.exe" (
  echo Lumen ist noch nicht eingerichtet. Bitte zuerst Lumen_starten.bat ausfuehren.
  pause
  exit /b 1
)
set LUMEN_DEBUG=1
".venv\Scripts\python.exe" app.py
echo.
echo ---- Lumen wurde beendet. Wenn oben ein Fehler steht: Screenshot an Claude schicken. ----
pause
