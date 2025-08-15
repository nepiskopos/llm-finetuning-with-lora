#!/bin/bash

# Get the directory where this script is located
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# Get the project root directory (two levels up from scripts/unix)
PROJECT_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"
# Get the docker directory
DOCKER_DIR="$PROJECT_ROOT/docker"

echo "========================================"
echo "🚀 Starting Your AI Assistant (GPU)"
echo "========================================"
echo

echo "🔍 Checking if Docker is ready..."
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running!"
    echo
    echo "Please start Docker Desktop and try again."
    echo "You can download it from: https://docker.com"
    exit 1
fi

echo "✅ Docker is ready!"

echo
echo "🔍 Checking NVIDIA Docker support..."
if ! docker run --rm --gpus all nvidia/cuda:11.0-base nvidia-smi > /dev/null 2>&1; then
    echo "❌ NVIDIA Docker is not available!"
    echo
    echo "Please install NVIDIA Docker runtime or use CPU version:"
    echo "  ./scripts/unix/run-cpu.sh"
    echo
    echo "To enable GPU support:"
    echo "1. Install NVIDIA drivers"
    echo "2. Install NVIDIA Docker runtime"
    echo "3. Restart Docker Desktop"
    exit 1
fi

echo "✅ NVIDIA Docker is available!"

echo
echo "🔧 Setting up your AI..."
if [ ! -f "$DOCKER_DIR/.env" ]; then
    echo "Creating your AI configuration..."
    cp "$DOCKER_DIR/env.example" "$DOCKER_DIR/.env"
    echo "✅ Configuration created"
fi

# Fix common path issues
if grep -q "MILESTONE2_PATH=../milestone2_finetuning" "$DOCKER_DIR/.env"; then
    sed -i 's|MILESTONE2_PATH=../milestone2_finetuning|MILESTONE2_PATH=../../milestone2_finetuning|g' "$DOCKER_DIR/.env"
    echo "✅ Fixed AI model path"
fi

echo
echo "🚀 Starting your AI assistant with GPU acceleration..."
cd "$DOCKER_DIR"
docker-compose --profile gpu up -d

if [ $? -ne 0 ]; then
    echo
    echo "❌ Failed to start your AI with GPU!"
    echo
    echo "Common solutions:"
    echo "- Make sure NVIDIA drivers are installed"
    echo "- Make sure NVIDIA Docker runtime is installed"
    echo "- Try the CPU version: ./scripts/unix/run-cpu.sh"
    echo "- Restart Docker Desktop and try again"
    exit 1
fi

echo
echo "⏳ Your AI is starting up with GPU acceleration..."
echo "This may take a few minutes on first run."
sleep 15

echo
echo "🔍 Checking if your AI is ready..."
if curl -s "http://localhost:8001/health" > /dev/null; then
    echo "✅ Your AI is ready to chat with GPU acceleration!"
else
    echo "⚠️  Your AI is still starting up..."
    echo "This is normal for the first time with GPU."
    echo "You can try chatting in a moment."
fi

echo
echo "========================================"
echo "🎉 Your AI Assistant is Ready (GPU)!"
echo "========================================"
echo
echo "💬 To start chatting: ./scripts/unix/chat-gpu.sh"
echo "🌐 Web interface: http://localhost:8001/docs"
echo "🛑 To stop AI: ./scripts/unix/stop.sh"
echo
echo "💡 GPU acceleration provides faster responses!"
echo
