# =====================================================
# ItsPTV - STOP semua proses
# =====================================================

Write-Host ""
Write-Host "======================================" -ForegroundColor Red
Write-Host "  ItsPTV - Stopping System" -ForegroundColor Red
Write-Host "======================================" -ForegroundColor Red
Write-Host ""

Set-Location C:\Users\family\itsptv

# Stop semua FFmpeg
$ffmpegProcs = Get-Process ffmpeg -ErrorAction SilentlyContinue
if ($ffmpegProcs) {
    Write-Host "  Stopping $($ffmpegProcs.Count) FFmpeg process(es)..." -ForegroundColor Yellow
    $ffmpegProcs | Stop-Process -Force
    Write-Host "  FFmpeg stopped." -ForegroundColor Green
} else {
    Write-Host "  No FFmpeg processes running." -ForegroundColor Gray
}

# Stop Python/Uvicorn (web dashboard)
$pythonProcs = Get-Process python -ErrorAction SilentlyContinue
if ($pythonProcs) {
    Write-Host "  Stopping Python/Web Dashboard..." -ForegroundColor Yellow
    $pythonProcs | Stop-Process -Force
    Write-Host "  Web Dashboard stopped." -ForegroundColor Green
} else {
    Write-Host "  No Python processes running." -ForegroundColor Gray
}

Start-Sleep -Seconds 2

# Verifikasi
$remaining = Get-Process ffmpeg -ErrorAction SilentlyContinue
if ($remaining) {
    Write-Host "  WARNING: Some FFmpeg processes still running!" -ForegroundColor Red
} else {
    Write-Host ""
    Write-Host "  All ItsPTV processes stopped." -ForegroundColor Green
}

Write-Host ""
