#!/bin/bash

# Backup script for Virtual Mouse system

BACKUP_DIR="./backups"
DATE=$(date +%Y%m%d_%H%M%S)

mkdir -p $BACKUP_DIR

echo "💾 Starting backup..."

# Backup MongoDB
echo "📦 Backing up MongoDB..."
docker-compose exec -T mongodb mongodump --archive > $BACKUP_DIR/mongodb_$DATE.archive

# Backup model files
echo "📦 Backing up model files..."
tar -czf $BACKUP_DIR/models_$DATE.tar.gz models/

# Backup configuration
echo "📦 Backing up configuration..."
cp .env $BACKUP_DIR/env_$DATE.backup

echo "✅ Backup complete!"
echo "Backup location: $BACKUP_DIR"

