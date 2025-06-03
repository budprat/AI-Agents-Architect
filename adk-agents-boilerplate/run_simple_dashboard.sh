#!/bin/bash

# Simple Coordinator Chat Dashboard Launcher
# This version is optimized for cloud environments with WebSocket issues

echo "🚀 Starting Simple Coordinator Chat Dashboard..."
echo "=============================================="

# Check if ADK server is running
echo "Checking ADK API server status..."
if curl -s http://localhost:8000 >/dev/null 2>&1; then
    echo "✅ ADK API server is accessible"
else
    echo "❌ ADK API server not accessible"
    echo "Please ensure the ADK server is running and accessible"
fi

# Start simple Streamlit dashboard with cloud-friendly settings
echo ""
echo "🎯 Starting simple dashboard (cloud-optimized)..."
echo "Dashboard will be available on port 8501"
echo "Press Ctrl+C to stop the dashboard"
echo ""

# Export environment variables for WebSocket fix
export STREAMLIT_SERVER_ENABLE_WEBSOCKET_COMPRESSION=false
export STREAMLIT_SERVER_ENABLE_XSRF_PROTECTION=false
export STREAMLIT_BROWSER_GATHER_USAGE_STATS=false

# Run with minimal WebSocket dependency
streamlit run coordinator_chat_simple.py \
  --server.port 8501 \
  --server.address 0.0.0.0 \
  --server.headless true \
  --server.enableCORS false \
  --server.enableXsrfProtection false \
  --browser.gatherUsageStats false