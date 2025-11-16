#!/bin/bash

# Start n8n Docker container
# This script exports environment variables from .env and runs n8n

# Check if .env file exists
if [ ! -f .env ]; then
    echo "Error: .env file not found!"
    exit 1
fi

# Export environment variables from .env
export $(cat .env | grep -v '^#' | xargs)

# Run n8n Docker container
docker run -d \
  --name n8n \
  -p 5678:5678 \
  -v ~/.n8n:/home/node/.n8n \
  --env-file .env \
  --restart unless-stopped \
  n8nio/n8n

echo "n8n container started. Access it at http://localhost:5678"
echo "Username: $N8N_BASIC_AUTH_USER"
echo "To stop, run: ./stop-n8n.sh"





