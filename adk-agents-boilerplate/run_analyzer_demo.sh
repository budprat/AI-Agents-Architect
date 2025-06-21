#!/bin/bash

echo "🏗️ Starting Master Architect V2.0 Agent Analyzer..."
echo "=================================================="
echo ""
echo "This demo shows proper keyword-based agent selection:"
echo "✅ Analyzes prompts and selects multiple relevant agents"
echo "✅ Shows which keywords triggered each agent"
echo "✅ Generates ADK orchestration config"
echo "✅ Works exactly as you requested"
echo ""
echo "Starting on port 8502..."
echo ""

# Run the analyzer demo
streamlit run master_architect_v2_conversational_analyzer.py --server.port 8502 --server.headless true