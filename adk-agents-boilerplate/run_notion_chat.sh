#!/bin/bash
"""
Launch Script for Notion Agent Chat App

This script starts both the ADK API server and the Streamlit chat interface
for the Notion agent in the correct order.
"""

echo "🚀 Starting Notion Agent Chat Application"
echo "========================================"

# Check if required dependencies are available
echo "📦 Checking dependencies..."

# Check for Streamlit
if ! command -v streamlit &> /dev/null; then
    echo "❌ Streamlit not found. Installing..."
    pip install streamlit
fi

# Check for requests
python -c "import requests" 2>/dev/null || {
    echo "❌ Requests not found. Installing..."
    pip install requests
}

echo "✅ Dependencies checked"

# Function to check if ADK server is running
check_adk_server() {
    curl -s http://localhost:8000/apps > /dev/null 2>&1
    return $?
}

# Start ADK API server if not already running
echo "🔍 Checking ADK API server status..."
if check_adk_server; then
    echo "✅ ADK API server is already running"
else
    echo "🚀 Starting ADK API server..."
    # Start ADK server in background
    python scripts/run_adk_api_server.py &
    ADK_PID=$!
    
    # Wait for server to start
    echo "⏳ Waiting for ADK server to start..."
    for i in {1..30}; do
        if check_adk_server; then
            echo "✅ ADK API server started successfully"
            break
        fi
        sleep 1
        if [ $i -eq 30 ]; then
            echo "❌ ADK API server failed to start within 30 seconds"
            exit 1
        fi
    done
fi

# Wait a moment for the server to be fully ready
sleep 2

echo "🌐 Starting Streamlit chat interface..."
echo ""
echo "📋 Application Details:"
echo "   • ADK API Server: http://localhost:8000"
echo "   • Streamlit App: Will open automatically"
echo "   • Agent: Notion Agent (with all tools)"
echo ""
echo "💡 Tips:"
echo "   • Set NOTION_API_KEY environment variable for full functionality"
echo "   • Use the sidebar to monitor connection status"
echo "   • Try the quick action buttons for common tasks"
echo ""
echo "🔗 Opening Notion Agent Chat Interface..."

# Start Streamlit app
streamlit run notion_chat_app.py --server.port 8501 --server.address localhost --browser.gatherUsageStats false

# Cleanup function
cleanup() {
    echo ""
    echo "🛑 Shutting down services..."
    if [ ! -z "$ADK_PID" ]; then
        kill $ADK_PID 2>/dev/null
        echo "✅ ADK API server stopped"
    fi
    echo "✅ Streamlit app stopped"
    echo "👋 Goodbye!"
}

# Set trap to cleanup on script exit
trap cleanup EXIT