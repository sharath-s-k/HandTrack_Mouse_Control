#!/bin/bash

# Update Virtual Mouse services

set -e

echo "🔄 Updating Virtual Mouse services..."

# Pull latest code (if using git)
if [ -d .git ]; then
    echo "📥 Pulling latest code..."
    git pull
fi

# Rebuild and restart services
echo "🔨 Rebuilding services..."
docker-compose build --no-cache

echo "🔄 Restarting services..."
docker-compose up -d

echo "✅ Update complete!"

