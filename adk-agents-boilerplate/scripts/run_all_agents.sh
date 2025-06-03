#!/bin/bash

# Script to run all agents in the background

echo "Starting all agents..."

# Kill any existing agent processes
pkill -f "run_agent.py" 2>/dev/null

# Start each agent on a different port
echo "Starting Calculator agent on port 8001..."
python scripts/run_agent.py calculator --port 8001 &

echo "Starting Weather agent on port 8002..."
python scripts/run_agent.py weather --port 8002 &

echo "Starting Translator agent on port 8003..."
python scripts/run_agent.py translator --port 8003 &

echo "Starting Coordinator agent on port 8004..."
python scripts/run_agent.py coordinator --port 8004 &

echo "Starting Router agent on port 8005..."
python scripts/run_agent.py router --port 8005 &

echo "Starting Vision agent on port 8006..."
python scripts/run_agent.py vision --port 8006 &

echo "Starting Web Research agent on port 8007..."
python scripts/run_agent.py web_research --port 8007 &

echo "Starting Data Analysis agent on port 8008..."
python scripts/run_agent.py data_analysis --port 8008 &

echo "All agents started!"
echo ""
echo "Agent URLs:"
echo "  Calculator:     http://localhost:8001"
echo "  Weather:        http://localhost:8002"
echo "  Translator:     http://localhost:8003"
echo "  Coordinator:    http://localhost:8004"
echo "  Router:         http://localhost:8005"
echo "  Vision:         http://localhost:8006"
echo "  Web Research:   http://localhost:8007"
echo "  Data Analysis:  http://localhost:8008"
echo ""
echo "To stop all agents, run: pkill -f 'run_agent.py'"