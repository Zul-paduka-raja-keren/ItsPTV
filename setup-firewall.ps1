# =====================================================
# ItsPTV - SETUP FIREWALL (Run as Administrator!)
# =====================================================

# Cek admin
$isAdmin = ([Security.Principal.WindowsPrincipal] [Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
if (-not $isAdmin) {
    Write-Host ""
    Write-Host "  ERROR: Harus run as Administrator!" -ForegroundColor Red
    Write-Host "  Klik kanan PowerShell -> Run as Administrator" -ForegroundColor Yellow
    exit
}

Write-Host ""
Write-Host "======================================" -ForegroundColor Cyan
Write-Host "  ItsPTV - Firewall Setup" -ForegroundColor Cyan
Write-Host "======================================" -ForegroundColor Cyan
Write-Host ""

# Hapus rules lama kalau ada
Write-Host "  Removing old rules..." -ForegroundColor Gray
Remove-NetFirewallRule -DisplayName "ItsPTV*" -ErrorAction SilentlyContinue

# RTMP Ingest ports (OBS -> ItsPTV)
Write-Host "  Adding RTMP rules (TCP 1935-1940)..." -ForegroundColor Yellow
New-NetFirewallRule -DisplayName "ItsPTV RTMP Ingest" `
    -Direction Inbound -Protocol TCP `
    -LocalPort 1935-1940 -Action Allow | Out-Null

# Web Dashboard + HLS
Write-Host "  Adding Web/HLS rule (TCP 8080)..." -ForegroundColor Yellow
New-NetFirewallRule -DisplayName "ItsPTV Web Dashboard" `
    -Direction Inbound -Protocol TCP `
    -LocalPort 8080 -Action Allow | Out-Null

# SRT
Write-Host "  Adding SRT rule (UDP 9000-9010)..." -ForegroundColor Yellow
New-NetFirewallRule -DisplayName "ItsPTV SRT" `
    -Direction Inbound -Protocol UDP `
    -LocalPort 9000-9010 -Action Allow | Out-Null

# UDP Multicast LAN
Write-Host "  Adding UDP Multicast rule (UDP 5000-5010)..." -ForegroundColor Yellow
New-NetFirewallRule -DisplayName "ItsPTV UDP Multicast" `
    -Direction Inbound -Protocol UDP `
    -LocalPort 5000-5010 -Action Allow | Out-Null

Write-Host ""
Write-Host "  Firewall rules added:" -ForegroundColor Green
Get-NetFirewallRule -DisplayName "ItsPTV*" | Format-Table DisplayName, Direction, Protocol, Enabled -AutoSize

$ip = (Get-NetIPAddress -AddressFamily IPv4 | Where-Object { $_.InterfaceAlias -notlike "*Loopback*" -and $_.InterfaceAlias -notlike "*Bluetooth*" } | Select-Object -First 1).IPAddress
Write-Host ""
Write-Host "  Done! Devices di WiFi sekarang bisa akses:" -ForegroundColor Green
Write-Host "  http://${ip}:8080" -ForegroundColor Cyan
Write-Host ""
