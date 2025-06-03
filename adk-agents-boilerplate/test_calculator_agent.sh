#!/bin/bash

# Test Calculator Agent via ADK API Server
# This script demonstrates how to test the calculator agent using the ADK API server

echo "Testing Calculator Agent via ADK API Server"
echo "=========================================="

# Base URL for ADK API server
BASE_URL="http://localhost:8000"

# Create a new session
echo -e "\n1. Creating calculator session..."
SESSION_RESPONSE=$(curl -s -X POST $BASE_URL/apps/calculator/users/test-user/sessions \
  -H "Content-Type: application/json" \
  -d '{"session_id": "calc-test-new"}')

# Extract session ID from response
SESSION_ID=$(echo $SESSION_RESPONSE | grep -o '"id":"[^"]*' | grep -o '[^"]*$')
echo "Session created: $SESSION_ID"

# Test 1: Basic arithmetic
echo -e "\n2. Testing basic arithmetic (25 * 15 + 100)..."
curl -X POST $BASE_URL/run \
  -H "Content-Type: application/json" \
  -d '{
    "appName": "calculator",
    "userId": "test-user",
    "sessionId": "'$SESSION_ID'",
    "newMessage": {
      "role": "user",
      "parts": [{"text": "Calculate 25 * 15 + 100"}]
    }
  }' | jq -r '.[-1].content.parts[0].text' 2>/dev/null || echo "Response received"

# Test 2: Square root
echo -e "\n3. Testing square root (sqrt(144))..."
curl -X POST $BASE_URL/run \
  -H "Content-Type: application/json" \
  -d '{
    "appName": "calculator",
    "userId": "test-user",
    "sessionId": "'$SESSION_ID'",
    "newMessage": {
      "role": "user",
      "parts": [{"text": "What is the square root of 144?"}]
    }
  }' | jq -r '.[-1].content.parts[0].text' 2>/dev/null || echo "Response received"

# Test 3: Trigonometric functions
echo -e "\n4. Testing trigonometric functions (sin(90) + cos(0) + tan(45))..."
curl -X POST $BASE_URL/run \
  -H "Content-Type: application/json" \
  -d '{
    "appName": "calculator",
    "userId": "test-user",
    "sessionId": "'$SESSION_ID'",
    "newMessage": {
      "role": "user",
      "parts": [{"text": "Calculate sin(90) + cos(0) + tan(45)"}]
    }
  }' | jq -r '.[-1].content.parts[0].text' 2>/dev/null || echo "Response received"

echo -e "\n=========================================="
echo "Calculator agent testing complete!"