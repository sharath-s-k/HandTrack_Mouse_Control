#!/bin/bash

# Scaling script for Virtual Mouse services

SERVICE=$1
REPLICAS=$2

if [ -z "$SERVICE" ] || [ -z "$REPLICAS" ]; then
    echo "Usage: ./scale.sh <service> <replicas>"
    echo "Services: ai_service, backend, frontend"
    echo "Example: ./scale.sh backend 3"
    exit 1
fi

echo "📈 Scaling $SERVICE to $REPLICAS replicas..."

docker-compose up -d --scale $SERVICE=$REPLICAS

echo "✅ Scaling complete!"

