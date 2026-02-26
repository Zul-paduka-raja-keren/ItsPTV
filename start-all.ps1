# start-all.ps1
Write-Host "Starting ItsPTV Complete System..." -ForegroundColor Cyan
Set-Location C:\Users\family\itsptv

# Check config
if (!(Test-Path "C:\itsptv\config.yaml")) {
    Write-Host "Creating config..." -ForegroundColor Yellow
    python cli\main.py init --config C:\itsptv\config.yaml
}

Write-Host "Starting ItsPTV Engine..." -ForegroundColor Yellow
Start-Process powershell -ArgumentList "-NoExit", "-Command", "Set-Location C:\Users\family\itsptv; python cli\main.py start --config C:\itsptv\config.yaml --work-dir C:\itsptv"

Write-Host "Waiting 5 seconds..." -ForegroundColor Gray
Start-Sleep -Seconds 5

Write-Host "Starting Web Dashboard..." -ForegroundColor Yellow
Start-Process powershell -ArgumentList "-NoExit", "-Command", "Set-Location C:\Users\family\itsptv; python web\app.py"

Start-Sleep -Seconds 3

Write-Host ""
Write-Host "=" -NoNewline
for ($i=0; $i -lt 50; $i++) { Write-Host "=" -NoNewline }
Write-Host ""
Write-Host "✓ ItsPTV Started Successfully!" -ForegroundColor Green
Write-Host "=" -NoNewline
for ($i=0; $i -lt 50; $i++) { Write-Host "=" -NoNewline }
Write-Host ""
Write-Host ""
Write-Host "Dashboard: " -NoNewline -ForegroundColor Cyan
Write-Host "http://localhost:8080" -ForegroundColor Yellow
Write-Host ""
Write-Host "Your LAN IP addresses:" -ForegroundColor Cyan
ipconfig | Select-String "IPv4"
Write-Host ""
Write-Host "Access from other devices: " -NoNewline -ForegroundColor Cyan
Write-Host "http://YOUR_IP:8080" -ForegroundColor Yellow
Write-Host ""

# Open browser
$url = "http://localhost:8080"
Start-Process $url