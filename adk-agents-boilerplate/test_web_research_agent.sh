#!/bin/bash

# Test Web Research Agent via ADK API Server
# This script demonstrates how to test the web research agent using the ADK API server

echo "Testing Web Research Agent via ADK API Server"
echo "============================================="

# Base URL for ADK API server
BASE_URL="http://localhost:8000"

# Create a new session
echo -e "\n1. Creating web research session..."
SESSION_RESPONSE=$(curl -s -X POST $BASE_URL/apps/web_research/users/test-user/sessions \
  -H "Content-Type: application/json" \
  -d '{"session_id": "web-research-test"}')

# Extract session ID from response
SESSION_ID=$(echo $SESSION_RESPONSE | grep -o '"id":"[^"]*' | grep -o '[^"]*$')
echo "Session created: $SESSION_ID"

# Test 1: Web search
echo -e "\n2. Testing web search functionality..."
echo "Query: 'Search for Python tutorials'"
curl -s -X POST $BASE_URL/run \
  -H "Content-Type: application/json" \
  -d '{
    "appName": "web_research",
    "userId": "test-user",
    "sessionId": "'$SESSION_ID'",
    "newMessage": {
      "role": "user",
      "parts": [{"text": "Search for Python tutorials"}]
    }
  }' | jq -r '.[-1].content.parts[0].text' 2>/dev/null | head -10

# Test 2: URL analysis
echo -e "\n3. Testing URL analysis functionality..."
echo "URL: https://python.org"
curl -s -X POST $BASE_URL/run \
  -H "Content-Type: application/json" \
  -d '{
    "appName": "web_research",
    "userId": "test-user",
    "sessionId": "'$SESSION_ID'",
    "newMessage": {
      "role": "user",
      "parts": [{"text": "Analyze the URL https://python.org"}]
    }
  }' | jq -r '.[-1].content.parts[0].text' 2>/dev/null | head -10

# Test 3: Topic research
echo -e "\n4. Testing topic research functionality..."
echo "Topic: 'machine learning frameworks'"
curl -s -X POST $BASE_URL/run \
  -H "Content-Type: application/json" \
  -d '{
    "appName": "web_research",
    "userId": "test-user",
    "sessionId": "'$SESSION_ID'",
    "newMessage": {
      "role": "user",
      "parts": [{"text": "Research machine learning frameworks"}]
    }
  }' | jq -r '.[-1].content.parts[0].text' 2>/dev/null | head -15

echo -e "\n============================================="
echo "Web research agent testing complete!"