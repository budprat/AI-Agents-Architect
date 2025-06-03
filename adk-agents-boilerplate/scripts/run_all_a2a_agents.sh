#!/bin/bash

# Script to run all agents with proper A2A protocol compliance

echo "Starting all agents with A2A protocol..."

# Kill any existing agent processes
pkill -f "run_a2a_agent.py" 2>/dev/null
pkill -f "run_agent.py" 2>/dev/null

# Start each agent on a different port with A2A protocol
echo "Starting Calculator agent (A2A) on port 8001..."
python scripts/run_a2a_agent.py calculator --port 8001 --streaming &

echo "Starting Weather agent (A2A) on port 8002..."
python scripts/run_a2a_agent.py weather --port 8002 --streaming &

echo "Starting Translator agent (A2A) on port 8003..."
python scripts/run_a2a_agent.py translator --port 8003 --streaming &

echo "Starting Coordinator agent (A2A) on port 8004..."
python scripts/run_a2a_agent.py coordinator --port 8004 --streaming &

echo "Starting Router agent (A2A) on port 8005..."
python scripts/run_a2a_agent.py router --port 8005 --streaming &

echo "Starting Vision agent (A2A) on port 8006..."
python scripts/run_a2a_agent.py vision --port 8006 --streaming &

echo "Starting Web Research agent (A2A) on port 8007..."
python scripts/run_a2a_agent.py web_research --port 8007 --streaming &

echo "Starting Data Analysis agent (A2A) on port 8008..."
python scripts/run_a2a_agent.py data_analysis --port 8008 --streaming &

echo "All A2A agents started!"
echo ""
echo "A2A Protocol Endpoints:"
echo "Calculator Agent:"
echo "  Health:        http://localhost:8001/health"
echo "  Metadata:      http://localhost:8001/.well-known/agent.json"
echo "  Message Send:  http://localhost:8001/message/send"
echo "  Message Stream: http://localhost:8001/message/stream"
echo "  Tasks Get:     http://localhost:8001/tasks/get"
echo "  Tasks Cancel:  http://localhost:8001/tasks/cancel"
echo ""
echo "Weather Agent:"
echo "  Health:        http://localhost:8002/health"
echo "  Metadata:      http://localhost:8002/.well-known/agent.json"
echo "  Message Send:  http://localhost:8002/message/send"
echo "  Message Stream: http://localhost:8002/message/stream"
echo ""
echo "Translator Agent:"
echo "  Health:        http://localhost:8003/health"
echo "  Metadata:      http://localhost:8003/.well-known/agent.json"
echo "  Message Send:  http://localhost:8003/message/send"
echo "  Message Stream: http://localhost:8003/message/stream"
echo ""
echo "Coordinator Agent:"
echo "  Health:        http://localhost:8004/health"
echo "  Metadata:      http://localhost:8004/.well-known/agent.json"
echo "  Message Send:  http://localhost:8004/message/send"
echo "  Message Stream: http://localhost:8004/message/stream"
echo ""
echo "To stop all agents, run: pkill -f 'run_a2a_agent.py'"
echo ""
echo "Test the A2A protocol with:"
echo "curl -X POST http://localhost:8001/message/send \\"
echo "  -H \"Content-Type: application/json\" \\"
echo "  -d '{\"jsonrpc\":\"2.0\",\"id\":\"test-123\",\"method\":\"message/send\",\"params\":{\"message\":{\"parts\":[{\"contentType\":\"text\",\"content\":\"Calculate 2 + 2\"}]}}}'"