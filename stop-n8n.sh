#!/bin/bash

# Stop and remove n8n Docker container

echo "Stopping n8n container..."

# Stop the container if it's running
docker stop n8n 2>/dev/null

# Remove the container
docker rm n8n 2>/dev/null

echo "n8n container stopped and removed."





