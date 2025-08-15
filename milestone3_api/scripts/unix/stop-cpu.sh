#!/bin/bash

# Get the directory where this script is located
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# Get the project root directory (two levels up from scripts/unix)
PROJECT_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"
# Get the docker directory
DOCKER_DIR="$PROJECT_ROOT/docker"

echo "========================================"
echo "🛑 Stopping Your AI Assistant"
echo "========================================"
echo

echo "🔍 Checking Docker..."
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running!"
    echo "No AI services to stop."
    exit 1
fi

echo "✅ Docker is running!"

echo
echo "🛑 Stopping your AI assistant..."
cd "$DOCKER_DIR"
docker-compose down llm-api-cpu

if [ $? -ne 0 ]; then
    echo
    echo "❌ Failed to stop your AI!"
    echo
    echo "Common solutions:"
    echo "- Try running with sudo"
    echo "- Restart Docker Desktop"
    echo "- Restart your computer"
    exit 1
fi

echo
echo "✅ Your AI assistant has been stopped!"
echo
echo "💡 To start your AI again: ./scripts/unix/run-cpu.sh"
echo "💡 Or use the old script: ./scripts/unix/start.sh"
echo

cd "$PROJECT_ROOT"