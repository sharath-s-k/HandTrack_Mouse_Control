#!/bin/bash

# Production setup script

set -e

echo "🔧 Setting up Virtual Mouse for production..."

# Check if running as root
if [ "$EUID" -ne 0 ]; then
    echo "Please run as root or with sudo"
    exit 1
fi

# Install Docker
if ! command -v docker &> /dev/null; then
    echo "Installing Docker..."
    curl -fsSL https://get.docker.com -o get-docker.sh
    sh get-docker.sh
    systemctl enable docker
    systemctl start docker
fi

# Install Docker Compose
if ! command -v docker-compose &> /dev/null; then
    echo "Installing Docker Compose..."
    curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
    chmod +x /usr/local/bin/docker-compose
fi

# Create directories
echo "Creating directories..."
mkdir -p /opt/virtual-mouse/{models,logs,backups}
chown -R $SUDO_USER:$SUDO_USER /opt/virtual-mouse

# Setup firewall
echo "Configuring firewall..."
if command -v ufw &> /dev/null; then
    ufw allow 22/tcp
    ufw allow 80/tcp
    ufw allow 443/tcp
    ufw allow 8000/tcp
    ufw allow 8001/tcp
    ufw --force enable
fi

# Setup log rotation
echo "Setting up log rotation..."
cat > /etc/logrotate.d/virtual-mouse << EOF
/opt/virtual-mouse/logs/*.log {
    daily
    rotate 7
    compress
    delaycompress
    missingok
    notifempty
}
EOF

# Setup systemd service (optional)
echo "Setting up systemd service..."
cat > /etc/systemd/system/virtual-mouse.service << EOF
[Unit]
Description=Virtual Mouse System
Requires=docker.service
After=docker.service

[Service]
Type=oneshot
RemainAfterExit=yes
WorkingDirectory=/opt/virtual-mouse
ExecStart=/usr/local/bin/docker-compose up -d
ExecStop=/usr/local/bin/docker-compose down
User=$SUDO_USER

[Install]
WantedBy=multi-user.target
EOF

systemctl daemon-reload
systemctl enable virtual-mouse

echo "✅ Production setup complete!"
echo ""
echo "Next steps:"
echo "1. Copy your .env file to /opt/virtual-mouse/.env"
echo "2. Copy model files to /opt/virtual-mouse/models/"
echo "3. Run: cd /opt/virtual-mouse && ./deployment/scripts/deploy.sh"

