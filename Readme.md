# ItsPTV - Professional Multi-Channel IPTV Broadcasting Platform

**Stream Once. Deliver Everywhere.**

ItsPTV is a production-ready, Python-based IPTV broadcasting platform that ingests live streams from professional broadcasting software (OBS, vMix, Wirecast) and delivers them over LAN and/or WAN to IPTV clients.

[![Python Version](https://img.shields.io/badge/python-3.8%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

## 🎯 Key Features

- **Multi-Channel Support**: Unlimited independent channels, each with isolated FFmpeg processes
- **Dual Output Modes**: LAN (UDP multicast), WAN (HLS), or both simultaneously
- **Production Ready**: Auto-restart, health monitoring, graceful shutdown, comprehensive logging
- **Professional Ingest**: RTMP input from OBS, vMix, Wirecast, or any RTMP source
- **IPTV Compatible**: Standard M3U playlists, XMLTV EPG, works with VLC, Kodi, Perfect Player
- **Easy Management**: Powerful CLI interface, optional web dashboard
- **Docker Ready**: Full containerization with docker-compose support
- **Cross-Platform**: Works on Linux and Windows

## 📋 Table of Contents

- [Architecture](#architecture)
- [Requirements](#requirements)
- [Installation](#installation)
- [Configuration](#configuration)
- [Usage](#usage)
- [OBS/vMix Setup](#obsvmix-setup)
- [IPTV Playback](#iptv-playback)
- [Docker Deployment](#docker-deployment)
- [Advanced Topics](#advanced-topics)
- [Troubleshooting](#troubleshooting)
- [Legal Notice](#legal-notice)

## 🏗️ Architecture

```
┌─────────────────┐
│  OBS / vMix     │
│  Wirecast       │
└────────┬────────┘
         │ RTMP
         ▼
┌─────────────────────────────────────┐
│        ItsPTV Core Engine           │
│  ┌──────────────────────────────┐   │
│  │  Python Controller           │   │
│  │  - Process Management        │   │
│  │  - Health Monitoring         │   │
│  │  - Auto-restart              │   │
│  └──────────┬───────────────────┘   │
│             ▼                       │
│  ┌──────────────────────────────┐   │
│  │  FFmpeg Transcoding          │   │
│  │  (One per channel)           │   │
│  └──────────┬───────────────────┘   │
└─────────────┼───────────────────────┘
              │
        ┌─────┴─────┐
        ▼           ▼
    ┌──────┐   ┌──────┐
    │ LAN  │   │ WAN  │
    └──┬───┘   └───┬──┘
       │           │
       ▼           ▼
   UDP Multicast  HLS/RTMP
   239.x.x.x      HTTP Stream
```

### Component Responsibilities

**Python Core**:
- Supervise FFmpeg processes
- Monitor health and auto-restart failed channels
- Dynamic configuration loading
- Graceful shutdown handling
- Cross-platform compatibility

**FFmpeg**:
- RTMP ingest
- Video/audio transcoding
- Multi-output streaming (UDP, HLS, RTMP, SRT)
- Format conversion

## 💻 Requirements

### System Requirements
- **CPU**: 2+ cores recommended (0.5-1 core per HD channel)
- **RAM**: 2GB minimum, 4GB+ recommended
- **Disk**: 10GB for application, additional for HLS segments
- **Network**: 100Mbps+ for multiple channels

### Software Dependencies
- **Python**: 3.8 or higher
- **FFmpeg**: 4.3 or higher (with libx264, libfdk-aac or aac)
- **Optional**: Nginx for HLS delivery optimization
- **Optional**: Docker & docker-compose

## 🚀 Installation

### Method 1: Bare Metal Installation

#### Linux (Ubuntu/Debian)

```bash
# Install system dependencies
sudo apt update
sudo apt install -y python3 python3-pip ffmpeg nginx

# Clone repository
git clone https://github.com/itsptv/itsptv.git
cd itsptv

# Install Python dependencies
pip3 install -r requirements.txt

# Install ItsPTV
sudo pip3 install -e .

# Create configuration directory
sudo mkdir -p /etc/itsptv

# Generate sample configuration
itsptv init --config /etc/itsptv/config.yaml

# Edit configuration
sudo nano /etc/itsptv/config.yaml
```

#### Windows

```powershell
# Install Python 3.10+ from python.org
# Install FFmpeg from ffmpeg.org (add to PATH)

# Clone repository
git clone https://github.com/itsptv/itsptv.git
cd itsptv

# Install Python dependencies
pip install -r requirements.txt

# Install ItsPTV
pip install -e .

# Create configuration
mkdir C:\itsptv
itsptv init --config C:\itsptv\config.yaml

# Edit configuration
notepad C:\itsptv\config.yaml
```

### Method 2: Docker Installation (Recommended)

```bash
# Clone repository
git clone https://github.com/itsptv/itsptv.git
cd itsptv

# Edit docker-compose.yml if needed
nano docker-compose.yml

# Start services
docker-compose up -d

# View logs
docker-compose logs -f

# Access shell
docker-compose exec itsptv bash
```

## ⚙️ Configuration

### Sample Configuration (config.yaml)

```yaml
settings:
  work_dir: /var/itsptv
  log_level: info
  web_ui_port: 8080
  master_playlist_enabled: true

channels:
  - name: news
    rtmp_port: 1935
    rtmp_app: live
    rtmp_key: news
    video_codec: libx264
    audio_codec: aac
    video_bitrate: 2500k
    audio_bitrate: 128k
    resolution: 1920x1080
    framerate: 30
    mode: lan+wan
    auto_restart: true
    max_restart_attempts: 5
    outputs:
      - type: udp
        url: udp://239.255.1.1:5000
        options: {}
      - type: hls
        url: hls/news/playlist.m3u8
        options:
          hls_time: '2'
          hls_list_size: '5'

  - name: sports
    rtmp_port: 1936
    rtmp_app: live
    rtmp_key: sports
    video_codec: libx264
    audio_codec: aac
    video_bitrate: 3500k
    audio_bitrate: 192k
    resolution: 1920x1080
    framerate: 60
    mode: lan+wan
    outputs:
      - type: udp
        url: udp://239.255.1.2:5001
      - type: hls
        url: hls/sports/playlist.m3u8
        options:
          hls_time: '1'
          hls_list_size: '3'

  - name: events
    rtmp_port: 1937
    rtmp_app: live
    rtmp_key: events
    video_codec: libx264
    audio_codec: aac
    video_bitrate: 1500k
    audio_bitrate: 96k
    resolution: 1280x720
    framerate: 30
    mode: wan
    outputs:
      - type: hls
        url: hls/events/playlist.m3u8
        options:
          hls_time: '4'
          hls_list_size: '10'
```

### Configuration Parameters

#### Channel Settings

| Parameter | Description | Default |
|-----------|-------------|---------|
| `name` | Unique channel identifier | Required |
| `rtmp_port` | RTMP ingest port | Required |
| `rtmp_app` | RTMP application name | `live` |
| `rtmp_key` | RTMP stream key | `stream` |
| `video_codec` | Video codec (libx264, h264_nvenc) | `libx264` |
| `audio_codec` | Audio codec (aac, libfdk_aac) | `aac` |
| `video_bitrate` | Video bitrate | `2500k` |
| `audio_bitrate` | Audio bitrate | `128k` |
| `resolution` | Output resolution | `1280x720` |
| `framerate` | Output framerate | `30` |
| `mode` | Output mode: lan, wan, lan+wan | `lan+wan` |
| `auto_restart` | Auto-restart on failure | `true` |
| `max_restart_attempts` | Max restart attempts | `5` |

#### Output Types

**UDP Multicast (LAN)**:
```yaml
- type: udp
  url: udp://239.255.1.1:5000
  options: {}
```

**HLS (WAN)**:
```yaml
- type: hls
  url: hls/channel/playlist.m3u8
  options:
    hls_time: '2'          # Segment duration
    hls_list_size: '5'     # Playlist size
```

**RTMP (WAN)**:
```yaml
- type: rtmp
  url: rtmp://server/app/key
  options: {}
```

**SRT (LAN/WAN)**:
```yaml
- type: srt
  url: srt://server:port?mode=caller
  options: {}
```

## 📺 Usage

### CLI Commands

#### Start Channels

```bash
# Start all channels
itsptv start --config /etc/itsptv/config.yaml

# Start specific channel
itsptv start --channel news

# Override mode
itsptv start --channel sports --mode wan
```

#### Stop Channels

```bash
# Stop specific channel
itsptv stop --channel news

# Stop all channels
itsptv stop --all

# Force stop (kill)
itsptv stop --channel news --force
```

#### Restart Channels

```bash
# Restart specific channel
itsptv restart --channel sports

# Restart all channels
itsptv restart --all
```

#### View Status

```bash
# Table format
itsptv status

# JSON format
itsptv status --format json
```

#### View Logs

```bash
# Last 50 lines
itsptv logs --channel news

# Last 100 lines
itsptv logs --channel sports --lines 100

# Follow logs
itsptv logs --channel events --follow
```

#### Generate Playlist

```bash
# Generate master M3U playlist
itsptv playlist --config /etc/itsptv/config.yaml
```

## 🎥 OBS/vMix Setup

### OBS Studio Configuration

1. **Open OBS Studio**
2. **Go to Settings → Stream**
3. **Configure RTMP output**:
   - Service: `Custom`
   - Server: `rtmp://<server-ip>:<rtmp_port>/<rtmp_app>`
   - Stream Key: `<rtmp_key>`

Example for "news" channel:
- Server: `rtmp://192.168.1.100:1935/live`
- Stream Key: `news`

4. **Encoder Settings (Settings → Output)**:
   - Output Mode: `Advanced`
   - Encoder: `x264` or `NVENC H.264`
   - Rate Control: `CBR`
   - Bitrate: Match or exceed channel config (e.g., 2500 kbps)
   - Keyframe Interval: `2` seconds
   - Preset: `veryfast` or `ultrafast`
   - Profile: `main` or `high`

5. **Video Settings (Settings → Video)**:
   - Output Resolution: Match channel config (e.g., 1920x1080)
   - FPS: Match channel config (e.g., 30 or 60)

### vMix Configuration

1. **Open vMix**
2. **Click Settings → Outputs**
3. **Select Output 1 → External**
4. **Configure**:
   - Type: `RTMP`
   - URL: `rtmp://<server-ip>:<rtmp_port>/<rtmp_app>/<rtmp_key>`
   - Quality: Match channel bitrate

Example:
- URL: `rtmp://192.168.1.100:1936/live/sports`

5. **Click OK and start streaming**

### Wirecast Configuration

1. **Open Wirecast**
2. **Go to Output Settings**
3. **Add New Destination → RTMP Server**
4. **Configure**:
   - Address: `rtmp://<server-ip>:<rtmp_port>/<rtmp_app>`
   - Stream: `<rtmp_key>`

### Testing Your Stream

```bash
# Test with FFmpeg
ffmpeg -re -i test.mp4 \
  -c:v libx264 -preset veryfast -b:v 2500k \
  -c:a aac -b:a 128k \
  -f flv rtmp://192.168.1.100:1935/live/news

# Test with FFplay
ffplay rtmp://192.168.1.100:1935/live/news
```

## 📱 IPTV Playback

### Master Playlist URL

```
http://<server-ip>:8080/master.m3u
```

### Individual Channel URLs

**HLS**:
```
http://<server-ip>:8080/hls/<channel>/playlist.m3u8
```

**UDP** (LAN only):
```
udp://@239.255.1.1:5000
```

### Supported Players

#### VLC Media Player

1. Open VLC
2. Media → Open Network Stream
3. Enter URL: `http://192.168.1.100:8080/master.m3u`
4. Click Play

#### Kodi (IPTV Simple Client)

1. Install "IPTV Simple Client" addon
2. Configure:
   - M3U URL: `http://192.168.1.100:8080/master.m3u`
   - EPG URL: `http://192.168.1.100:8080/epg.xml`
3. Enable addon
4. Restart Kodi

#### Perfect Player (Android)

1. Open Perfect Player
2. Settings → Playlists
3. Add Playlist:
   - Name: `ItsPTV`
   - URL: `http://192.168.1.100:8080/master.m3u`
4. Update playlist

#### IPTV Smarters

1. Add User
2. Login Type: `M3U URL`
3. M3U URL: `http://192.168.1.100:8080/master.m3u`
4. EPG URL: `http://192.168.1.100:8080/epg.xml`

### Low-Latency Tuning

For minimum latency, configure:

**Channel Config**:
```yaml
outputs:
  - type: hls
    options:
      hls_time: '1'        # 1 second segments
      hls_list_size: '3'   # Minimal playlist
```

**Player Settings (VLC)**:
- Tools → Preferences → Show All
- Input/Codecs → Network Caching: `300ms`
- Input/Codecs → Live Caching: `300ms`

## 🐳 Docker Deployment

### Quick Start

```bash
# Start
docker-compose up -d

# View logs
docker-compose logs -f itsptv

# Stop
docker-compose down

# Restart
docker-compose restart itsptv
```

### Production Deployment

1. **Edit docker-compose.yml**:

```yaml
services:
  itsptv:
    restart: always
    deploy:
      resources:
        limits:
          cpus: '8.0'
          memory: 8G
```

2. **Enable Auto-Start**:

```bash
sudo systemctl enable docker
docker update --restart=always itsptv
```

3. **Monitoring**:

```bash
# Container stats
docker stats itsptv

# Health check
docker inspect --format='{{.State.Health.Status}}' itsptv
```

### Docker Network Modes

**Host Mode** (recommended for LAN UDP):
```yaml
network_mode: host
```

**Bridge Mode** (WAN only):
```yaml
ports:
  - "1935-1945:1935-1945"
  - "8080:8080"
```

## 🔧 Advanced Topics

### Hardware Acceleration

#### NVIDIA GPU (NVENC)

```yaml
channels:
  - name: gpu_channel
    video_codec: h264_nvenc
    # ... other settings
```

Docker configuration:
```yaml
services:
  itsptv:
    runtime: nvidia
    environment:
      - NVIDIA_VISIBLE_DEVICES=all
```

#### Intel Quick Sync

```yaml
channels:
  - name: quicksync_channel
    video_codec: h264_qsv
```

### Multicast Routing

Enable multicast on your network:

```bash
# Linux
sudo route add -net 224.0.0.0 netmask 240.0.0.0 dev eth0

# Verify
netstat -g
```

### Reverse Proxy (Nginx)

```nginx
upstream itsptv {
    server 127.0.0.1:8080;
}

server {
    listen 80;
    server_name iptv.example.com;

    location / {
        proxy_pass http://itsptv;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }

    location ~ \\.m3u8$ {
        proxy_pass http://itsptv;
        add_header Cache-Control no-cache;
    }

    location ~ \\.ts$ {
        proxy_pass http://itsptv;
        add_header Cache-Control max-age=10;
    }
}
```

### Systemd Service

Create `/etc/systemd/system/itsptv.service`:

```ini
[Unit]
Description=ItsPTV IPTV Broadcasting Platform
After=network.target

[Service]
Type=simple
User=itsptv
WorkingDirectory=/opt/itsptv
ExecStart=/usr/local/bin/itsptv start --config /etc/itsptv/config.yaml
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Enable and start:
```bash
sudo systemctl enable itsptv
sudo systemctl start itsptv
sudo systemctl status itsptv
```

## 🔍 Troubleshooting

### No Stream in Player

1. **Check FFmpeg process**:
```bash
itsptv status
ps aux | grep ffmpeg
```

2. **Check logs**:
```bash
itsptv logs --channel news --follow
```

3. **Test RTMP input**:
```bash
ffplay rtmp://localhost:1935/live/news
```

4. **Test HLS output**:
```bash
curl http://localhost:8080/hls/news/playlist.m3u8
```

### High CPU Usage

- Use hardware acceleration (NVENC, QSV)
- Reduce resolution or bitrate
- Use faster preset: `ultrafast`
- Limit number of simultaneous channels

### Choppy Playback

- Increase HLS segment duration (`hls_time: '4'`)
- Increase player buffer
- Check network bandwidth
- Verify encoder bitrate matches or exceeds channel config

### UDP Multicast Not Working

- Verify multicast routing
- Check firewall rules:
```bash
sudo iptables -A INPUT -d 239.0.0.0/8 -j ACCEPT
```
- Enable IGMP snooping on switches

## 📄 Legal Notice

### Important Legal Information

**ItsPTV is a broadcasting tool. Users are responsible for ensuring**:

1. ✅ You own the content rights or have proper licenses
2. ✅ You have permission to re-broadcast content
3. ✅ You comply with local broadcasting regulations
4. ✅ You respect copyright and intellectual property laws

**Prohibited Uses**:
- ❌ Broadcasting copyrighted content without authorization
- ❌ Re-streaming premium sports, movies, or TV without licenses
- ❌ Piracy or illegal content distribution
- ❌ Violating DMCA, EU Copyright Directive, or local laws

**This software is intended for**:
- Corporate internal broadcasting
- Educational institutions
- Religious organizations
- Licensed content distributors
- Personal/family content streaming
- Legal public domain content

**Disclaimer**: The developers of ItsPTV are not responsible for how this software is used. Users assume all legal liability for their broadcasts.

## 📚 Additional Resources

- **FFmpeg Documentation**: https://ffmpeg.org/documentation.html
- **HLS Specification**: https://datatracker.ietf.org/doc/html/rfc8216
- **RTMP Specification**: https://rtmp.veriskope.com/docs/spec/
- **M3U Format**: https://en.wikipedia.org/wiki/M3U

## 🤝 Support

- GitHub Issues: https://github.com/itsptv/itsptv/issues
- Documentation: https://docs.itsptv.com
- Community Forum: https://forum.itsptv.com

## 📜 License

MIT License - See LICENSE file for details

---


**ItsPTV** - Stream Once. Deliver Everywhere.

