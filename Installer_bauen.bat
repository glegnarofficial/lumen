@echo off
setlocal
cd /d "%~dp0"
title Lumen - Installer bauen
if not exist ".venv\lumen_ok.txt" (
  echo Bitte zuerst einmal Lumen_starten.bat erfolgreich ausfuehren.
  pause
  exit /b 1
)
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0installer\build.ps1" -Python "%~dp0.venv\Scripts\python.exe"
echo.
if errorlevel 1 (echo Da ist etwas schiefgegangen - siehe Meldungen oben.) else (echo Fertig! Im Ordner "dist" liegt Lumen-Setup.exe - die kannst du an jeden weitergeben.)
pause
