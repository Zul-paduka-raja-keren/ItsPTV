# debug-start.ps1
Write-Host "=== ItsPTV Debug Start ===" -ForegroundColor Cyan
Set-Location C:\Users\family\itsptv

# Clean old processes
Write-Host "`n[1/5] Cleaning old FFmpeg processes..." -ForegroundColor Yellow
Get-Process ffmpeg -ErrorAction SilentlyContinue | Stop-Process -Force -ErrorAction SilentlyContinue
Start-Sleep -Seconds 2

# Clean old directories
Write-Host "[2/5] Cleaning work directory..." -ForegroundColor Yellow
if (Test-Path "C:\itsptv\news") {
    Remove-Item -Recurse -Force "C:\itsptv\news" -ErrorAction SilentlyContinue
}

# Start ItsPTV
Write-Host "[3/5] Starting ItsPTV Engine..." -ForegroundColor Yellow
python cli\main.py start --config C:\itsptv\config.yaml --work-dir C:\itsptv

Start-Sleep -Seconds 3

# Check status
Write-Host "[4/5] Checking status..." -ForegroundColor Yellow
python cli\main.py status --config C:\itsptv\config.yaml --work-dir C:\itsptv

# Check FFmpeg process
Write-Host "[5/5] Checking FFmpeg processes..." -ForegroundColor Yellow
Get-Process ffmpeg -ErrorAction SilentlyContinue | Format-Table Id, ProcessName, CPU

Write-Host "`n=== Engine Started ===" -ForegroundColor Green
Write-Host "Keep this terminal open!" -ForegroundColor Yellow
Write-Host "Next: Run debug-stream.ps1 in another terminal" -ForegroundColor Cyan