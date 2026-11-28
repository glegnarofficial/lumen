@echo off
setlocal EnableDelayedExpansion
cd /d "%~dp0"
title Lumen
set "LOG=%~dp0einrichtung_log.txt"

rem ---- Schon eingerichtet? Dann direkt starten
if exist ".venv\lumen_ok.txt" (
  start "" ".venv\Scripts\pythonw.exe" app.py
  exit /b 0
)

echo.
echo  Lumen wird eingerichtet ... (das dauert beim ersten Mal etwas)
echo.
echo Lumen Einrichtung %date% %time% > "%LOG%"

rem ---- Passendes Python suchen (bevorzugt 3.12 / 3.13, die laufen sicher mit pywebview)
set "PY="
for %%V in (3.13 3.12 3.11 3.14) do (
  if not defined PY (
    py -%%V -c "import sys" >nul 2>nul && set "PY=py -%%V"
  )
)
if not defined PY (
  py -3 -c "import sys" >nul 2>nul && set "PY=py -3"
)
if not defined PY (
  python -c "import sys" >nul 2>nul && set "PY=python"
)
if not defined PY (
  echo  [FEHLER] Kein funktionierendes Python gefunden.
  echo.
  echo  Bitte Python 3.13 installieren: https://www.python.org/downloads/
  echo  Beim Installieren den Haken bei "Add python.exe to PATH" setzen.
  echo  Falls sich stattdessen der Microsoft Store oeffnet: Windows-Einstellungen
  echo  ^> Apps ^> Erweiterte App-Einstellungen ^> App-Ausfuehrungsaliase ^>
  echo  "python.exe" und "python3.exe" ausschalten.
  echo Kein Python gefunden >> "%LOG%"
  goto :ende
)

for /f "delims=" %%i in ('!PY! -c "import sys; print(sys.version.split()[0])"') do set "PYVER=%%i"
echo  Python gefunden: !PYVER!  (!PY!)
echo Python: !PYVER! via !PY! >> "%LOG%"

rem ---- Alte, kaputte Einrichtung entfernen
if exist ".venv" rmdir /s /q ".venv"

echo  Erstelle Umgebung ...
!PY! -m venv .venv >> "%LOG%" 2>&1
if errorlevel 1 (
  echo  [FEHLER] Konnte die Python-Umgebung nicht anlegen.
  goto :fehler
)

echo  Installiere pywebview ...
".venv\Scripts\python.exe" -m pip install --upgrade pip >> "%LOG%" 2>&1
".venv\Scripts\python.exe" -m pip install -r requirements.txt >> "%LOG%" 2>&1
if errorlevel 1 (
  echo  [FEHLER] pywebview konnte nicht installiert werden.
  echo.
  echo  Haeufigste Ursache: eine sehr neue Python-Version, fuer die es noch
  echo  keine fertigen Pakete gibt. Loesung: zusaetzlich Python 3.13 installieren
  echo  ^(https://www.python.org/downloads/^) und diese Datei nochmal starten.
  goto :fehler
)

".venv\Scripts\python.exe" -c "import webview" >> "%LOG%" 2>&1
if errorlevel 1 (
  echo  [FEHLER] pywebview ist installiert, laesst sich aber nicht laden.
  goto :fehler
)

echo ok > ".venv\lumen_ok.txt"
echo  Fertig! Lumen startet ...
echo Einrichtung erfolgreich >> "%LOG%"
start "" ".venv\Scripts\pythonw.exe" app.py
exit /b 0

:fehler
echo.
echo  ---- Letzte Zeilen aus einrichtung_log.txt ----
powershell -NoProfile -Command "Get-Content -Path '%LOG%' -Tail 15"
echo  -----------------------------------------------
echo.
echo  Schick mir einen Screenshot von diesem Fenster oder die Datei
echo  einrichtung_log.txt aus dem Lumen-Ordner.
:ende
echo.
pause
exit /b 1
