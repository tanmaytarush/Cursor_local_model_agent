#!/bin/bash

echo "🔧 Cursor Configuration Helper"
echo "=============================="
echo ""

# Find Cursor settings file
SETTINGS_FILE="$HOME/Library/Application Support/Cursor/User/settings.json"

if [ ! -f "$SETTINGS_FILE" ]; then
    echo "❌ Cursor settings file not found at:"
    echo "   $SETTINGS_FILE"
    echo ""
    echo "💡 Try opening Cursor and going to Settings first"
    echo "   This will create the settings file"
    exit 1
fi

echo "✅ Found settings file: $SETTINGS_FILE"
echo ""

# Backup original
cp "$SETTINGS_FILE" "$SETTINGS_FILE.backup"
echo "📦 Backup created: $SETTINGS_FILE.backup"
echo ""

# Check if settings already exist
if grep -q "openAIBaseURL" "$SETTINGS_FILE"; then
    echo "⚠️  OpenAI settings already exist in settings.json"
    echo "   Current settings:"
    grep -A 2 "openAI" "$SETTINGS_FILE" | head -10
    echo ""
    read -p "Do you want to update them? (y/n) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        echo "Skipping update. Edit manually if needed."
        exit 0
    fi
fi

echo "📝 Adding Cursor configuration..."
echo ""

# Read current settings
CURRENT_SETTINGS=$(cat "$SETTINGS_FILE")

# Check if it's valid JSON (has opening brace)
if [[ ! "$CURRENT_SETTINGS" =~ ^\{ ]]; then
    echo "⚠️  Settings file doesn't start with {, creating new one"
    CURRENT_SETTINGS="{}"
fi

# Use Python to safely merge JSON
python3 << PYTHON_SCRIPT
import json
import sys
import os

settings_file = "$SETTINGS_FILE"

# Read current settings
try:
    with open(settings_file, 'r') as f:
        settings = json.load(f)
except:
    settings = {}

# Add/update settings
settings["cursor.general.openAIBaseURL"] = "http://localhost:11434/v1"
settings["cursor.general.openAIModel"] = "qwen2.5:7b"
settings["cursor.general.openAIAPIKey"] = ""

# Write back
with open(settings_file, 'w') as f:
    json.dump(settings, f, indent=4)

print("✅ Settings updated successfully!")
PYTHON_SCRIPT

if [ $? -eq 0 ]; then
    echo ""
    echo "✅ Configuration complete!"
    echo ""
    echo "📋 Settings added:"
    echo "   - Base URL: http://localhost:11434/v1"
    echo "   - Model: qwen2.5:7b"
    echo "   - API Key: (empty)"
    echo ""
    echo "🔄 Please restart Cursor for changes to take effect"
    echo ""
    echo "🧪 Test the setup:"
    echo "   ./test_setup.sh"
else
    echo "❌ Failed to update settings"
    echo "   Please edit manually: $SETTINGS_FILE"
fi
