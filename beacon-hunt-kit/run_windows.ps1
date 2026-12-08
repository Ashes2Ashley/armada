$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
if (Get-Command py -ErrorAction SilentlyContinue) {
  & py -3 .\gui_parser.py
} elseif (Get-Command python -ErrorAction SilentlyContinue) {
  & python .\gui_parser.py
} else {
  Write-Host 'Python 3 was not found. Install it from https://www.python.org/downloads/windows/ and enable PATH.' -ForegroundColor Yellow
  Read-Host 'Press Enter to close'
}
