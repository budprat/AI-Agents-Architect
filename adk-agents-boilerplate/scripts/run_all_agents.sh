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

echo "All agents started!"
echo ""
echo "Agent URLs:"
echo "  Calculator: http://localhost:8001"
echo "  Weather:    http://localhost:8002"
echo "  Translator: http://localhost:8003"
echo "  Coordinator: http://localhost:8004"
echo ""
echo "To stop all agents, run: pkill -f 'run_agent.py'"