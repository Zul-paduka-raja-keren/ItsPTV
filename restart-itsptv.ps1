# =====================================================
# ItsPTV - RESTART semua channel
# =====================================================

param(
    [string]$Channel = ""  # Kosong = restart semua
)

Write-Host ""
Write-Host "======================================" -ForegroundColor Yellow
Write-Host "  ItsPTV - Restarting" -ForegroundColor Yellow
Write-Host "======================================" -ForegroundColor Yellow
Write-Host ""

Set-Location C:\Users\family\itsptv

# Kill FFmpeg
Write-Host "  Stopping FFmpeg processes..." -ForegroundColor Yellow
Get-Process ffmpeg -ErrorAction SilentlyContinue | Stop-Process -Force
Start-Sleep -Seconds 2

# Clean HLS segments biar ga replay
if ($Channel -eq "") {
    Write-Host "  Cleaning all HLS segments..." -ForegroundColor Yellow
    Remove-Item -Recurse -Force C:\itsptv\news\hls\ -ErrorAction SilentlyContinue
    Remove-Item -Recurse -Force C:\itsptv\sports\hls\ -ErrorAction SilentlyContinue
    Remove-Item -Recurse -Force C:\itsptv\events\hls\ -ErrorAction SilentlyContinue
} else {
    Write-Host "  Cleaning HLS segments for $Channel..." -ForegroundColor Yellow
    Remove-Item -Recurse -Force "C:\itsptv\$Channel\hls\" -ErrorAction SilentlyContinue
}

Start-Sleep -Seconds 1

# Start Engine ulang
Write-Host "  Restarting engine..." -ForegroundColor Yellow
Start-Process powershell -ArgumentList "-NoExit", "-Command", "Set-Location C:\Users\family\itsptv; Write-Host 'ENGINE RUNNING' -ForegroundColor Green; python cli\main.py start --config C:\itsptv\config.yaml --work-dir C:\itsptv"

Start-Sleep -Seconds 3

Write-Host ""
Write-Host "  Engine restarted!" -ForegroundColor Green
Write-Host "  Now connect OBS to start streaming." -ForegroundColor Cyan
Write-Host ""

# Show status
python cli\main.py status --config C:\itsptv\config.yaml --work-dir C:\itsptv
