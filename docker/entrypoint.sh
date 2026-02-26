#!/bin/bash
# ItsPTV Docker Entrypoint Script

set -e

echo "========================================="
echo "ItsPTV - IPTV Broadcasting Platform"
echo "========================================="

# Configuration
CONFIG_FILE="${ITSPTV_CONFIG:-/etc/itsptv/config.yaml}"
WORK_DIR="${ITSPTV_WORK_DIR:-/var/itsptv}"

# Create work directories
mkdir -p "$WORK_DIR"
mkdir -p "$WORK_DIR/logs"
mkdir -p "$WORK_DIR/hls"
mkdir -p "$WORK_DIR/logos"

# Check if configuration exists
if [ ! -f "$CONFIG_FILE" ]; then
    echo "⚠️  Configuration file not found: $CONFIG_FILE"
    echo "Creating sample configuration..."
    itsptv init --config "$CONFIG_FILE"
fi

# Validate configuration
echo "Validating configuration..."
python3 -c "
from core.config import ConfigManager
config = ConfigManager('$CONFIG_FILE')
if not config.load():
    exit(1)
print('✓ Configuration valid')
"

# Generate master playlist
echo "Generating master playlist..."
itsptv playlist --config "$CONFIG_FILE" --work-dir "$WORK_DIR" || true

# Configure multicast routing (if needed)
if [ -n "$ENABLE_MULTICAST" ]; then
    echo "Configuring multicast routing..."
    # Add multicast route
    route add -net 224.0.0.0 netmask 240.0.0.0 dev eth0 2>/dev/null || true
fi

# Set file permissions
chown -R www-data:www-data "$WORK_DIR"
chmod -R 755 "$WORK_DIR"

# Display network information
echo ""
echo "Network Information:"
echo "-------------------"
ip -4 addr show | grep inet | awk '{print $2}' | grep -v "127.0.0.1"

echo ""
echo "RTMP Ingest Endpoints:"
echo "---------------------"
python3 -c "
from core.config import ConfigManager
config = ConfigManager('$CONFIG_FILE')
config.load()
for ch in config.get_channels():
    print(f'  {ch.name}: rtmp://<server-ip>:{ch.rtmp_port}/{ch.rtmp_app}/{ch.rtmp_key}')
"

echo ""
echo "HLS Playback URL:"
echo "----------------"
echo "  http://<server-ip>:8080/master.m3u"

echo ""
echo "========================================="
echo "Starting ItsPTV services..."
echo "========================================="
echo ""

# Execute the main command
exec "$@"