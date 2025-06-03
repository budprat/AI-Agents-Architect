#!/bin/bash

# Coordinator Agent Chat Dashboard Launcher
# This script starts the Streamlit dashboard for chatting with the coordinator agent

echo "🚀 Starting Coordinator Agent Chat Dashboard..."
echo "=============================================="

# Check if ADK server is running
echo "Checking ADK API server status..."
if curl -s http://localhost:8000/health >/dev/null 2>&1; then
    echo "✅ ADK API server is running on port 8000"
else
    echo "❌ ADK API server not found on port 8000"
    echo "Please start the ADK server first:"
    echo "   adk api_server --port 8000 agents"
    echo ""
    echo "Would you like to start the dashboard anyway? (y/n)"
    read -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        echo "Exiting..."
        exit 1
    fi
fi

# Start Streamlit dashboard
echo ""
echo "🎯 Starting Streamlit dashboard..."
echo "Dashboard will open at: http://localhost:8501"
echo "Press Ctrl+C to stop the dashboard"
echo ""

# Fix WebSocket issues in cloud environments
export STREAMLIT_SERVER_ENABLE_WEBSOCKET_COMPRESSION=false
export STREAMLIT_SERVER_ENABLE_XSRF_PROTECTION=false

streamlit run coordinator_chat_dashboard.py \
  --server.port 8501 \
  --server.address 0.0.0.0 \
  --server.enableCORS false \
  --server.enableXsrfProtection false \
  --server.enableWebsocketCompression false