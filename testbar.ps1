# testbar.ps1
# ItsPTV Test Pattern - Quick launcher
# Usage: .\testbar.ps1 [channel] [port] [resolution]
# Example: .\testbar.ps1 news 1935 1920x1080

param(
    [string]$Channel = "news",
    [int]$Port = 1935,
    [string]$Resolution = "1920x1080",
    [int]$Fps = 30,
    [string]$Bitrate = "2500k",
    [string]$Output = "rtmp",
    [int]$SrtPort = 9000
)

Write-Host ""
Write-Host "  ItsPTV Test Pattern" -ForegroundColor Cyan
Write-Host "  ==================" -ForegroundColor Cyan
Write-Host "  Channel : $($Channel.ToUpper())" -ForegroundColor White
Write-Host "  Port    : $Port" -ForegroundColor White
Write-Host "  Res     : $Resolution @ ${Fps}fps" -ForegroundColor White
Write-Host ""
Write-Host "  Make sure ItsPTV engine is running first!" -ForegroundColor Yellow
Write-Host "  Press Ctrl+C to stop" -ForegroundColor Yellow
Write-Host ""

Set-Location $PSScriptRoot

python testbar.py `
    --channel $Channel `
    --port $Port `
    --resolution $Resolution `
    --fps $Fps `
    --bitrate $Bitrate `
    --output $Output `
    --srt-port $SrtPort
