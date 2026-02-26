# =====================================================
# ItsPTV - INFO: OBS Settings & Playback URLs
# =====================================================

$ip = (Get-NetIPAddress -AddressFamily IPv4 | Where-Object { $_.InterfaceAlias -notlike "*Loopback*" -and $_.InterfaceAlias -notlike "*Bluetooth*" } | Select-Object -First 1).IPAddress

Write-Host ""
Write-Host "╔══════════════════════════════════════════════╗" -ForegroundColor Cyan
Write-Host "║          ItsPTV - Quick Reference            ║" -ForegroundColor Cyan
Write-Host "╚══════════════════════════════════════════════╝" -ForegroundColor Cyan
Write-Host ""

Write-Host "  ► OBS SETTINGS (Settings -> Stream)" -ForegroundColor Yellow
Write-Host "  ─────────────────────────────────────" -ForegroundColor DarkGray
Write-Host "  Service      : Custom..."
Write-Host "  Server       : rtmp://127.0.0.1:1935/live"
Write-Host "  Stream Key   : news"
Write-Host ""
Write-Host "  Output Mode  : Simple"
Write-Host "  Video Bitrate: 2500 Kbps"
Write-Host "  Keyframe Int : 2"
Write-Host "  Encoder      : Software (x264)"
Write-Host "  Audio Bitrate: 128"
Write-Host ""

Write-Host "  ► RTMP INGEST PORTS" -ForegroundColor Yellow
Write-Host "  ─────────────────────────────────────" -ForegroundColor DarkGray
Write-Host "  news   -> rtmp://127.0.0.1:1935/live/news"
Write-Host "  sports -> rtmp://127.0.0.1:1936/live/sports"
Write-Host "  events -> rtmp://127.0.0.1:1937/live/events"
Write-Host ""

Write-Host "  ► PLAYBACK URLS (LOCAL)" -ForegroundColor Yellow
Write-Host "  ─────────────────────────────────────" -ForegroundColor DarkGray
Write-Host "  Dashboard : http://localhost:8080"
Write-Host "  news      : http://localhost:8080/hls/news/playlist.m3u8"
Write-Host "  sports    : http://localhost:8080/hls/sports/playlist.m3u8"
Write-Host "  events    : http://localhost:8080/hls/events/playlist.m3u8"
Write-Host "  Master M3U: http://localhost:8080/master.m3u"
Write-Host ""

Write-Host "  ► PLAYBACK URLS (LAN - share ke HP/TV)" -ForegroundColor Yellow
Write-Host "  ─────────────────────────────────────" -ForegroundColor DarkGray
Write-Host "  Your IP   : $ip"
Write-Host "  Dashboard : http://${ip}:8080"
Write-Host "  news      : http://${ip}:8080/hls/news/playlist.m3u8"
Write-Host "  sports    : http://${ip}:8080/hls/sports/playlist.m3u8"
Write-Host "  events    : http://${ip}:8080/hls/events/playlist.m3u8"
Write-Host "  Master M3U: http://${ip}:8080/master.m3u"
Write-Host ""

Write-Host "  ► SRT PLAYBACK (low latency)" -ForegroundColor Yellow
Write-Host "  ─────────────────────────────────────" -ForegroundColor DarkGray
Write-Host "  VLC -> Media -> Open Network:"
Write-Host "  srt://${ip}:9000"
Write-Host ""

Write-Host "  ► SCRIPTS" -ForegroundColor Yellow
Write-Host "  ─────────────────────────────────────" -ForegroundColor DarkGray
Write-Host "  .\start-itsptv.ps1          Start semua"
Write-Host "  .\stop-itsptv.ps1           Stop semua"
Write-Host "  .\restart-itsptv.ps1        Restart engine"
Write-Host "  .\status-itsptv.ps1         Cek status"
Write-Host "  .\logs-itsptv.ps1 -Channel news       Lihat logs"
Write-Host "  .\logs-itsptv.ps1 -Channel news -Follow  Live logs"
Write-Host "  .\clean-itsptv.ps1          Bersihkan HLS lama"
Write-Host "  .\clean-itsptv.ps1 -All     Reset semua"
Write-Host "  .\setup-firewall.ps1        Setup firewall (Admin)"
Write-Host "  python testbar.py --channel news       Test pattern"
Write-Host ""
