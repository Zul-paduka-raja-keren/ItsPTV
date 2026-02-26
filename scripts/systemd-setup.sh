#!/bin/bash
# Setup systemd service for ItsPTV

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
systemctl enable itsptv

echo "✓ Systemd service created and enabled"
echo "Start with: sudo systemctl start itsptv"