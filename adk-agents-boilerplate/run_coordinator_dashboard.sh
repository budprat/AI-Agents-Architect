#!/bin/bash
# Launcher script for coordinator dashboard with WebSocket fixes

echo "🚀 Starting Coordinator Dashboard with WebSocket fixes..."
echo "This launcher includes fixes for cloud environments"
echo ""

# Check if ADK server is running
if ! curl -s http://localhost:8000 > /dev/null; then
    echo "❌ ADK server is not running!"
    echo "Please start it first with: adk api_server --port 8000 agents"
    exit 1
fi

echo "✅ ADK server is running"
echo ""

# Export WebSocket fix environment variables
export STREAMLIT_SERVER_ENABLE_WEBSOCKET_COMPRESSION=false
export STREAMLIT_SERVER_ENABLE_XSRF_PROTECTION=false
export STREAMLIT_BROWSER_GATHER_USAGE_STATS=false

# Run Streamlit with WebSocket fixes
echo "🌐 Starting Streamlit dashboard..."
echo "Access at: http://localhost:8501"
echo ""
echo "If you experience WebSocket issues, try the simple dashboard:"
echo "./run_simple_dashboard.sh"
echo ""

streamlit run coordinator_chat_dashboard.py \
  --server.port 8501 \
  --server.address 0.0.0.0 \
  --server.enableCORS false \
  --server.enableXsrfProtection false \
  --server.enableWebsocketCompression false \
  --browser.gatherUsageStats false