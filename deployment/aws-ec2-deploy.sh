#!/usr/bin/env bash
set -euo pipefail

# AWS EC2 Ubuntu Deployment Script for SMART FARM AI
sudo apt-get update -y
sudo apt-get install -y docker.io docker-compose-v2 git

sudo systemctl enable docker
sudo systemctl start docker

if [ ! -f ".env" ]; then
  cp .env.example .env
  echo "Created .env from .env.example. Update SECRET_KEY and API keys before production traffic."
fi

docker compose -f deployment/docker-compose.yml up -d --build
echo "SMART FARM AI stack deployed. Frontend: http://<EC2-PUBLIC-IP>/ | API Docs: http://<EC2-PUBLIC-IP>:8000/docs"
