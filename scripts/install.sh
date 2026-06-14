#!/bin/bash

set -e

echo "========================================="
echo "URL Analyzer SaaS - Installation Script"
echo "========================================="
echo ""

# Check if running on Debian 12
if ! grep -q "Debian GNU/Linux 12" /etc/os-release; then
    echo "⚠️ Warning: This script is optimized for Debian 12"
    echo "Your system: $(grep PRETTY_NAME /etc/os-release)"
fi

echo "Step 1: Updating system packages..."
sudo apt-get update
sudo apt-get upgrade -y

echo ""
echo "Step 2: Installing system dependencies..."
sudo apt-get install -y \
    curl \
    wget \
    git \
    build-essential \
    libssl-dev \
    libffi-dev \
    python3-dev \
    python3-pip \
    python3-venv \
    postgresql-client \
    redis-tools

echo ""
echo "Step 3: Installing Docker..."
if ! command -v docker &> /dev/null; then
    curl -fsSL https://get.docker.com -o get-docker.sh
    sudo sh get-docker.sh
    rm get-docker.sh
    sudo usermod -aG docker $USER
    echo "✓ Docker installed"
else
    echo "✓ Docker already installed"
fi

echo ""
echo "Step 4: Installing Docker Compose..."
if ! command -v docker-compose &> /dev/null; then
    sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
    sudo chmod +x /usr/local/bin/docker-compose
    echo "✓ Docker Compose installed"
else
    echo "✓ Docker Compose already installed"
fi

echo ""
echo "Step 5: Creating necessary directories..."
mkdir -p ssl
mkdir -p logs
mkdir -p data

echo ""
echo "Step 6: Setting up environment files..."
if [ ! -f .env ]; then
    cp .env.example .env
    echo "✓ Created .env file (PLEASE UPDATE WITH YOUR VALUES)"
else
    echo "✓ .env already exists"
fi

if [ ! -f backend/.env ]; then
    cp backend/.env.example backend/.env
    echo "✓ Created backend/.env file"
else
    echo "✓ backend/.env already exists"
fi

if [ ! -f frontend/.env.local ]; then
    cp frontend/.env.local.example frontend/.env.local
    echo "✓ Created frontend/.env.local file"
else
    echo "✓ frontend/.env.local already exists"
fi

echo ""
echo "Step 7: Building Docker images..."
docker-compose build

echo ""
echo "Step 8: Starting services..."
docker-compose up -d

echo ""
echo "Step 9: Waiting for services to be ready..."
sleep 10

echo ""
echo "Step 10: Running database migrations..."
docker-compose exec -T backend alembic upgrade head || true

echo ""
echo "========================================="
echo "✓ Installation complete!"
echo "========================================="
echo ""
echo "Services are running:"
echo "  - Backend API: http://localhost:8000"
echo "  - Frontend App: http://localhost:3000"
echo "  - Nginx Proxy: http://localhost:80"
echo "  - Database: localhost:5432"
echo "  - Redis: localhost:6379"
echo ""
echo "API Documentation: http://localhost:8000/docs"
echo ""
echo "Next steps:"
echo "1. Update .env with your configuration"
echo "2. Create an admin user: docker-compose exec backend python -c \"...\""
echo "3. Access the application at http://localhost:3000"
echo ""
echo "To view logs:"
echo "  docker-compose logs -f"
echo ""
echo "To stop services:"
echo "  docker-compose down"
echo ""
