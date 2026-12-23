$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
python -m PyInstaller --clean --noconfirm --onefile --windowed --name Leaderboard leaderboard.py
if ($LASTEXITCODE) { throw 'Build failed' }
