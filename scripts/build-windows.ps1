param([string]$OutputRoot = "build-output")
$ErrorActionPreference = "Stop"
$Root = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
Set-Location $Root
$Python = Join-Path $Root ".venv/Scripts/python.exe"
if (-not (Test-Path $Python)) { throw "Project virtual environment required" }
& $Python -m PyInstaller --version
if ($LASTEXITCODE -ne 0) { throw "Install the packaging extra in your build environment first." }
$Stamp = Get-Date -Format "yyyyMMdd-HHmmss"
$Destination = Join-Path $OutputRoot $Stamp
New-Item -ItemType Directory -Path $Destination -ErrorAction Stop | Out-Null
& $Python -m PyInstaller --noconfirm --onedir --windowed --name JARVIS --paths $Root --distpath "$Destination/dist" --workpath "$Destination/work-desktop" --specpath $Destination --add-data "${Root}/apps/desktop/assets:apps/desktop/assets" --add-data "${Root}/apps/desktop/speech_input.ps1:apps/desktop" scripts/desktop_entry.py
if ($LASTEXITCODE -ne 0) { throw "Desktop build failed" }
& $Python -m PyInstaller --noconfirm --onedir --name JARVIS-Agent --paths $Root --distpath "$Destination/dist" --workpath "$Destination/work-agent" --specpath $Destination scripts/agent_entry.py
if ($LASTEXITCODE -ne 0) { throw "Agent build failed" }
Write-Output "Build output: $Destination"
