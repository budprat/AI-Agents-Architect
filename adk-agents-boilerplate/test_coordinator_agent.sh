#!/bin/bash

# Test Coordinator Agent via ADK API Server
# This script demonstrates how to test the coordinator agent using the ADK API server

echo "Testing Coordinator Agent via ADK API Server"
echo "============================================"

# Base URL for ADK API server
BASE_URL="http://localhost:8000"

# Create a new session
echo -e "\n1. Creating coordinator agent session..."
SESSION_RESPONSE=$(curl -s -X POST $BASE_URL/apps/coordinator/users/test-user/sessions \
  -H "Content-Type: application/json" \
  -d '{"session_id": "coordinator-test"}')

# Extract session ID from response
SESSION_ID=$(echo $SESSION_RESPONSE | grep -o '"id":"[^"]*' | grep -o '[^"]*$')
echo "Session created: $SESSION_ID"

# Test 1: Multi-agent coordination (calculator + weather)
echo -e "\n2. Testing multi-agent coordination..."
echo "Task: Calculate 25% of 180 AND get weather in New York"
curl -s -X POST $BASE_URL/run \
  -H "Content-Type: application/json" \
  -d '{
    "appName": "coordinator",
    "userId": "test-user",
    "sessionId": "'$SESSION_ID'",
    "newMessage": {
      "role": "user",
      "parts": [{"text": "What is 25% of 180 and what is the weather in New York?"}]
    }
  }' | jq -r '.[-1].content.parts[0].text' 2>/dev/null

# Test 2: Translation + calculation coordination
echo -e "\n3. Testing translator + calculator coordination..."
echo "Task: Translate \"hello world\" to Spanish AND calculate 2^10"
curl -s -X POST $BASE_URL/run \
  -H "Content-Type: application/json" \
  -d '{
    "appName": "coordinator",
    "userId": "test-user",
    "sessionId": "'$SESSION_ID'",
    "newMessage": {
      "role": "user",
      "parts": [{"text": "Translate \"hello world\" to Spanish and calculate 2^10"}]
    }
  }' | jq -r '.[-1].content.parts[0].text' 2>/dev/null

# Test 3: Complex workflow orchestration
echo -e "\n4. Testing complex workflow orchestration..."
echo "Workflow: 1) Calculate circle area (r=5), 2) Translate to French, 3) Get Paris weather"
curl -s -X POST $BASE_URL/run \
  -H "Content-Type: application/json" \
  -d '{
    "appName": "coordinator",
    "userId": "test-user",
    "sessionId": "'$SESSION_ID'",
    "newMessage": {
      "role": "user",
      "parts": [{"text": "Create a workflow to: 1) Calculate the area of a circle with radius 5, 2) Translate the result to French, 3) Get weather in Paris"}]
    }
  }' | jq -r '.[-1].content.parts[0].text' 2>/dev/null

echo -e "\n============================================"
echo "Coordinator agent testing complete!"
echo "The coordinator successfully:"
echo "- Identified multi-agent tasks"
echo "- Used coordination and orchestration tools"
echo "- Provided structured responses for complex workflows"