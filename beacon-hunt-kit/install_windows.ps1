[CmdletBinding()]
param([switch]$NoShortcut, [switch]$NoPythonInstall)
$ErrorActionPreference='Stop'
$AppName='Armada Beacon Hunt'
$Source=Split-Path -Parent $MyInvocation.MyCommand.Path
$InstallDir=Join-Path $env:LOCALAPPDATA 'Armada\BeaconHunt'
$StartDir=Join-Path $env:APPDATA 'Microsoft\Windows\Start Menu\Programs\Armada'
$DesktopShortcut=Join-Path ([Environment]::GetFolderPath('Desktop')) 'Armada Beacon Hunt.lnk'
function Say($m){ Write-Host "[$AppName] $m" -ForegroundColor Cyan }
function Find-Python { if(Get-Command py -ErrorAction SilentlyContinue){ return 'py' }; if(Get-Command python -ErrorAction SilentlyContinue){ return 'python' }; return $null }
$Python=Find-Python
if(-not $Python -and -not $NoPythonInstall -and (Get-Command winget -ErrorAction SilentlyContinue)) {
  Say 'Python 3 was not found. Installing Python from the Microsoft Store source...'
  winget install --id Python.Python.3.12 --exact --source winget --accept-source-agreements --accept-package-agreements
  $Python=Find-Python
}
if(-not $Python){ throw 'Python 3 is required. Install it from https://www.python.org/downloads/windows/ and run this installer again.' }
& $Python -c 'import tkinter' 2>$null
if($LASTEXITCODE -ne 0){ throw 'Python Tkinter is unavailable. Reinstall Python from python.org with the standard Tcl/Tk option enabled.' }
Say "Installing to $InstallDir"
New-Item -ItemType Directory -Force -Path $InstallDir | Out-Null
Copy-Item (Join-Path $Source '*.py') $InstallDir -Force
Copy-Item (Join-Path $Source '*.md') $InstallDir -Force -ErrorAction SilentlyContinue
if(Test-Path (Join-Path $Source 'rules')){ Copy-Item (Join-Path $Source 'rules') $InstallDir -Recurse -Force }
Remove-Item (Join-Path $InstallDir '__pycache__') -Recurse -Force -ErrorAction SilentlyContinue
$Launcher=Join-Path $InstallDir 'launch_gui.bat'
@("@echo off", "cd /d `"$InstallDir`"", "if exist `"$env:LOCALAPPDATA\Programs\Python\Python312\pythonw.exe`" (", "  `"$env:LOCALAPPDATA\Programs\Python\Python312\pythonw.exe`" armada_dashboard.py", ") else (", "  $Python armada_dashboard.py", ")") | Set-Content $Launcher -Encoding ASCII
if(-not $NoShortcut){
  New-Item -ItemType Directory -Force -Path $StartDir | Out-Null
  $shell=New-Object -ComObject WScript.Shell
  foreach($linkPath in @($DesktopShortcut,(Join-Path $StartDir 'Armada Beacon Hunt.lnk'))){
    $link=$shell.CreateShortcut($linkPath); $link.TargetPath=$Launcher; $link.WorkingDirectory=$InstallDir; $link.Description='Read-only evidence parser and code review GUI'; $link.Save()
  }
}
Say 'Installation complete.'
Write-Host "Launch: $Launcher" -ForegroundColor Green
if(-not $NoShortcut){ Write-Host 'Shortcuts created on the Desktop and Start Menu.' -ForegroundColor Green }
Write-Host 'The application reads files without executing them and writes reports only to the folder you choose.' -ForegroundColor Yellow
