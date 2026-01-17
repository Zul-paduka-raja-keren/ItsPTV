# ItsPTV Quick Start Guide

Get ItsPTV running in 5 minutes!

## 🚀 Option 1: Docker (Recommended)

```bash
# Clone repository
git clone https://github.com/itsptv/itsptv.git
cd itsptv

# Start with Docker Compose
docker-compose up -d

# Check status
docker-compose logs -f

# Access dashboard
# Open browser: http://localhost:8080
```

**That's it!** You now have ItsPTV running with sample channels.

## 🖥️ Option 2: Linux Bare Metal

```bash
# Install FFmpeg
sudo apt update
sudo apt install ffmpeg python3-pip

# Clone repository
git clone https://github.com/itsptv/itsptv.git
cd itsptv

# Run installation script
sudo chmod +x scripts/install.sh
sudo ./scripts/install.sh

# Edit configuration
sudo nano /etc/itsptv/config.yaml

# Start service
sudo systemctl start itsptv

# Access dashboard
# Open browser: http://localhost:8080
```

## 📺 Configure OBS Studio

1. **Open OBS Studio**
2. **Settings → Stream**
3. **Configure**:
   - Service: `Custom`
   - Server: `rtmp://192.168.1.100:1935/live`
   - Stream Key: `news`
4. **Start Streaming**

Replace `192.168.1.100` with your server's IP address.

## 🎬 Watch Your Stream

### In VLC:
1. Media → Open Network Stream
2. URL: `http://192.168.1.100:8080/hls/news/playlist.m3u8`
3. Play

### In Web Browser:
- Dashboard: `http://192.168.1.100:8080`
- Master Playlist: `http://192.168.1.100:8080/master.m3u`

## 📊 Quick Commands

```bash
# View all channels
itsptv status

# Start specific channel
itsptv start --channel news

# Stop all channels
itsptv stop --all

# View logs
itsptv logs --channel news --follow

# Restart channel
itsptv restart --channel sports
```

## 🔧 Common Issues

### No stream in player?

```bash
# Check if channel is running
itsptv status

# Check FFmpeg process
ps aux | grep ffmpeg

# View logs
itsptv logs --channel news
```

### Can't connect from OBS?

1. Check firewall allows port 1935
2. Verify server IP address
3. Try telnet: `telnet 192.168.1.100 1935`

### UDP multicast not working?

```bash
# Enable multicast routing
sudo route add -net 224.0.0.0 netmask 240.0.0.0 dev eth0
```

## 📝 Next Steps

1. **Customize Configuration**: Edit `/etc/itsptv/config.yaml`
2. **Add More Channels**: Copy channel template in config
3. **Setup Nginx**: For production HLS delivery
4. **Enable HTTPS**: Use Let's Encrypt for secure streaming
5. **Hardware Acceleration**: Use NVENC for GPU encoding

## 📚 Full Documentation

See [README.md](README.md) for complete documentation.

## 🆘 Need Help?

- GitHub Issues: https://github.com/itsptv/itsptv/issues
- Documentation: https://docs.itsptv.com

---

**ItsPTV** - Stream Once. Deliver Everywhere.