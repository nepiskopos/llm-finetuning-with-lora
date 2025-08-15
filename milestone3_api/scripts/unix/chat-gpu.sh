#!/bin/bash

# Get the directory where this script is located
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# Get the project root directory (two levels up from scripts/unix)
PROJECT_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"

echo "========================================"
echo "💬 Chat with Your AI Assistant (GPU)"
echo "========================================"
echo

# Check if API is running
echo "🔍 Checking if your AI is ready..."
if ! curl -s "http://localhost:8001/health" > /dev/null; then
    echo "❌ Your AI is not running!"
    echo
    echo "Please start your AI first:"
    echo "  ./scripts/unix/run-gpu.sh"
    echo
    echo "Or use CPU version:"
    echo "  ./scripts/unix/run-cpu.sh"
    exit 1
fi

echo "✅ Your AI is ready to chat with GPU acceleration!"
echo
echo "💡 Just type your message and press Enter to chat!"
echo "💡 Type 'quit', 'exit', or 'bye' when you're done."
echo "💡 Type 'help' for more options."
echo

while true; do
    echo
    read -p "You: " user_input

    # Check for exit commands
    if [[ "$user_input" == "quit" || "$user_input" == "exit" || "$user_input" == "bye" ]]; then
        break
    fi

    # Check for help command
    if [[ "$user_input" == "help" ]]; then
        echo
        echo "Available commands:"
        echo "  help     - Show this help message"
        echo "  quit     - End the conversation"
        echo "  exit     - End the conversation"
        echo "  bye      - End the conversation"
        echo "  clear    - Clear the screen"
        echo
        continue
    fi

    # Check for clear command
    if [[ "$user_input" == "clear" ]]; then
        clear
        echo "========================================"
        echo "💬 Chat with Your AI Assistant (GPU)"
        echo "========================================"
        echo
        echo "💡 Just type your message and press Enter to chat!"
        echo "💡 Type 'quit', 'exit', or 'bye' when you're done."
        echo "💡 Type 'help' for more options."
        echo
        continue
    fi

    # Skip empty input
    if [[ -z "$user_input" ]]; then
        continue
    fi

    echo "🤖 AI: Thinking..."
    echo

    # Send the request and get response
    temp_file="/tmp/ai_chat_$$.json"
    if curl -X POST "http://localhost:8001/generate" \
      -H "Content-Type: application/json" \
      -d "{\"prompt\": \"$user_input\", \"max_length\": 150, \"temperature\": 0.8}" \
      --silent \
      --show-error > "$temp_file"; then

        if [[ -f "$temp_file" ]]; then
            # Try to parse and display JSON response
            if command -v jq > /dev/null; then
                jq -r '.text' "$temp_file" | echo -e "\033[32m$(cat)\033[0m"
            else
                # Fallback to simple parsing
                response_text=$(grep -o '"text":"[^"]*"' "$temp_file" | cut -d'"' -f4)
                if [[ -n "$response_text" ]]; then
                    echo -e "\033[32m$response_text\033[0m"
                else
                    echo "Sorry, I couldn't generate a response."
                fi
            fi
            rm -f "$temp_file"
        else
            echo "Sorry, I couldn't generate a response."
        fi
    else
        echo "Sorry, I'm having trouble connecting to the AI service."
        rm -f "$temp_file"
    fi
done

echo
echo "👋 Goodbye! Thanks for chatting with me!"
echo
