# Setting Up Qwen with Ngrok for Cursor

This guide will help you set up a free ngrok tunnel to expose your local Qwen server to Cursor.

## 🚀 Quick Start

### Option 1: Automated Setup (Recommended)

1. **Start the server with ngrok:**
   ```bash
   ./start_with_ngrok.sh
   ```

2. **In a new terminal, update Cursor settings:**
   ```bash
   ./update_cursor_ngrok.sh
   ```

3. **Restart Cursor** (Cmd+Q, then reopen)

### Option 2: Manual Setup

#### Step 1: Start the Qwen Server

```bash
source venv/bin/activate
python server.py
```

Keep this terminal open.

#### Step 2: Start Ngrok Tunnel

In a **new terminal**, run:

```bash
ngrok http 8000
```

You'll see output like:
```
Forwarding  https://abc123.ngrok-free.app -> http://localhost:8000
```

Copy the `https://` URL (not the http:// one).

#### Step 3: Update Cursor Settings

1. Open Cursor Settings (Cmd + ,)
2. Go to **Models**
3. Under **"Override OpenAI Base URL"**:
   - Toggle **ON**
   - Enter: `https://YOUR-NGROK-URL.ngrok-free.app/v1`
   - (Replace `YOUR-NGROK-URL` with your actual ngrok URL)
4. Under **"OpenAI API Key"**:
   - Toggle **ON**
   - Enter: `local` (or any value)
5. Make sure **qwen2.5-7b** model is enabled
6. **Restart Cursor** (Cmd+Q, then reopen)

## 🔍 Verify Setup

### Check Server Status
```bash
curl http://localhost:8000/health
```

### Check Ngrok Status
Open in browser: http://localhost:4040

### Test Ngrok URL
```bash
curl https://YOUR-NGROK-URL.ngrok-free.app/health
```

## 📝 Important Notes

1. **Free Ngrok Limitations:**
   - URL changes each time you restart ngrok (unless you have a paid plan)
   - You'll need to update Cursor settings if the URL changes
   - Rate limits may apply

2. **Keep Terminals Open:**
   - Keep both the server terminal and ngrok terminal running
   - Closing them will break the connection

3. **Security:**
   - Your local server is now publicly accessible via the ngrok URL
   - Only share the URL with trusted parties
   - The server doesn't require authentication, so be careful

## 🛑 Stopping the Setup

1. Stop ngrok: Press `Ctrl+C` in the ngrok terminal
2. Stop server: Press `Ctrl+C` in the server terminal, or:
   ```bash
   pkill -f "python server.py"
   ```

## 🔧 Troubleshooting

### Ngrok not authenticated
```bash
# Get your authtoken from: https://dashboard.ngrok.com/get-started/your-authtoken
ngrok config add-authtoken YOUR_AUTH_TOKEN
```

### Can't get ngrok URL
- Check ngrok dashboard: http://localhost:4040
- Make sure ngrok is running: `ps aux | grep ngrok`

### Cursor still shows error
- Make sure you're using the `https://` URL (not `http://`)
- Make sure the URL ends with `/v1`
- Restart Cursor completely
- Check server logs: `tail -f /tmp/qwen_server.log`

### Server not starting
- Check if port 8000 is in use: `lsof -i :8000`
- Check server logs: `cat /tmp/qwen_server.log`

## 📚 Additional Resources

- [Ngrok Documentation](https://ngrok.com/docs)
- [Ngrok Dashboard](https://dashboard.ngrok.com)
- [Free Ngrok Account](https://dashboard.ngrok.com/signup)

