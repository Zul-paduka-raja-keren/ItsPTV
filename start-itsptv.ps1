# =====================================================
# ItsPTV - Complete PowerShell Command Reference
# Taruh file ini di C:\Users\family\itsptv\
# =====================================================

# ─────────────────────────────────────────────────────
# 1. START SYSTEM LENGKAP (Engine + Web Dashboard)
# ─────────────────────────────────────────────────────

# start-itsptv.ps1
# Jalankan SEMUA komponen sekaligus

Set-Location C:\Users\family\itsptv

# Kill proses lama
Get-Process ffmpeg -ErrorAction SilentlyContinue | Stop-Process -Force
Start-Sleep -Seconds 2

# Bersihin folder HLS lama (opsional, biar ga replay)
Remove-Item -Recurse -Force C:\itsptv\news\hls\ -ErrorAction SilentlyContinue
Remove-Item -Recurse -Force C:\itsptv\sports\hls\ -ErrorAction SilentlyContinue
Remove-Item -Recurse -Force C:\itsptv\events\hls\ -ErrorAction SilentlyContinue

Write-Host ""
Write-Host "======================================" -ForegroundColor Cyan
Write-Host "  ItsPTV - Starting System" -ForegroundColor Cyan
Write-Host "======================================" -ForegroundColor Cyan

# Start Engine di terminal baru
Write-Host "[1/2] Starting Engine..." -ForegroundColor Yellow
Start-Process powershell -ArgumentList "-NoExit", "-Command", "Set-Location C:\Users\family\itsptv; Write-Host 'ENGINE RUNNING' -ForegroundColor Green; python cli\main.py start --config C:\itsptv\config.yaml --work-dir C:\itsptv"

Start-Sleep -Seconds 4

# Start Web Dashboard di terminal baru
Write-Host "[2/2] Starting Web Dashboard..." -ForegroundColor Yellow
Start-Process powershell -ArgumentList "-NoExit", "-Command", "Set-Location C:\Users\family\itsptv; Write-Host 'WEB DASHBOARD RUNNING' -ForegroundColor Green; python web\app.py"

Start-Sleep -Seconds 3

# Cari IP
$ip = (Get-NetIPAddress -AddressFamily IPv4 | Where-Object { $_.InterfaceAlias -notlike "*Loopback*" -and $_.InterfaceAlias -notlike "*Bluetooth*" } | Select-Object -First 1).IPAddress

Write-Host ""
Write-Host "======================================" -ForegroundColor Green
Write-Host "  ItsPTV Started!" -ForegroundColor Green
Write-Host "======================================" -ForegroundColor Green
Write-Host ""
Write-Host "  Dashboard    : http://localhost:8080" -ForegroundColor Cyan
Write-Host "  LAN Access   : http://${ip}:8080" -ForegroundColor Cyan
Write-Host ""
Write-Host "  RTMP Ingest  :" -ForegroundColor Yellow
Write-Host "    news   -> rtmp://127.0.0.1:1935/live/news" -ForegroundColor White
Write-Host "    sports -> rtmp://127.0.0.1:1936/live/sports" -ForegroundColor White
Write-Host "    events -> rtmp://127.0.0.1:1937/live/events" -ForegroundColor White
Write-Host ""
Write-Host "  HLS Playback :" -ForegroundColor Yellow
Write-Host "    http://${ip}:8080/hls/news/playlist.m3u8" -ForegroundColor White
Write-Host "    http://${ip}:8080/hls/sports/playlist.m3u8" -ForegroundColor White
Write-Host "    http://${ip}:8080/hls/events/playlist.m3u8" -ForegroundColor White
Write-Host ""
Write-Host "  Master M3U   : http://${ip}:8080/master.m3u" -ForegroundColor Yellow
Write-Host ""

# Buka browser
Start-Process "http://localhost:8080"
