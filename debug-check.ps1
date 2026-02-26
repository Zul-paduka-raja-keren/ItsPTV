# debug-check.ps1
Write-Host "=== ItsPTV System Check ===" -ForegroundColor Cyan

Write-Host "`n1. ItsPTV Status:" -ForegroundColor Yellow
python cli\main.py status --config C:\itsptv\config.yaml --work-dir C:\itsptv

Write-Host "`n2. FFmpeg Processes:" -ForegroundColor Yellow
$procs = Get-Process ffmpeg -ErrorAction SilentlyContinue
if ($procs) {
    $procs | Format-Table Id, ProcessName, CPU, WorkingSet -AutoSize
} else {
    Write-Host "No FFmpeg processes running" -ForegroundColor Red
}

Write-Host "`n3. Port 1935 Status:" -ForegroundColor Yellow
netstat -ano | Select-String ":1935"

Write-Host "`n4. Output Files:" -ForegroundColor Yellow
if (Test-Path "C:\itsptv\news\hls\playlist.m3u8") {
    Write-Host "✓ HLS playlist exists" -ForegroundColor Green
    dir C:\itsptv\news\hls\
} else {
    Write-Host "❌ HLS playlist not found" -ForegroundColor Red
}

Write-Host "`n5. Master Playlist:" -ForegroundColor Yellow
if (Test-Path "C:\itsptv\master.m3u") {
    Write-Host "✓ Master playlist exists" -ForegroundColor Green
    Get-Content C:\itsptv\master.m3u
} else {
    Write-Host "❌ Master playlist not found" -ForegroundColor Red
}

Write-Host "`n6. Logs (if exist):" -ForegroundColor Yellow
if (Test-Path "C:\itsptv\news\news.log") {
    Write-Host "Last 20 lines:" -ForegroundColor Cyan
    Get-Content C:\itsptv\news\news.log -Tail 20
} else {
    Write-Host "No log file yet" -ForegroundColor Yellow
}