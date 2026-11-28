@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\lumen_ok.txt" (
  echo Bitte zuerst einmal Lumen_starten.bat erfolgreich ausfuehren.
  pause
  exit /b 1
)
".venv\Scripts\python.exe" -m pip install pyinstaller -q
".venv\Scripts\pyinstaller.exe" --noconfirm --clean --windowed --onefile --name Lumen --add-data "ui;ui" app.py
echo.
echo Fertig! Deine Lumen.exe liegt im Ordner "dist".
pause
