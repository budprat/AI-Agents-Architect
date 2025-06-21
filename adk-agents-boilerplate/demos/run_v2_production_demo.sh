#!/bin/bash

# Master Architect V2.0 Production Demo Launcher
# Complete demo showcasing ALL V2.0 capabilities

echo "🏗️  Master Architect V2.0 Production Demo"
echo "==========================================="
echo ""
echo "🚀 Launching comprehensive demo with ALL V2.0 features:"
echo "   ✅ Emotional Intelligence & Adaptive Conversation"
echo "   ✅ Smart Agent Recommendations (24 Universal Agents)"
echo "   ✅ Sacred Continuity Enforcement"
echo "   ✅ Enhanced Safety & Ethical Scaffolding"
echo "   ✅ Dynamic Output Formatting (12+ formats)"
echo "   ✅ Visual Progress Tracking"
echo "   ✅ Real-time WebSocket Updates"
echo "   ✅ Comprehensive Analytics Dashboard"
echo ""

# Set environment variables
export STREAMLIT_THEME_BASE="light"
export STREAMLIT_THEME_PRIMARY_COLOR="#667eea"
export STREAMLIT_THEME_BACKGROUND_COLOR="#f5f7fa"
export STREAMLIT_THEME_SECONDARY_BACKGROUND_COLOR="#ffffff"
export STREAMLIT_THEME_TEXT_COLOR="#262730"
export STREAMLIT_BROWSER_GATHER_USAGE_STATS="false"
export STREAMLIT_SERVER_PORT="8502"
export STREAMLIT_SERVER_ADDRESS="localhost"

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python -m venv venv
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate 2>/dev/null || . venv/Scripts/activate 2>/dev/null

# Install/upgrade required packages
echo "📚 Installing required packages..."
pip install --quiet --upgrade streamlit plotly pandas numpy

# Check if all V2.0 components exist
echo "🔍 Verifying V2.0 components..."
components=(
    "conversation_tone_manager.py"
    "agent_recommendation_simulation.py"
    "sacred_continuity_enforcement.py"
    "enhanced_safety_ethical_scaffolding.py"
    "visual_conversation_progress_tracker.py"
    "enhanced_output_format_engine.py"
)

missing_components=()
for component in "${components[@]}"; do
    if [ ! -f "../$component" ]; then
        missing_components+=("$component")
    fi
done

if [ ${#missing_components[@]} -gt 0 ]; then
    echo "⚠️  Warning: Some V2.0 components are missing:"
    for component in "${missing_components[@]}"; do
        echo "   - $component"
    done
    echo ""
    echo "The demo will run with limited functionality."
    echo "Run the complete implementation script to install all components."
    echo ""
fi

# Create custom Streamlit config
mkdir -p .streamlit
cat > .streamlit/config.toml << EOF
[theme]
base = "light"
primaryColor = "#667eea"
backgroundColor = "#f5f7fa"
secondaryBackgroundColor = "#ffffff"
textColor = "#262730"
font = "sans serif"

[server]
port = 8502
address = "localhost"
headless = true
runOnSave = true

[browser]
gatherUsageStats = false

[runner]
fastReruns = true
EOF

# Launch the demo
echo ""
echo "🌟 Starting Master Architect V2.0 Production Demo..."
echo "📍 URL: http://localhost:8502"
echo ""
echo "Press Ctrl+C to stop the demo"
echo ""

# Run Streamlit with the production demo
streamlit run master_architect_v2_production_demo.py \
    --server.port 8502 \
    --server.address localhost \
    --theme.base light \
    --theme.primaryColor "#667eea" \
    --browser.gatherUsageStats false