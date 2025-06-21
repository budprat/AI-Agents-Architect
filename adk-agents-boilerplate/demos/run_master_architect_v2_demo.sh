#!/bin/bash

# Master Architect V2.0 Production Demo Launcher

echo "🏗️ Master Architect V2.0 Production Demo"
echo "========================================"
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python -m venv venv
fi

# Activate virtual environment
echo "🔄 Activating virtual environment..."
source venv/bin/activate 2>/dev/null || . venv/Scripts/activate 2>/dev/null

# Install/upgrade required packages
echo "📚 Installing required packages..."
pip install --upgrade streamlit plotly pandas

# Check if port 8501 is available
if lsof -Pi :8501 -sTCP:LISTEN -t >/dev/null 2>&1 ; then
    echo "⚠️  Port 8501 is already in use. Killing existing process..."
    kill $(lsof -Pi :8501 -sTCP:LISTEN -t) 2>/dev/null
    sleep 2
fi

# Launch the demo
echo ""
echo "🚀 Launching Master Architect V2.0 Demo..."
echo "==========================================="
echo ""
echo "📍 Demo will open at: http://localhost:8501"
echo "📍 Press Ctrl+C to stop the demo"
echo ""

# Run the demo
streamlit run demos/master_architect_v2_demo.py \
    --server.port=8501 \
    --server.address=localhost \
    --server.headless=true \
    --browser.serverAddress=localhost \
    --browser.gatherUsageStats=false \
    --theme.primaryColor="#667eea" \
    --theme.backgroundColor="#f5f7fa" \
    --theme.secondaryBackgroundColor="#ffffff" \
    --theme.textColor="#262730"