#!/bin/bash

echo "🚀 Starting Qwen Server with Ngrok Tunnel"
echo "=========================================="
echo ""

# Check if ngrok is installed
if ! command -v ngrok &> /dev/null; then
    echo "❌ ngrok is not installed"
    echo "   Install it from: https://ngrok.com/download"
    exit 1
fi

# Check if ngrok is authenticated
if ! ngrok config check &> /dev/null; then
    echo "⚠️  Ngrok is not authenticated"
    echo ""
    echo "📝 To authenticate ngrok:"
    echo "   1. Sign up at https://dashboard.ngrok.com/signup (free)"
    echo "   2. Get your authtoken from: https://dashboard.ngrok.com/get-started/your-authtoken"
    echo "   3. Run: ngrok config add-authtoken YOUR_AUTH_TOKEN"
    echo ""
    read -p "Do you want to authenticate now? (y/n) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        read -p "Enter your ngrok authtoken: " authtoken
        ngrok config add-authtoken "$authtoken"
        if [ $? -eq 0 ]; then
            echo "✅ Ngrok authenticated successfully!"
        else
            echo "❌ Authentication failed"
            exit 1
        fi
    else
        exit 1
    fi
fi

# Check if server is already running
if lsof -ti:8000 &> /dev/null; then
    echo "⚠️  Port 8000 is already in use"
    read -p "Kill existing process? (y/n) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        lsof -ti:8000 | xargs kill -9 2>/dev/null
        sleep 2
    else
        echo "Please stop the existing server first"
        exit 1
    fi
fi

# Check if ngrok is already running
if pgrep -f "ngrok http" &> /dev/null; then
    echo "⚠️  Ngrok tunnel is already running"
    read -p "Kill existing ngrok? (y/n) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        pkill -f "ngrok http"
        sleep 2
    fi
fi

# Activate virtual environment and start server
echo "📦 Starting Qwen server..."
cd "$(dirname "$0")"
source venv/bin/activate

# Start server in background
nohup python server.py > /tmp/qwen_server.log 2>&1 &
SERVER_PID=$!
echo "✅ Server started (PID: $SERVER_PID)"

# Wait for server to be ready
echo "⏳ Waiting for server to start..."
sleep 5

# Check if server is responding
if ! curl -s http://localhost:8000/health &> /dev/null; then
    echo "❌ Server failed to start. Check logs: /tmp/qwen_server.log"
    kill $SERVER_PID 2>/dev/null
    exit 1
fi

echo "✅ Server is ready!"
echo ""

# Start ngrok tunnel
echo "🌐 Starting ngrok tunnel..."
ngrok http 8000 --log=stdout > /tmp/ngrok.log 2>&1 &
NGROK_PID=$!
echo "✅ Ngrok started (PID: $NGROK_PID)"

# Wait for ngrok to be ready
echo "⏳ Waiting for ngrok tunnel..."
sleep 5

# Get ngrok URL
NGROK_URL=$(curl -s http://localhost:4040/api/tunnels | python3 -c "import sys, json; data = json.load(sys.stdin); print([t['public_url'] for t in data.get('tunnels', []) if t['proto'] == 'https'][0])" 2>/dev/null)

if [ -z "$NGROK_URL" ]; then
    echo "❌ Failed to get ngrok URL. Check ngrok status: http://localhost:4040"
    echo "   Or check logs: /tmp/ngrok.log"
    kill $SERVER_PID $NGROK_PID 2>/dev/null
    exit 1
fi

echo ""
echo "=========================================="
echo "✅ Setup Complete!"
echo "=========================================="
echo ""
echo "📋 Ngrok Public URL: $NGROK_URL"
echo ""
echo "📝 Configure Cursor:"
echo "   1. Open Cursor Settings (Cmd + ,)"
echo "   2. Go to Models"
echo "   3. Under 'Override OpenAI Base URL':"
echo "      - Toggle ON"
echo "      - Set URL: $NGROK_URL/v1"
echo "   4. Under 'OpenAI API Key':"
echo "      - Toggle ON"
echo "      - Enter: local (or any value)"
echo "   5. Model: qwen2.5-7b"
echo "   6. Restart Cursor"
echo ""
echo "🔍 Monitor:"
echo "   - Server logs: tail -f /tmp/qwen_server.log"
echo "   - Ngrok dashboard: http://localhost:4040"
echo ""
echo "🛑 To stop:"
echo "   - Press Ctrl+C or run: pkill -f 'python server.py' && pkill -f 'ngrok http'"
echo ""
echo "⚠️  Keep this terminal open to maintain the tunnel!"
echo ""

# Keep script running
wait

