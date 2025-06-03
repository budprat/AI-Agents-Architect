#!/bin/bash
# ADK API Server Startup Script
# 
# This script starts all agents using Google ADK's api_server command.
# It validates the environment and starts the server with proper configuration.

set -e  # Exit on any error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Script directory
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"

echo -e "${BLUE}🚀 Starting ADK API Server${NC}"
echo "=================================================="

# Check if .env file exists
if [ ! -f "$PROJECT_ROOT/.env" ]; then
    echo -e "${YELLOW}⚠️  No .env file found${NC}"
    echo "Creating from template..."
    
    if [ -f "$PROJECT_ROOT/.env.adk.template" ]; then
        cp "$PROJECT_ROOT/.env.adk.template" "$PROJECT_ROOT/.env"
        echo -e "${GREEN}✅ Created .env from template${NC}"
        echo -e "${YELLOW}⚠️  Please edit .env file with your API keys before continuing${NC}"
        exit 1
    else
        echo -e "${RED}❌ No .env template found. Run setup first:${NC}"
        echo "   python scripts/setup_adk_integration.py"
        exit 1
    fi
fi

# Load environment variables
if [ -f "$PROJECT_ROOT/.env" ]; then
    export $(cat "$PROJECT_ROOT/.env" | grep -v ^# | xargs)
fi

# Default values
ADK_HOST=${ADK_HOST:-"0.0.0.0"}
ADK_PORT=${ADK_PORT:-8000}
ADK_LOG_LEVEL=${ADK_LOG_LEVEL:-"info"}
AGENTS_DIRECTORY=${AGENTS_DIRECTORY:-"agents"}

# Check required environment variables
if [ -z "$GOOGLE_API_KEY" ]; then
    echo -e "${RED}❌ GOOGLE_API_KEY not set${NC}"
    echo "Please set GOOGLE_API_KEY in your .env file"
    exit 1
fi

echo -e "${GREEN}✅ Environment variables loaded${NC}"

# Check if adk command is available
if ! command -v adk &> /dev/null; then
    echo -e "${RED}❌ 'adk' command not found${NC}"
    echo "Please install Google ADK:"
    echo "   pip install google-adk"
    echo ""
    echo "Or run the Python version:"
    echo "   python scripts/run_adk_api_server.py"
    exit 1
fi

echo -e "${GREEN}✅ ADK command available${NC}"

# Check agents directory
AGENTS_PATH="$PROJECT_ROOT/$AGENTS_DIRECTORY"
if [ ! -d "$AGENTS_PATH" ]; then
    echo -e "${RED}❌ Agents directory not found: $AGENTS_PATH${NC}"
    exit 1
fi

echo -e "${GREEN}✅ Agents directory found: $AGENTS_PATH${NC}"

# Check for agent.py files
agent_count=0
for agent_dir in "$AGENTS_PATH"/*/; do
    if [ -d "$agent_dir" ]; then
        agent_name=$(basename "$agent_dir")
        if [ "$agent_name" != "__pycache__" ] && [ -f "$agent_dir/agent.py" ]; then
            echo -e "${GREEN}  ✓${NC} $agent_name"
            ((agent_count++))
        elif [ "$agent_name" != "__pycache__" ]; then
            echo -e "${YELLOW}  ⚠️${NC} $agent_name (missing agent.py)"
        fi
    fi
done

if [ $agent_count -eq 0 ]; then
    echo -e "${RED}❌ No valid agents found${NC}"
    echo "Run setup script: python scripts/setup_adk_integration.py"
    exit 1
fi

echo -e "${GREEN}✅ Found $agent_count valid agents${NC}"

# Build ADK command
ADK_CMD="adk api_server"
ADK_CMD="$ADK_CMD --port $ADK_PORT"
ADK_CMD="$ADK_CMD --host $ADK_HOST"
ADK_CMD="$ADK_CMD --log-level $ADK_LOG_LEVEL"

# Add session database if configured
if [ -n "$ADK_SESSION_DB_URL" ]; then
    ADK_CMD="$ADK_CMD --session-db-url $ADK_SESSION_DB_URL"
fi

# Add agents directory (use module name, not full path)
ADK_CMD="$ADK_CMD $AGENTS_DIRECTORY"

echo ""
echo "=================================================="
echo -e "${BLUE}🔧 ADK Configuration:${NC}"
echo "   Host: $ADK_HOST"
echo "   Port: $ADK_PORT"
echo "   Log Level: $ADK_LOG_LEVEL"
echo "   Agents Directory: $AGENTS_PATH"
echo "   Valid Agents: $agent_count"
if [ -n "$ADK_SESSION_DB_URL" ]; then
    echo "   Session DB: $ADK_SESSION_DB_URL"
fi
echo ""
echo -e "${BLUE}🚀 Starting ADK API Server...${NC}"
echo "   Command: $ADK_CMD"
echo ""
echo "=================================================="
echo -e "${GREEN}ADK API Server is starting...${NC}"
echo -e "${YELLOW}Press Ctrl+C to stop${NC}"
echo "=================================================="
echo ""

# Trap Ctrl+C
trap 'echo -e "\n${YELLOW}👋 Stopping ADK API Server...${NC}"; exit 0' INT

# Start ADK server
cd "$PROJECT_ROOT"
exec $ADK_CMD