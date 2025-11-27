#!/usr/bin/env python3
"""Test script to verify Cursor can connect to the local server"""

import requests
import json

BASE_URL = "http://localhost:8000/v1"
MODEL = "qwen2.5-7b"
API_KEY = "local"

print("🔍 Testing Cursor Connection to Local Server")
print("=" * 50)

# Test 1: Health check
print("\n1. Testing /health endpoint...")
try:
    response = requests.get(f"{BASE_URL.replace('/v1', '')}/health")
    print(f"   ✅ Status: {response.status_code}")
    print(f"   Response: {json.dumps(response.json(), indent=2)}")
except Exception as e:
    print(f"   ❌ Error: {e}")

# Test 2: List models
print("\n2. Testing /v1/models endpoint...")
try:
    headers = {"Authorization": f"Bearer {API_KEY}"} if API_KEY else {}
    response = requests.get(f"{BASE_URL}/models", headers=headers)
    print(f"   ✅ Status: {response.status_code}")
    data = response.json()
    print(f"   Models found: {len(data.get('data', []))}")
    for model in data.get('data', []):
        print(f"   - {model.get('id')}")
except Exception as e:
    print(f"   ❌ Error: {e}")

# Test 3: Get specific model
print(f"\n3. Testing /v1/models/{MODEL} endpoint...")
try:
    headers = {"Authorization": f"Bearer {API_KEY}"} if API_KEY else {}
    response = requests.get(f"{BASE_URL}/models/{MODEL}", headers=headers)
    print(f"   ✅ Status: {response.status_code}")
    print(f"   Model ID: {response.json().get('id')}")
except Exception as e:
    print(f"   ❌ Error: {e}")

# Test 4: Chat completion (what Cursor actually uses)
print(f"\n4. Testing /v1/chat/completions endpoint...")
try:
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {API_KEY}" if API_KEY else ""
    }
    payload = {
        "model": MODEL,
        "messages": [{"role": "user", "content": "Hello"}],
        "max_tokens": 10
    }
    response = requests.post(f"{BASE_URL}/chat/completions", 
                           headers=headers, 
                           json=payload)
    print(f"   ✅ Status: {response.status_code}")
    result = response.json()
    print(f"   Model: {result.get('model')}")
    print(f"   Response: {result.get('choices', [{}])[0].get('message', {}).get('content', 'N/A')}")
except Exception as e:
    print(f"   ❌ Error: {e}")

print("\n" + "=" * 50)
print("✅ All tests complete!")
print("\n📋 Cursor Configuration:")
print(f"   Base URL: {BASE_URL}")
print(f"   Model: {MODEL}")
print(f"   API Key: {API_KEY if API_KEY else '(empty)'}")

