#!/bin/bash

echo "🏗️ Starting Master Architect V2.0 Conversational Demo..."
echo "=================================================="
echo ""
echo "This is the FIXED version that:"
echo "✅ Uses real AgentDispatcher with keyword mappings"
echo "✅ Shows actual agent recommendations based on your input"
echo "✅ Provides conversational interface for agent creation"
echo "✅ Displays confidence scores and analysis metrics"
echo ""
echo "Starting on port 8501..."
echo ""

# Run the fixed conversational demo
streamlit run master_architect_v2_conversational_demo_fixed.py --server.port 8501 --server.headless true