#!/bin/bash

# Test Data Analysis Agent via ADK API Server
# This script demonstrates how to test the data analysis agent using the ADK API server

echo "Testing Data Analysis Agent via ADK API Server"
echo "============================================="

# Base URL for ADK API server
BASE_URL="http://localhost:8000"

# Create a new session
echo -e "\n1. Creating data analysis session..."
SESSION_RESPONSE=$(curl -s -X POST $BASE_URL/apps/data_analysis/users/test-user/sessions \
  -H "Content-Type: application/json" \
  -d '{"session_id": "data-analysis-test"}')

# Extract session ID from response
SESSION_ID=$(echo $SESSION_RESPONSE | grep -o '"id":"[^"]*' | grep -o '[^"]*$')
echo "Session created: $SESSION_ID"

# Test 1: Basic statistical analysis
echo -e "\n2. Testing basic statistical analysis..."
echo "Data: [10, 20, 30, 40, 50, 60, 70, 80, 90, 100]"
curl -s -X POST $BASE_URL/run \
  -H "Content-Type: application/json" \
  -d '{
    "appName": "data_analysis",
    "userId": "test-user",
    "sessionId": "'$SESSION_ID'",
    "newMessage": {
      "role": "user",
      "parts": [{"text": "Analyze this data: [10, 20, 30, 40, 50, 60, 70, 80, 90, 100]"}]
    }
  }' | jq -r '.[-1].content.parts[0].text' 2>/dev/null | head -15

# Test 2: Outlier detection
echo -e "\n3. Testing outlier detection..."
echo "Data: [1, 2, 3, 4, 5, 100, 6, 7, 8, 9]"
curl -s -X POST $BASE_URL/run \
  -H "Content-Type: application/json" \
  -d '{
    "appName": "data_analysis",
    "userId": "test-user",
    "sessionId": "'$SESSION_ID'",
    "newMessage": {
      "role": "user",
      "parts": [{"text": "Find outliers in this data: [1, 2, 3, 4, 5, 100, 6, 7, 8, 9]"}]
    }
  }' | jq -r '.[-1].content.parts[0].text' 2>/dev/null | head -15

# Test 3: Complex data analysis
echo -e "\n4. Testing complex data analysis with quarterly revenue..."
echo "Data: {\"Q1\": [100, 120, 140], \"Q2\": [150, 160, 180], \"Q3\": [200, 220, 240], \"Q4\": [280, 300, 320]}"
curl -s -X POST $BASE_URL/run \
  -H "Content-Type: application/json" \
  -d '{
    "appName": "data_analysis",
    "userId": "test-user",
    "sessionId": "'$SESSION_ID'",
    "newMessage": {
      "role": "user",
      "parts": [{"text": "Analyze quarterly revenue growth: {\"Q1\": [100, 120, 140], \"Q2\": [150, 160, 180], \"Q3\": [200, 220, 240], \"Q4\": [280, 300, 320]}"}]
    }
  }' | jq -r '.[-1].content.parts[0].text' 2>/dev/null | head -20

echo -e "\n============================================="
echo "Data analysis agent testing complete!"