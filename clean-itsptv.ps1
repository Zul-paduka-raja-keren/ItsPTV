# =====================================================
# ItsPTV - CLEAN semua output & reset
# =====================================================

param(
    [switch]$All,      # Clean semua channel
    [string]$Channel   # Clean channel tertentu
)

Write-Host ""
Write-Host "======================================" -ForegroundColor Yellow
Write-Host "  ItsPTV - Clean & Reset" -ForegroundColor Yellow
Write-Host "======================================" -ForegroundColor Yellow
Write-Host ""

# Stop dulu
Write-Host "  Stopping all processes..." -ForegroundColor Yellow
Get-Process ffmpeg -ErrorAction SilentlyContinue | Stop-Process -Force -ErrorAction SilentlyContinue
Start-Sleep -Seconds 2

if ($Channel) {
    # Clean specific channel
    Write-Host "  Cleaning channel: $Channel" -ForegroundColor Yellow
    Remove-Item -Recurse -Force "C:\itsptv\$Channel\" -ErrorAction SilentlyContinue
    Write-Host "  Done." -ForegroundColor Green
} elseif ($All) {
    # Clean everything
    Write-Host "  Cleaning ALL channel data..." -ForegroundColor Red
    $confirm = Read-Host "  Are you sure? (y/n)"
    if ($confirm -eq 'y') {
        Remove-Item -Recurse -Force "C:\itsptv\news\" -ErrorAction SilentlyContinue
        Remove-Item -Recurse -Force "C:\itsptv\sports\" -ErrorAction SilentlyContinue
        Remove-Item -Recurse -Force "C:\itsptv\events\" -ErrorAction SilentlyContinue
        Remove-Item -Force "C:\itsptv\master.m3u" -ErrorAction SilentlyContinue
        Remove-Item -Force "C:\itsptv\epg.xml" -ErrorAction SilentlyContinue
        Write-Host "  All data cleaned." -ForegroundColor Green
    }
} else {
    # Default: only clean HLS segments (keep logs)
    Write-Host "  Cleaning HLS segments only (keeping logs)..." -ForegroundColor Yellow
    Remove-Item -Recurse -Force "C:\itsptv\news\hls\" -ErrorAction SilentlyContinue
    Remove-Item -Recurse -Force "C:\itsptv\sports\hls\" -ErrorAction SilentlyContinue
    Remove-Item -Recurse -Force "C:\itsptv\events\hls\" -ErrorAction SilentlyContinue
    Remove-Item -Force "C:\itsptv\master.m3u" -ErrorAction SilentlyContinue
    Write-Host "  HLS segments cleaned." -ForegroundColor Green
}

Write-Host ""
Write-Host "  Run .\start-itsptv.ps1 to start fresh." -ForegroundColor Cyan
Write-Host ""
