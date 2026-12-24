# Car Engine Reel Kit - installs the free tools with winget (Windows 10/11).
# Run in PowerShell:   powershell -ExecutionPolicy Bypass -File install\install_tools.ps1
$ErrorActionPreference = "Continue"
$kit = Split-Path -Parent $PSScriptRoot

function Need($id, $name) {
    Write-Host "`n== $name ==" -ForegroundColor Cyan
    $have = winget list --id $id -e --accept-source-agreements 2>$null | Select-String $id
    if ($have) { Write-Host "already installed" -ForegroundColor Green; return }
    winget install --id $id -e --silent --accept-package-agreements --accept-source-agreements
}

if (-not (Get-Command winget -EA SilentlyContinue)) {
    Write-Host "winget is missing. Install 'App Installer' from the Microsoft Store, then run this again." -ForegroundColor Red; exit 1
}
Need "Python.Python.3.12" "Python 3.12"
Need "Git.Git" "Git for Windows (gives Claude Code its bash shell)"
Need "Gyan.FFmpeg" "FFmpeg (video + audio)"
Need "BlenderFoundation.Blender" "Blender (3D render engine)"

if (-not (Test-Path "$env:ProgramFiles\Google\Chrome\Application\chrome.exe") -and -not (Test-Path "${env:ProgramFiles(x86)}\Microsoft\Edge\Application\msedge.exe")) { Need "Google.Chrome" "Google Chrome (draws the little mechanic)" }

Write-Host "`n== Python packages ==" -ForegroundColor Cyan
$py = (Get-Command python -EA SilentlyContinue).Source
if (-not $py) { $py = Join-Path $env:LOCALAPPDATA "Programs\Python\Python312\python.exe" }
if (Test-Path $py) { & $py -m pip install --upgrade pillow numpy faster-whisper }
else { Write-Host "Python was just installed: close this window, open a NEW terminal and run:  python -m pip install pillow numpy faster-whisper" -ForegroundColor Yellow }

Write-Host "`nDone. Open a NEW terminal (so the new tools are on PATH), then run:  python install\check_setup.py" -ForegroundColor Green
