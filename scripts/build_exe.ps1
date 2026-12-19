$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path -Parent $PSScriptRoot
Set-Location $projectRoot

python -m pip install pyinstaller
python -m PyInstaller --noconfirm --clean --windowed --name "数智求职匹配工作台" --collect-submodules app app/main.py

Write-Host ""
Write-Host "打包完成：$projectRoot\dist\数智求职匹配工作台\数智求职匹配工作台.exe" -ForegroundColor Green
