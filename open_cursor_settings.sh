#!/bin/bash
# Quick script to open Cursor settings.json file

SETTINGS_FILE="$HOME/Library/Application Support/Cursor/User/settings.json"

echo "🔧 Opening Cursor User Settings..."
echo "📁 File: $SETTINGS_FILE"
echo ""

if [ -f "$SETTINGS_FILE" ]; then
    # Try to open with Cursor
    open -a Cursor "$SETTINGS_FILE" 2>/dev/null || code "$SETTINGS_FILE" 2>/dev/null || {
        echo "⚠️  Could not open with Cursor automatically"
        echo ""
        echo "📋 Manual steps:"
        echo "1. Press Cmd + Shift + P"
        echo "2. Type: 'Preferences: Open User Settings (JSON)'"
        echo "3. Press Enter"
        echo ""
        echo "Or copy this path and open it manually:"
        echo "$SETTINGS_FILE"
    }
else
    echo "❌ Settings file not found at:"
    echo "$SETTINGS_FILE"
    echo ""
    echo "💡 The file will be created when you first open Cursor Settings"
fi

