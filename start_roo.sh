#!/bin/bash

echo "🚀 Starting Roo Agent with Qwen..."
echo ""

# Check if server is running
if curl -s http://localhost:8000/health > /dev/null 2>&1; then
    echo "✅ Qwen server is running"
else
    echo "⚠️  Qwen server is not running"
    echo "   Starting server in background..."
    cd "$(dirname "$0")"
    source venv/bin/activate
    python server.py > /tmp/server.log 2>&1 &
    SERVER_PID=$!
    echo "   Server PID: $SERVER_PID"
    echo "   Waiting for server to be ready..."
    sleep 10
    
    # Check if server is ready
    if curl -s http://localhost:8000/health > /dev/null 2>&1; then
        echo "✅ Server is ready!"
    else
        echo "❌ Server failed to start. Check /tmp/server.log"
        exit 1
    fi
fi

echo ""
echo "📋 Usage:"
echo "   python roo_agent.py '<your task>'"
echo ""
echo "📝 Examples:"
echo "   python roo_agent.py 'Create a hello world Python script'"
echo "   python roo_agent.py 'List all Python files in the current directory'"
echo "   python roo_agent.py 'Read server.py and summarize what it does'"
echo ""

# If task provided, run it
if [ $# -gt 0 ]; then
    cd "$(dirname "$0")"
    source venv/bin/activate
    python roo_agent.py "$@"
else
    echo "💡 Provide a task to run Roo Agent, or use it interactively"
fi

