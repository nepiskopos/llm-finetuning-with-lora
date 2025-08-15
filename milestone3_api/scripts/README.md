# 🤖 AI Assistant Scripts

**Simple scripts to manage your AI assistant - perfect for non-technical users!**

These scripts make it easy to start, use, and stop your AI assistant without needing to understand complex technical details. Think of them as remote controls for your AI - just press a button and it works!

## 🎯 What These Scripts Do

These scripts help you:
- ✅ **Check if everything is ready** - Verify your setup
- 🚀 **Start your AI assistant** - Get your AI running
- 💬 **Chat with your AI** - Have conversations
- 🛑 **Stop your AI** - Free up computer resources
- ⚡ **Choose performance** - CPU (universal) or GPU (faster)

## 🚀 Quick Start

### **Windows Users**
```cmd
# Check if everything is set up correctly
scripts\windows\check.bat

# Start your AI assistant (CPU - works on any computer)
scripts\windows\run-cpu.bat

# Start your AI assistant (GPU - faster, requires NVIDIA GPU)
scripts\windows\run-gpu.bat

# Chat with your AI (CPU)
scripts\windows\chat.bat

# Chat with your AI (GPU)
scripts\windows\chat-gpu.bat

# Stop your AI assistant
scripts\windows\stop-cpu.bat
```

### **Mac/Linux Users**
```bash
# Make scripts executable (first time only)
chmod +x scripts/unix/*.sh

# Check if everything is set up correctly
./scripts/unix/check.sh

# Start your AI assistant (CPU - works on any computer)
./scripts/unix/run-cpu.sh

# Start your AI assistant (GPU - faster, requires NVIDIA GPU)
./scripts/unix/run-gpu.sh

# Chat with your AI (CPU)
./scripts/unix/chat.sh

# Chat with your AI (GPU)
./scripts/unix/chat-gpu.sh

# Stop your AI assistant
./scripts/unix/stop-cpu.sh
```

## 📋 What Each Script Does

### **check.sh/bat** - System Setup Check
**What it does**: Makes sure your computer is ready to run your AI assistant.
- ✅ Checks if Docker is installed and running
- ✅ Verifies all necessary files are present
- ✅ Confirms AI model files are available
- ✅ Tests basic connectivity

**When to use**: Run this first to make sure everything is set up correctly.

**Example output**:
```
========================================
🔍 Checking Your AI Setup
========================================

✅ Docker is ready!
✅ AI model files found!
✅ All requirements met!

🎉 Your system is ready to run your AI!
```

### **run-cpu.sh/bat** - Start Your AI Assistant (CPU)
**What it does**: Starts your AI assistant using CPU processing.
- 🚀 Starts your AI assistant in the background
- 🔧 Automatically sets up configuration files
- ⏳ Waits for your AI to be ready
- ✅ Confirms everything is working
- 💻 Uses CPU processing (works on all computers)

**When to use**: Run this when you want to start using your AI on any computer.

**Example output**:
```
========================================
🚀 Starting Your AI Assistant (CPU)
========================================

✅ Docker is ready!
🔧 Setting up your AI...
🚀 Starting your AI assistant...
⏳ Your AI is starting up...
✅ Your AI is ready to chat!

💬 To start chatting: scripts\windows\chat.bat
🌐 Web interface: http://localhost:8000/docs
```

### **run-gpu.sh/bat** - Start Your AI Assistant (GPU)
**What it does**: Starts your AI assistant using GPU acceleration for faster responses.
- 🚀 Starts your AI assistant with GPU acceleration
- 🔧 Automatically sets up configuration files
- ⏳ Waits for your AI to be ready
- ✅ Confirms everything is working
- 🎮 Uses GPU processing (much faster, requires NVIDIA GPU)

**When to use**: Run this when you have an NVIDIA GPU and want faster AI responses.

**Example output**:
```
========================================
🚀 Starting Your AI Assistant (GPU)
========================================

✅ Docker is ready!
✅ NVIDIA Docker is available!
🔧 Setting up your AI...
🚀 Starting your AI assistant with GPU acceleration...
✅ Your AI is ready to chat with GPU acceleration!

💬 To start chatting: scripts\windows\chat-gpu.bat
🌐 Web interface: http://localhost:8001/docs
```

### **chat.sh/bat** - Chat with Your AI (CPU)
**What it does**: Opens a chat interface to talk with your AI running on CPU.
- 💬 Interactive chat with your AI
- 🤖 Real-time responses
- 💡 Built-in help commands
- 👋 Easy to exit
- 💻 Connects to CPU service (port 8000)

**When to use**: Run this after starting your AI with `run-cpu.sh/bat`.

**Example interaction**:
```
========================================
💬 Chat with Your AI Assistant (CPU)
========================================

✅ Your AI is ready to chat!

You: Hello! How are you today?
🤖 AI: Hello! I'm doing great, thank you for asking! I'm here and ready to help you with whatever you need. How can I assist you today?

You: Can you write a short story?
🤖 AI: Of course! Here's a short story for you...

You: quit
👋 Goodbye! Thanks for chatting with me!
```

### **chat-gpu.sh/bat** - Chat with Your AI (GPU)
**What it does**: Opens a chat interface to talk with your AI running on GPU.
- 💬 Interactive chat with your AI
- 🤖 Real-time responses (faster with GPU)
- 💡 Built-in help commands
- 👋 Easy to exit
- 🎮 Connects to GPU service (port 8001)

**When to use**: Run this after starting your AI with `run-gpu.sh/bat`.

### **stop-cpu.sh/bat** - Stop Your AI Assistant (CPU)
**What it does**: Stops your AI assistant to free up computer resources.
- 🛑 Gracefully stops your AI assistant
- 🧹 Cleans up resources
- ✅ Confirms your AI is stopped

**When to use**: Run this when you're done using your AI.

**Example output**:
```
========================================
🛑 Stopping Your AI Assistant
========================================

🛑 Stopping AI services...
🧹 Cleaning up resources...
✅ Your AI assistant has been stopped!

💡 To start again: scripts\windows\run-cpu.bat
```

## 🎯 Simple Workflow

### **CPU Version (Works on all computers)**
1. **Check Setup**: `./scripts/unix/check.sh` (or `scripts\windows\check.bat`)
2. **Start Your AI**: `./scripts/unix/run-cpu.sh` (or `scripts\windows\run-cpu.bat`)
3. **Chat with Your AI**: `./scripts/unix/chat.sh` (or `scripts\windows\chat.bat`)
4. **Stop Your AI**: `./scripts/unix/stop-cpu.sh` (or `scripts\windows\stop-cpu.bat`)

### **GPU Version (Faster, requires NVIDIA GPU)**
1. **Check Setup**: `./scripts/unix/check.sh` (or `scripts\windows\check.bat`)
2. **Start Your AI**: `./scripts/unix/run-gpu.sh` (or `scripts\windows\run-gpu.bat`)
3. **Chat with Your AI**: `./scripts/unix/chat-gpu.sh` (or `scripts\windows\chat-gpu.bat`)
4. **Stop Your AI**: `./scripts/unix/stop-gpu.sh` (or `scripts\windows\stop-gpu.bat`)

## 💬 Chat Commands

When chatting with the AI, you can use these commands:
- `help` - Show available commands
- `quit`, `exit`, or `bye` - End the conversation
- `clear` - Clear the screen

**Example help output**:
```
Available commands:
  help     - Show this help message
  quit     - End the conversation
  exit     - End the conversation
  bye      - End the conversation
  clear    - Clear the screen
```

## 🌐 Web Interface

Once the AI service is running, you can also access it through your web browser:
- **CPU Web Interface**: http://localhost:8000/docs
- **GPU Web Interface**: http://localhost:8001/docs
- **Health Check**: http://localhost:8000/health (CPU) or http://localhost:8001/health (GPU)

The web interface provides:
- 📖 **Interactive API documentation**
- 🧪 **Test your AI directly in the browser**
- 📊 **See API responses and performance**
- 🔧 **Advanced configuration options**

## 🚨 Troubleshooting

### **Common Issues**

**"Docker is not running"**
- **Solution**: Start Docker Desktop
- **How**: Open Docker Desktop application
- **Wait**: Let it fully load before trying again

**"Your AI is not running"**
- **Solution**: Start the AI service first
- **How**: Run `run-cpu.bat/sh` or `run-gpu.bat/sh`
- **Wait**: First startup takes 1-2 minutes

**"NVIDIA Docker is not available"**
- **Solution**: Install NVIDIA Docker runtime
- **Alternative**: Use the CPU version instead
- **How**: Install NVIDIA drivers and Docker runtime

**"Permission denied" (Mac/Linux)**
- **Solution**: Make scripts executable
- **How**: Run `chmod +x scripts/unix/*.sh`

**"AI model files not found"**
- **Solution**: Complete Milestone 2 first
- **Check**: Make sure you have trained your AI model

### **Getting Help**
- **Run the check script** to diagnose issues
- **Make sure Docker Desktop is running**
- **Check that you're in the project root directory**
- **Read error messages carefully** - they often contain helpful information

## 📁 Script Files

### **Unix Scripts** (`unix/`)
- `check.sh` - System setup verification
- `run-cpu.sh` - Start your AI assistant (CPU)
- `run-gpu.sh` - Start your AI assistant (GPU)
- `chat.sh` - Chat with your AI (CPU)
- `chat-gpu.sh` - Chat with your AI (GPU)
- `stop-cpu.sh` - Stop your AI assistant (CPU)
- `stop-gpu.sh` - Stop your AI assistant (GPU)

### **Windows Scripts** (`windows/`)
- `check.bat` - System setup verification
- `run-cpu.bat` - Start your AI assistant (CPU)
- `run-gpu.bat` - Start your AI assistant (GPU)
- `chat.bat` - Chat with your AI (CPU)
- `chat-gpu.bat` - Chat with your AI (GPU)
- `stop-cpu.bat` - Stop your AI assistant (CPU)
- `stop-gpu.bat` - Stop your AI assistant (GPU)

## 🎉 Benefits of These Scripts

### **Easy to Use**
- **Simple names** - `check`, `run-cpu`, `run-gpu`, `chat`, `chat-gpu`, `stop-cpu`, `stop-gpu`
- **Clear instructions** - Each script tells you what it's doing
- **Helpful messages** - Friendly, informative output
- **No complex options** - Just run the script and it works

### **Comprehensive**
- **Complete workflow** - From setup to usage to cleanup
- **Multiple options** - CPU and GPU versions
- **Error handling** - Helpful error messages and solutions
- **Cross-platform** - Works on Windows, Mac, and Linux

### **User-Friendly**
- **Self-explanatory names** - You know what each script does
- **Integrated functionality** - Scripts handle setup automatically
- **Consistent interface** - Similar patterns across all scripts
- **Helpful guidance** - Clear instructions and troubleshooting

## 🔧 Advanced Users

The scripts are designed to be simple and user-friendly. If you need more advanced features:

- **GPU Support**: Use `run-gpu.sh/bat` for GPU acceleration
- **Custom Configuration**: Edit the `.env` file in the `docker/` directory
- **API Integration**: Use the web interface at http://localhost:8000/docs (CPU) or http://localhost:8001/docs (GPU)
- **Docker Commands**: Run `docker-compose` commands directly in the `docker/` directory

For most users, the simple scripts above are all you need!

## 🏆 Success Indicators

### **You're Successfully Using the Scripts When:**
- ✅ **Check script** shows everything is ready
- ✅ **Start script** launches your AI without errors
- ✅ **Chat script** connects and responds to messages
- ✅ **Stop script** cleanly shuts down the service
- ✅ **Web interface** loads in your browser

### **What You Can Do**
- **Start your AI** with a single command
- **Chat naturally** through the command line
- **Access web interface** for advanced features
- **Stop cleanly** when you're done
- **Switch between CPU and GPU** as needed

---

**Ready to use your AI? Start with the Quick Start section above!** 🤖
