# =====================================================
# ItsPTV - STATUS semua komponen
# =====================================================

Write-Host ""
Write-Host "======================================" -ForegroundColor Cyan
Write-Host "  ItsPTV - System Status" -ForegroundColor Cyan
Write-Host "======================================" -ForegroundColor Cyan
Write-Host ""

Set-Location C:\Users\family\itsptv

# 1. Channel Status
Write-Host "  [CHANNELS]" -ForegroundColor Yellow
python cli\main.py status --config C:\itsptv\config.yaml --work-dir C:\itsptv
Write-Host ""

# 2. FFmpeg Processes
Write-Host "  [FFMPEG PROCESSES]" -ForegroundColor Yellow
$procs = Get-Process ffmpeg -ErrorAction SilentlyContinue
if ($procs) {
    $procs | Format-Table Id, ProcessName, CPU, @{N='Memory(MB)';E={[math]::Round($_.WorkingSet/1MB,1)}} -AutoSize
} else {
    Write-Host "  No FFmpeg processes running." -ForegroundColor Red
}

# 3. Ports
Write-Host "  [PORTS]" -ForegroundColor Yellow
$ports = @(1935, 1936, 1937, 8080, 9000)
foreach ($port in $ports) {
    $result = netstat -ano | Select-String ":$port "
    if ($result) {
        Write-Host "  Port $port : LISTENING ✓" -ForegroundColor Green
    } else {
        Write-Host "  Port $port : closed" -ForegroundColor Gray
    }
}
Write-Host ""

# 4. HLS Output Files
Write-Host "  [HLS OUTPUT]" -ForegroundColor Yellow
$channels = @("news", "sports", "events")
foreach ($ch in $channels) {
    $playlist = "C:\itsptv\$ch\hls\playlist.m3u8"
    if (Test-Path $playlist) {
        $segments = (Get-ChildItem "C:\itsptv\$ch\hls\" -Filter "*.ts" -ErrorAction SilentlyContinue).Count
        Write-Host "  $ch : playlist.m3u8 exists ($segments segments)" -ForegroundColor Green
    } else {
        Write-Host "  $ch : no HLS output yet" -ForegroundColor Gray
    }
}
Write-Host ""

# 5. Web Dashboard
Write-Host "  [WEB DASHBOARD]" -ForegroundColor Yellow
try {
    $response = Invoke-WebRequest -Uri "http://localhost:8080" -TimeoutSec 2 -ErrorAction Stop
    Write-Host "  http://localhost:8080 : ONLINE ✓" -ForegroundColor Green
} catch {
    Write-Host "  http://localhost:8080 : OFFLINE" -ForegroundColor Red
}

# 6. Network Info
Write-Host ""
Write-Host "  [NETWORK]" -ForegroundColor Yellow
$ip = (Get-NetIPAddress -AddressFamily IPv4 | Where-Object { $_.InterfaceAlias -notlike "*Loopback*" -and $_.InterfaceAlias -notlike "*Bluetooth*" } | Select-Object -First 1).IPAddress
Write-Host "  Local IP : $ip" -ForegroundColor White
Write-Host "  Dashboard: http://${ip}:8080" -ForegroundColor White
Write-Host "  Master M3U: http://${ip}:8080/master.m3u" -ForegroundColor White
Write-Host ""
