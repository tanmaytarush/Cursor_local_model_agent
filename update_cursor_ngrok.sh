#!/bin/bash

# Get ngrok URL from ngrok API
NGROK_URL=$(curl -s http://localhost:4040/api/tunnels 2>/dev/null | python3 -c "
import sys, json
try:
    data = json.load(sys.stdin)
    tunnels = data.get('tunnels', [])
    for tunnel in tunnels:
        if tunnel.get('proto') == 'https':
            print(tunnel.get('public_url', ''))
            break
except:
    pass
" 2>/dev/null)

if [ -z "$NGROK_URL" ]; then
    echo "❌ Could not get ngrok URL"
    echo "   Make sure ngrok is running: http://localhost:4040"
    exit 1
fi

CURSOR_BASE_URL="${NGROK_URL}/v1"
SETTINGS_FILE="$HOME/Library/Application Support/Cursor/User/settings.json"

echo "🔧 Updating Cursor settings with ngrok URL..."
echo "   Base URL: $CURSOR_BASE_URL"

# Backup settings
if [ -f "$SETTINGS_FILE" ]; then
    cp "$SETTINGS_FILE" "${SETTINGS_FILE}.backup"
fi

# Update settings using Python
python3 << PYTHON_SCRIPT
import json
import os

settings_file = "$SETTINGS_FILE"
base_url = "$CURSOR_BASE_URL"

# Read current settings
try:
    with open(settings_file, 'r') as f:
        settings = json.load(f)
except:
    settings = {}

# Update settings
settings["cursor.general.openAIBaseURL"] = base_url
settings["cursor.general.openAIModel"] = "qwen2.5-7b"
settings["cursor.general.openAIAPIKey"] = "local"
settings["cursor.general.openAIOverrideBaseURL"] = True
settings["cursor.general.useCustomAPI"] = True
settings["cursor.general.disableDefaultModel"] = True

# Write back
os.makedirs(os.path.dirname(settings_file), exist_ok=True)
with open(settings_file, 'w') as f:
    json.dump(settings, f, indent=2)

print("✅ Cursor settings updated!")
PYTHON_SCRIPT

if [ $? -eq 0 ]; then
    echo ""
    echo "✅ Configuration complete!"
    echo ""
    echo "📝 Next steps:"
    echo "   1. Restart Cursor completely (Cmd+Q, then reopen)"
    echo "   2. The model should now work!"
    echo ""
else
    echo "❌ Failed to update settings"
    exit 1
fi

