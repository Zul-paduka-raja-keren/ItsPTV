# =====================================================
# ItsPTV - LIHAT LOGS channel
# =====================================================

param(
    [string]$Channel = "news",
    [int]$Lines = 50,
    [switch]$Follow  # -Follow untuk live tail
)

$logFile = "C:\itsptv\$Channel\$Channel.log"

Write-Host ""
Write-Host "======================================" -ForegroundColor Cyan
Write-Host "  ItsPTV - Logs: $Channel" -ForegroundColor Cyan
Write-Host "======================================" -ForegroundColor Cyan
Write-Host ""

if (-not (Test-Path $logFile)) {
    Write-Host "  Log file not found: $logFile" -ForegroundColor Red
    Write-Host "  Channel belum pernah start atau work-dir salah." -ForegroundColor Yellow
    exit
}

if ($Follow) {
    Write-Host "  Live tail mode - Press Ctrl+C to stop" -ForegroundColor Yellow
    Write-Host ""
    Get-Content $logFile -Tail $Lines -Wait
} else {
    Write-Host "  Last $Lines lines:" -ForegroundColor Yellow
    Write-Host ""
    Get-Content $logFile -Tail $Lines
}
