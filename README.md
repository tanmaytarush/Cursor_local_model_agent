# Free Local LLM for Cursor - Agentic Mode (M1 Pro 16GB)

Run AI coding assistance with **full agentic capabilities** (function calling, tool use, code editing) **completely free** on your M1 Pro.

## ✅ Setup Complete!

Your local LLM is ready to use. The Qwen 2.5 7B model has been downloaded and Ollama is running.

## 🎯 What is Agentic Mode?

Agentic mode allows the AI to:
- ✅ Use tools and functions
- ✅ Edit files directly
- ✅ Run commands
- ✅ Make multiple actions in sequence
- ✅ Work autonomously on complex tasks

## 🚀 Quick Start

### Start Ollama Server

```bash
./start_agentic.sh
```

Or manually:
```bash
ollama serve
```

### Configure Cursor for Agentic Mode

1. Open Cursor Settings (`Cmd + ,`)
2. Navigate to **Features → Models**
3. Enable **"Use Custom API"**
4. Set:
   - **Base URL**: `http://localhost:11434/v1`
   - **Model**: `qwen2.5:7b`
   - **API Key**: (leave empty)

5. **Important**: Make sure you're in **Agent Mode** (not Ask Mode)
   - Toggle in Cursor: Look for "Agent" vs "Ask" mode indicator
   - Agent mode enables function calling and tool use

6. Save and restart Cursor

## 🧪 Test the Setup

### Test 1: Verify Ollama is Running
```bash
curl http://localhost:11434/api/tags
```

### Test 2: Test the Model Directly
```bash
ollama run qwen2.5:7b "Hello, can you respond?"
```

### Test 3: Test OpenAI-Compatible API
```bash
curl http://localhost:11434/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "qwen2.5:7b",
    "messages": [{"role": "user", "content": "Say hello"}],
    "max_tokens": 50
  }'
```

## 📊 Model Information

- **Model**: `qwen2.5:7b`
- **Size**: ~4.7 GB
- **Quantization**: Q4_K_M (4-bit)
- **RAM Usage**: ~4-5 GB
- **Function Calling**: ✅ Supported
- **Speed**: ~5-10 tokens/second

## 🎯 Using Agentic Mode in Cursor

### Enable Agent Mode

1. In Cursor, look for the mode toggle (usually top-right)
2. Switch from "Ask" to "Agent" mode
3. The AI can now:
   - Edit files directly
   - Run terminal commands
   - Use multiple tools
   - Work on complex multi-step tasks

### Example Agentic Tasks

- "Refactor this entire codebase to use TypeScript"
- "Add authentication to this app"
- "Fix all linting errors in this project"
- "Create a complete REST API with tests"

## 🔧 Alternative: FastAPI Server (More Control)

If you want more control over function calling:

```bash
# 1. Activate virtual environment
source venv/bin/activate

# 2. Run server
python server.py
```

### Configure Cursor

- **Base URL**: `http://localhost:8000/v1`
- **Model**: `qwen2.5-7b`
- **API Key**: (leave empty)

## 🔍 Troubleshooting

### Ollama not running
```bash
# Check if running
ps aux | grep ollama

# Start if not running
ollama serve
```

### Cursor can't connect
1. Verify Ollama is running: `curl http://localhost:11434/api/tags`
2. Check Base URL: `http://localhost:11434/v1`
3. Check Model name: `qwen2.5:7b`
4. Restart Cursor after configuration changes

### Function calling not working
1. **Check you're in Agent Mode**: Look for "Agent" indicator in Cursor
2. Verify model supports functions: Qwen 2.5 models support function calling
3. Check Ollama is running: `ps aux | grep ollama`

### Out of memory
- Close other applications
- Check Activity Monitor for memory usage
- Model uses ~4-5GB RAM

### Slow responses
- Normal for 7B model: 5-10 tokens/second
- First response may be slower (model loading)
- Subsequent responses are faster

## 💡 Tips for Best Performance

1. **Start Ollama before Cursor**: Run `./start_agentic.sh` first
2. **Keep Ollama running**: Don't close the terminal running `ollama serve`
3. **Monitor memory**: Keep Activity Monitor open to watch RAM usage
4. **First run**: Model loading takes ~20 seconds (one-time per session)

## 🛑 Stop Server

```bash
# Find and kill Ollama
pkill ollama

# Or if you know the PID
kill <PID>
```

## 📈 Performance Expectations

- **Model loading**: ~20 seconds (first request)
- **Response speed**: 5-10 tokens/second
- **Function calling**: Slightly slower, but works reliably
- **Memory usage**: ~4-5GB RAM
- **Works offline**: Completely local

## ✅ Verification Checklist

- [x] Ollama installed
- [x] Qwen 2.5 7B model downloaded
- [x] Ollama server running
- [x] OpenAI-compatible API working
- [ ] Cursor configured (you need to do this)
- [ ] Agent mode enabled in Cursor (you need to do this)

## 💰 Cost: $0

Everything runs locally on your Mac. No API costs, no subscriptions, full agentic capabilities!

## 📝 Files

- `setup_ollama_agentic.sh` - Initial setup script
- `start_agentic.sh` - Quick start script
- `server.py` - FastAPI server (alternative)
- `requirements.txt` - Python dependencies

## 🎉 You're All Set!

Your local LLM is ready for agentic mode in Cursor. Just configure Cursor settings and switch to Agent mode!

