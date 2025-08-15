#!/bin/bash

# Get the directory where this script is located
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# Get the project root directory (two levels up from scripts/unix)
PROJECT_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"
# Get the docker directory
DOCKER_DIR="$PROJECT_ROOT/docker"

echo "========================================"
echo "🔧 System Setup Check"
echo "========================================"
echo

echo "Checking essential files..."
if [ -f "$PROJECT_ROOT/app/main.py" ]; then
    echo "✅ AI application found"
else
    echo "❌ AI application missing"
    exit 1
fi

if [ -f "$DOCKER_DIR/Dockerfile" ]; then
    echo "✅ Docker configuration found"
else
    echo "❌ Docker configuration missing"
    exit 1
fi

if [ -f "$DOCKER_DIR/docker-compose.yml" ]; then
    echo "✅ Docker Compose found"
else
    echo "❌ Docker Compose missing"
    exit 1
fi

echo
echo "Checking Docker installation..."
if ! docker --version > /dev/null 2>&1; then
    echo "❌ Docker is not installed"
    echo "Please install Docker Desktop from https://www.docker.com/products/docker-desktop"
    exit 1
else
    echo "✅ Docker is installed"
fi

if ! docker info > /dev/null 2>&1; then
    echo "⚠️  Docker is not running"
    echo "Please start Docker Desktop"
else
    echo "✅ Docker is running"
fi

echo
echo "Checking model files..."
if [ -f "$PROJECT_ROOT/../milestone2_finetuning/adapters/adapter_model.safetensors" ]; then
    echo "✅ AI model files found"
else
    echo "⚠️  AI model files not found"
    echo "Make sure milestone2 is completed before using the AI"
fi

echo
echo "========================================"
echo "✅ Setup check completed!"
echo "========================================"
echo
echo "Next steps:"
echo "1. Make sure Docker Desktop is running"
echo "2. Run: ./scripts/unix/run-cpu.sh"
echo "3. Run: ./scripts/unix/chat.sh"
echo
