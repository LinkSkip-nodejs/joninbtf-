# Build helper for Windows (PowerShell)
# Run from the project directory: .\build-exe.ps1

$proj = Split-Path -Parent $MyInvocation.MyCommand.Path
Push-Location $proj

Write-Host "Installing/upgrading pyinstaller (if needed)..."
pip install --upgrade pyinstaller

Write-Host "Running PyInstaller to create one-file exe..."
# On Windows, --add-data uses the format "source;dest"
pyinstaller --onefile --noconsole --name "HelloBig" --add-data "config.json;." --add-data "utterly_pointless.html;." main.py

Write-Host "Build finished. Exe will be in: dist\HelloBig.exe"
Pop-Location
