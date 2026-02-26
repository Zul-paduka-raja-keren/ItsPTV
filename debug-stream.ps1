# debug-stream.ps1
Write-Host "=== ItsPTV Debug Stream ===" -ForegroundColor Cyan

Write-Host "`n[1/3] Checking if ItsPTV is running..." -ForegroundColor Yellow
$ffmpegProcs = Get-Process ffmpeg -ErrorAction SilentlyContinue
if ($ffmpegProcs.Count -eq 0) {
    Write-Host "ERROR: ItsPTV engine is NOT running!" -ForegroundColor Red
    Write-Host "Run debug-start.ps1 first!" -ForegroundColor Yellow
    exit
}
Write-Host "OK: Found FFmpeg process" -ForegroundColor Green

Write-Host "`n[2/3] Checking port 1935..." -ForegroundColor Yellow
$port = netstat -ano | Select-String ":1935"
if ($port) {
    Write-Host "OK: Port 1935 is listening" -ForegroundColor Green
}

Write-Host "`n[3/3] Starting test stream..." -ForegroundColor Yellow
Write-Host "This will stream a test pattern to channel news" -ForegroundColor Cyan
Write-Host "Press Ctrl+C to stop" -ForegroundColor Cyan
Write-Host ""

Start-Sleep -Seconds 2

ffmpeg -re -f lavfi -i testsrc=size=640x480:rate=25 -f lavfi -i sine=frequency=1000 -c:v libx264 -preset veryfast -b:v 1000k -c:a aac -b:a 64k -f flv rtmp://localhost:1935/live/news