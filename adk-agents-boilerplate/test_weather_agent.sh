#!/bin/bash

# Test Weather Agent via ADK API Server
# This script demonstrates how to test the weather agent using the ADK API server

echo "Testing Weather Agent via ADK API Server"
echo "========================================"

# Base URL for ADK API server
BASE_URL="http://localhost:8000"

# Create a new session
echo -e "\n1. Creating weather agent session..."
SESSION_RESPONSE=$(curl -s -X POST $BASE_URL/apps/weather/users/test-user/sessions \
  -H "Content-Type: application/json" \
  -d '{"session_id": "weather-test"}')

# Extract session ID from response
SESSION_ID=$(echo $SESSION_RESPONSE | grep -o '"id":"[^"]*' | grep -o '[^"]*$')
echo "Session created: $SESSION_ID"

# Test 1: Current weather for New York
echo -e "\n2. Testing current weather lookup..."
echo "Location: New York"
curl -s -X POST $BASE_URL/run \
  -H "Content-Type: application/json" \
  -d '{
    "appName": "weather",
    "userId": "test-user",
    "sessionId": "'$SESSION_ID'",
    "newMessage": {
      "role": "user",
      "parts": [{"text": "Get weather for New York"}]
    }
  }' | jq -r '.[-1].content.parts[0].text' 2>/dev/null

# Test 2: 5-day forecast for London
echo -e "\n3. Testing weather forecast..."
echo "Location: London (5-day forecast)"
curl -s -X POST $BASE_URL/run \
  -H "Content-Type: application/json" \
  -d '{
    "appName": "weather",
    "userId": "test-user",
    "sessionId": "'$SESSION_ID'",
    "newMessage": {
      "role": "user",
      "parts": [{"text": "Get 5-day forecast for London"}]
    }
  }' | jq -r '.[-1].content.parts[0].text' 2>/dev/null

# Test 3: Current weather for Tokyo
echo -e "\n4. Testing weather for another city..."
echo "Location: Tokyo"
curl -s -X POST $BASE_URL/run \
  -H "Content-Type: application/json" \
  -d '{
    "appName": "weather",
    "userId": "test-user",
    "sessionId": "'$SESSION_ID'",
    "newMessage": {
      "role": "user",
      "parts": [{"text": "What is the weather like in Tokyo today?"}]
    }
  }' | jq -r '.[-1].content.parts[0].text' 2>/dev/null

echo -e "\n========================================"
echo "Weather agent testing complete!"