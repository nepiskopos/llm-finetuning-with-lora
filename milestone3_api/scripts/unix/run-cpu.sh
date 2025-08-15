#!/bin/bash

# Get the directory where this script is located
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# Get the project root directory (two levels up from scripts/unix)
PROJECT_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"
# Get the docker directory
DOCKER_DIR="$PROJECT_ROOT/docker"

echo "========================================"
echo "🤖 Starting Your AI Assistant"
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
echo "🚀 Starting your AI assistant..."
cd "$DOCKER_DIR"
docker-compose --profile cpu up -d

if [ $? -ne 0 ]; then
    echo
    echo "❌ Failed to start your AI!"
    echo
    echo "Common solutions:"
    echo "- Make sure Docker Desktop is running"
    echo "- Close other programs to free up memory"
    echo "- Restart your computer and try again"
    exit 1
fi

echo
echo "⏳ Your AI is starting up..."
echo "This may take a few minutes on first run."
sleep 10

echo
echo "🔍 Checking if your AI is ready..."
if curl -s "http://localhost:8000/health" > /dev/null; then
    echo "✅ Your AI is ready to chat!"
else
    echo "⚠️  Your AI is still starting up..."
    echo "This is normal for the first time."
    echo "You can try chatting in a moment."
fi

echo
echo "========================================"
echo "🎉 Your AI Assistant is Ready!"
echo "========================================"
echo
echo "💬 To start chatting: ./scripts/unix/chat.sh"
echo "🌐 Web interface: http://localhost:8000/docs"
echo "🛑 To stop AI: ./scripts/unix/stop.sh"
echo
