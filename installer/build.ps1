# Baut Lumen als Programmordner (PyInstaller) und daraus Lumen-Setup.exe (Inno Setup).
# Aufruf aus dem Lumen-Ordner:  powershell -ExecutionPolicy Bypass -File installer\build.ps1 [-Python <pfad>]
param(
    [string]$Python = "python",
    [switch]$NoInstaller
)
$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
Set-Location $Root

$Version = (& $Python -c "from version import VERSION; print(VERSION)").Trim()
Write-Host "== Lumen $Version wird gebaut =="

# ---- Windows-Dateiinfos (Rechtsklick > Eigenschaften > Details)
$parts = ($Version.Split(".") + @("0", "0", "0", "0"))[0..3] | ForEach-Object { [int]($_ -replace "\D", "") }
$tuple = ($parts -join ", ")
New-Item -ItemType Directory -Force build | Out-Null
@"
VSVersionInfo(
  ffi=FixedFileInfo(filevers=($tuple), prodvers=($tuple)),
  kids=[StringFileInfo([StringTable('040704B0', [
    StringStruct('CompanyName', 'Glegnar'),
    StringStruct('FileDescription', 'Lumen - Spiele-Launcher'),
    StringStruct('FileVersion', '$Version'),
    StringStruct('ProductName', 'Lumen'),
    StringStruct('ProductVersion', '$Version'),
    StringStruct('OriginalFilename', 'Lumen.exe')])]),
    VarFileInfo([VarStruct('Translation', [1031, 1200])])]
)
"@ | Set-Content -Encoding UTF8 build\version_info.txt

# ---- Programmordner bauen (onedir = startet deutlich schneller als eine einzelne EXE)
& $Python -m pip install --quiet --upgrade pyinstaller
& $Python -m PyInstaller --noconfirm --clean --windowed --onedir --name Lumen `
    --icon assets\lumen.ico `
    --add-data "ui;ui" --add-data "assets;assets" --add-data "plugins;plugins" --add-data "CHANGELOG.md;." `
    --hidden-import webview.platforms.edgechromium --hidden-import webview.platforms.winforms `
    --hidden-import clr --collect-submodules webview `
    --version-file build\version_info.txt `
    app.py
if ($LASTEXITCODE -ne 0) { throw "PyInstaller ist fehlgeschlagen" }
if ($NoInstaller) { Write-Host "Fertig: dist\Lumen\Lumen.exe"; exit 0 }

# ---- WebView2-Bootstrapper (nur ~2 MB, wird nur installiert, wenn WebView2 fehlt)
$wv2 = Join-Path $PSScriptRoot "MicrosoftEdgeWebview2Setup.exe"
if (-not (Test-Path $wv2)) {
    try { Invoke-WebRequest "https://go.microsoft.com/fwlink/p/?LinkId=2124703" -OutFile $wv2 -UseBasicParsing }
    catch { Write-Warning "WebView2-Bootstrapper nicht geladen - Installer wird ohne gebaut." }
}

# ---- Inno Setup suchen (bei Bedarf installieren)
$iscc = @(
    (Get-Command iscc.exe -ErrorAction SilentlyContinue | Select-Object -ExpandProperty Source),
    "${env:ProgramFiles(x86)}\Inno Setup 6\ISCC.exe",
    "$env:ProgramFiles\Inno Setup 6\ISCC.exe",
    "$env:LOCALAPPDATA\Programs\Inno Setup 6\ISCC.exe"
) | Where-Object { $_ -and (Test-Path $_) } | Select-Object -First 1
if (-not $iscc) {
    Write-Host "Inno Setup fehlt - wird installiert ..."
    if (Get-Command choco -ErrorAction SilentlyContinue) { choco install innosetup -y --no-progress | Out-Null }
    else { winget install --id JRSoftware.InnoSetup -e --accept-source-agreements --accept-package-agreements | Out-Null }
    $iscc = @("${env:ProgramFiles(x86)}\Inno Setup 6\ISCC.exe", "$env:ProgramFiles\Inno Setup 6\ISCC.exe",
              "$env:LOCALAPPDATA\Programs\Inno Setup 6\ISCC.exe") | Where-Object { Test-Path $_ } | Select-Object -First 1
    if (-not $iscc) { throw "Inno Setup konnte nicht installiert werden: https://jrsoftware.org/isdl.php" }
}

& $iscc /Qp "/DAppVersion=$Version" installer\lumen.iss
if ($LASTEXITCODE -ne 0) { throw "Inno Setup ist fehlgeschlagen" }
Write-Host ""
Write-Host "Fertig: dist\Lumen-Setup.exe"
