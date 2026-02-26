#!/bin/bash
# ItsPTV Installation Script for Linux
# Supports Ubuntu, Debian, CentOS, RHEL

set -e

echo "========================================="
echo "ItsPTV Installation Script"
echo "========================================="
echo ""

# Check if running as root
if [ "$EUID" -ne 0 ]; then 
    echo "❌ Please run as root or with sudo"
    exit 1
fi

# Detect OS
if [ -f /etc/os-release ]; then
    . /etc/os-release
    OS=$ID
    VERSION=$VERSION_ID
else
    echo "❌ Unable to detect operating system"
    exit 1
fi

echo "Detected OS: $OS $VERSION"
echo ""

# Install dependencies based on OS
install_dependencies() {
    echo "📦 Installing system dependencies..."
    
    if [ "$OS" = "ubuntu" ] || [ "$OS" = "debian" ]; then
        apt-get update
        apt-get install -y \
            python3 \
            python3-pip \
            python3-venv \
            ffmpeg \
            nginx \
            git \
            curl \
            net-tools
            
    elif [ "$OS" = "centos" ] || [ "$OS" = "rhel" ]; then
        yum install -y epel-release
        yum install -y \
            python3 \
            python3-pip \
            ffmpeg \
            nginx \
            git \
            curl \
            net-tools
            
    else
        echo "❌ Unsupported OS: $OS"
        exit 1
    fi
    
    echo "✓ System dependencies installed"
}

# Install Python dependencies
install_python_deps() {
    echo ""
    echo "🐍 Installing Python dependencies..."
    
    pip3 install --upgrade pip
    pip3 install -r requirements.txt
    
    echo "✓ Python dependencies installed"
}

# Install ItsPTV
install_itsptv() {
    echo ""
    echo "📺 Installing ItsPTV..."
    
    pip3 install -e .
    
    echo "✓ ItsPTV installed"
}

# Create directories
create_directories() {
    echo ""
    echo "📁 Creating directories..."
    
    mkdir -p /etc/itsptv
    mkdir -p /var/itsptv
    mkdir -p /var/itsptv/logs
    mkdir -p /var/log/itsptv
    
    echo "✓ Directories created"
}

# Generate configuration
generate_config() {
    echo ""
    echo "⚙️ Generating configuration..."
    
    if [ -f /etc/itsptv/config.yaml ]; then
        echo "⚠️  Configuration already exists at /etc/itsptv/config.yaml"
        read -p "Overwrite? (y/N) " -n 1 -r
        echo
        if [[ ! $REPLY =~ ^[Yy]$ ]]; then
            echo "Skipping configuration generation"
            return
        fi
    fi
    
    itsptv init --config /etc/itsptv/config.yaml
    
    echo "✓ Configuration generated"
}

# Setup systemd service
setup_systemd() {
    echo ""
    echo "🔧 Setting up systemd service..."
    
    cat > /etc/systemd/system/itsptv.service <<EOF
[Unit]
Description=ItsPTV IPTV Broadcasting Platform
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=/opt/itsptv
ExecStart=/usr/local/bin/itsptv start --config /etc/itsptv/config.yaml
Restart=always
RestartSec=10
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
EOF

    systemctl daemon-reload
    
    echo "✓ Systemd service created"
}

# Setup nginx
setup_nginx() {
    echo ""
    echo "🌐 Configuring nginx..."
    
    # Generate nginx config
    python3 -c "
from utils.playlist import PlaylistGenerator
pg = PlaylistGenerator('/var/itsptv')
pg.generate_nginx_config({}, 8080)
"
    
    # Link config if not exists
    if [ ! -f /etc/nginx/sites-enabled/itsptv ]; then
        ln -s /var/itsptv/nginx.conf /etc/nginx/sites-available/itsptv 2>/dev/null || true
        ln -s /etc/nginx/sites-available/itsptv /etc/nginx/sites-enabled/itsptv 2>/dev/null || true
    fi
    
    # Test nginx config
    nginx -t || echo "⚠️  Nginx configuration test failed"
    
    echo "✓ Nginx configured"
}

# Enable multicast
enable_multicast() {
    echo ""
    echo "📡 Enabling multicast routing..."
    
    # Add multicast route
    route add -net 224.0.0.0 netmask 240.0.0.0 dev eth0 2>/dev/null || \
    route add -net 224.0.0.0 netmask 240.0.0.0 dev ens33 2>/dev/null || \
    echo "⚠️  Could not add multicast route (may not be needed)"
    
    echo "✓ Multicast routing enabled"
}

# Main installation
main() {
    install_dependencies
    install_python_deps
    install_itsptv
    create_directories
    generate_config
    setup_systemd
    setup_nginx
    enable_multicast
    
    echo ""
    echo "========================================="
    echo "✅ Installation Complete!"
    echo "========================================="
    echo ""
    echo "Next steps:"
    echo "  1. Edit configuration: sudo nano /etc/itsptv/config.yaml"
    echo "  2. Start service: sudo systemctl start itsptv"
    echo "  3. Enable auto-start: sudo systemctl enable itsptv"
    echo "  4. Check status: sudo systemctl status itsptv"
    echo "  5. View logs: sudo journalctl -u itsptv -f"
    echo ""
    echo "Web Dashboard: http://<server-ip>:8080"
    echo "Master Playlist: http://<server-ip>:8080/master.m3u"
    echo ""
}

# Run installation
main