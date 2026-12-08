$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
$python = if (Get-Command py -ErrorAction SilentlyContinue) { 'py' } elseif (Get-Command python -ErrorAction SilentlyContinue) { 'python' } else { throw 'Python 3 is required.' }
Write-Host '[Armada] Installing/updating PyInstaller for this user...' -ForegroundColor Cyan
if ($python -eq 'py') { & py -3 -m pip install --user --upgrade pyinstaller } else { & python -m pip install --user --upgrade pyinstaller }
if ($python -eq 'py') { & py -3 -m PyInstaller --noconsole --onefile --name Armada armada_dashboard.py } else { & python -m PyInstaller --noconsole --onefile --name Armada armada_dashboard.py }
Write-Host '[Armada] Native executable created at dist\Armada.exe' -ForegroundColor Green
Write-Host 'Copy the executable beside the Python modules and rules, or use install_windows.ps1 for the managed installation.' -ForegroundColor Yellow
