# ADK API Server Integration Guide

Complete guide for running all agents with Google ADK's `adk api_server` command.

## 🎯 Overview

This guide shows how to run all agents in the codebase using Google ADK's official `adk api_server` command. Every agent has been made compatible with ADK's expected structure and can be discovered and managed by the ADK server.

## 🏗️ Architecture

```
Google ADK API Server
├── Agent Discovery (/.well-known/agent.json)
├── Agent Loading (agents/*/agent.py with root_agent)
├── Request Routing (JSON-RPC 2.0)
├── Session Management
└── Response Handling

Agents Structure:
agents/
├── calculator/agent.py     → root_agent (CalculatorAgent)
├── weather/agent.py        → root_agent (WeatherAgent)  
├── translator/agent.py     → root_agent (TranslatorAgent)
├── coordinator/agent.py    → root_agent (CoordinatorAgent)
├── router/agent.py         → root_agent (RouterAgent)
├── data_analysis/agent.py  → root_agent (DataAnalysisAgent)
├── web_research/agent.py   → root_agent (WebResearchAgent)
├── vision/agent.py         → root_agent (VisionAgent)
└── */enhanced_agent.py     → Enhanced versions with DSPy
```

## 🚀 Quick Start

### 1. Setup and Installation

```bash
# 1. Run the ADK integration setup
python scripts/setup_adk_integration.py

# 2. Configure environment variables
cp .env.adk.template .env
# Edit .env with your API keys

# 3. Test ADK compatibility
python scripts/test_adk_compatibility.py

# 4. Start ADK API Server
./scripts/run_adk_api_server.sh
```

### 2. Manual Setup

If you prefer manual setup:

```bash
# Install ADK (if available)
pip install google-adk

# Or install dependencies manually
pip install fastapi uvicorn pydantic python-dotenv

# Set environment variables
export GOOGLE_API_KEY="your_api_key_here"
export ADK_PORT=8000
export ADK_HOST="0.0.0.0"

# Run ADK server
adk api_server --port 8000 --host 0.0.0.0 agents/
```

## ⚙️ Configuration

### Environment Variables

Required:
```bash
# Core ADK Settings
GOOGLE_API_KEY=your_google_api_key_here    # Required
ADK_HOST=0.0.0.0                           # Server host
ADK_PORT=8000                              # Server port
ADK_LOG_LEVEL=INFO                         # Log level

# Agent Settings
GOOGLE_MODEL=gemini-1.5-flash              # Default model
MODEL_TEMPERATURE=0.7                      # Model temperature
MODEL_MAX_TOKENS=1000                      # Max tokens
```

Optional:
```bash
# Additional API Keys
OPENWEATHERMAP_API_KEY=your_weather_key    # For weather agent
GOOGLE_PROJECT_ID=your_project_id          # For Google Cloud

# Performance Settings
ADK_WORKERS=1                              # Worker processes
MAX_CONCURRENT_TASKS=10                    # Concurrent tasks
PARALLEL_EXECUTION=true                    # Parallel execution

# Storage Settings
ADK_SESSION_DB_URL=sqlite:///sessions.db   # Session persistence
ADK_ARTIFACT_STORAGE=memory                # Artifact storage
```

### Agent Discovery Configuration

```bash
# Agent Management
AGENTS_DIRECTORY=agents                    # Agents directory
ENABLED_AGENTS=calculator,weather,translator,coordinator,router,data_analysis,web_research,vision
DISCOVERY_MODE=auto                        # Discovery mode
```

## 🤖 Available Agents

### Core Agents

| Agent | Description | Capabilities |
|-------|-------------|--------------|
| **Calculator** | Mathematical computations | Arithmetic, algebra, calculus, statistics |
| **Weather** | Weather information | Current conditions, forecasts, alerts |
| **Translator** | Multi-language translation | 100+ languages, context-aware |
| **Coordinator** | Legacy multi-agent orchestration | Task coordination, parallel execution |

### Advanced Agents

| Agent | Description | Capabilities |
|-------|-------------|--------------|
| **Router** | Intelligent request routing | Complexity analysis, parallel execution |
| **Data Analysis** | Statistical analysis and insights | Statistics, visualization, predictions |
| **Web Research** | Web scraping and research | Content extraction, analysis, crawling |
| **Vision** | Multi-modal image processing | OCR, object detection, document analysis |

### Enhanced Agents

Enhanced versions with DSPy optimization:
- `data_analysis/enhanced_agent.py` - DSPy-optimized data analysis
- `calculator/enhanced_agent.py` - Advanced mathematical capabilities

## 📡 ADK API Endpoints

Once started, the ADK server exposes these endpoints:

### Core ADK Endpoints
```
GET  /.well-known/agent.json     # Agent discovery
POST /message/send                # Send message (JSON-RPC 2.0)
POST /message/stream              # Streaming responses
GET  /tasks/get?task_id=<id>      # Task status
POST /tasks/cancel                # Cancel task
GET  /health                      # Health check
```

### Agent-Specific Endpoints
Each agent is automatically discoverable and accessible through the ADK server's routing system.

## 🧪 Testing Agents

### 1. Test All Agents
```bash
# Run comprehensive compatibility test
python scripts/test_adk_compatibility.py
```

### 2. Test Individual Agents

```bash
# Test calculator agent
curl -X POST http://localhost:8000/message/send \\
  -H "Content-Type: application/json" \\
  -d '{
    "jsonrpc": "2.0",
    "id": "test-1",
    "method": "message/send",
    "params": {
      "message": {
        "parts": [{
          "contentType": "text",
          "content": "Calculate 25% of 180"
        }]
      },
      "agent": "calculator"
    }
  }'

# Test weather agent
curl -X POST http://localhost:8000/message/send \\
  -H "Content-Type: application/json" \\
  -d '{
    "jsonrpc": "2.0",
    "id": "test-2",
    "method": "message/send",
    "params": {
      "message": {
        "parts": [{
          "contentType": "text",
          "content": "What is the weather in New York?"
        }]
      },
      "agent": "weather"
    }
  }'
```

### 3. Test with Python Client

```python
import httpx
import asyncio

async def test_adk_agents():
    async with httpx.AsyncClient() as client:
        # Test calculator
        calc_request = {
            "jsonrpc": "2.0",
            "id": "calc-test",
            "method": "message/send",
            "params": {
                "message": {
                    "parts": [{
                        "contentType": "text",
                        "content": "What is the square root of 144?"
                    }]
                },
                "agent": "calculator"
            }
        }
        
        response = await client.post(
            "http://localhost:8000/message/send",
            json=calc_request
        )
        
        print("Calculator Response:")
        print(response.json())

asyncio.run(test_adk_agents())
```

## 🔄 Startup Methods

### Method 1: Bash Script (Recommended)
```bash
./scripts/run_adk_api_server.sh
```

### Method 2: Python Script
```bash
python scripts/run_adk_api_server.py
```

### Method 3: Direct ADK Command
```bash
adk api_server --port 8000 --host 0.0.0.0 agents/
```

### Method 4: With Session Persistence
```bash
adk api_server \\
  --port 8000 \\
  --session-db-url sqlite:///adk_sessions.db \\
  agents/
```

## 🔧 Advanced Configuration

### Custom Agent Selection

Run only specific agents:
```bash
# Edit ENABLED_AGENTS in .env
ENABLED_AGENTS=calculator,weather,data_analysis

# Or use ADK's agent filtering (if supported)
adk api_server --agents calculator,weather agents/
```

### Performance Tuning

```bash
# High-performance setup
ADK_WORKERS=4
MAX_CONCURRENT_TASKS=20
PARALLEL_EXECUTION=true
ENABLE_STREAMING=true

# Production settings
ADK_SESSION_DB_URL=postgresql://user:pass@localhost/adk_db
ADK_ARTIFACT_STORAGE=gcs
REDIS_URL=redis://localhost:6379/0
```

### Development vs Production

**Development:**
```bash
ADK_LOG_LEVEL=DEBUG
ENABLE_SESSION=true
ENABLE_ARTIFACTS=true
ADK_SESSION_DB_URL=sqlite:///dev_sessions.db
```

**Production:**
```bash
ADK_LOG_LEVEL=WARNING
AUTH_ENABLED=true
AUTH_SECRET_KEY=your_secret_key
RATE_LIMIT=1000
ADK_SESSION_DB_URL=postgresql://prod_db
```

## 📊 Monitoring and Management

### Health Checks
```bash
# Server health
curl http://localhost:8000/health

# Agent discovery
curl http://localhost:8000/.well-known/agent.json
```

### Logs
```bash
# ADK server logs (if using systemd/docker)
journalctl -u adk-server -f

# Or direct output when running manually
./scripts/run_adk_api_server.sh
```

### Metrics
The ADK server provides built-in metrics for:
- Request counts per agent
- Response times
- Error rates
- Session statistics

## 🐛 Troubleshooting

### Common Issues

**1. `adk` command not found**
```bash
pip install google-adk
# Or use alternative method:
python scripts/run_adk_api_server.py
```

**2. Agent not discovered**
```bash
# Check agent.py exists and has root_agent
ls agents/*/agent.py
grep -r "root_agent" agents/
```

**3. Import errors**
```bash
# Check dependencies
python scripts/test_adk_compatibility.py
```

**4. Environment configuration**
```bash
# Validate environment
python config/adk_config.py
```

### Debug Mode

```bash
# Enable debug logging
export ADK_LOG_LEVEL=DEBUG
./scripts/run_adk_api_server.sh

# Test agent imports manually
python -c "
import sys
sys.path.append('.')
from agents.calculator.agent import root_agent
print(f'Agent: {root_agent.name}')
"
```

### Performance Issues

```bash
# Increase resources
export ADK_WORKERS=4
export MAX_CONCURRENT_TASKS=20

# Use database for sessions
export ADK_SESSION_DB_URL=sqlite:///sessions.db

# Enable Redis caching
export REDIS_URL=redis://localhost:6379/0
```

## 🚀 Production Deployment

### Docker Deployment

```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY . .

RUN pip install -r requirements.txt
RUN python scripts/setup_adk_integration.py

EXPOSE 8000

CMD ["./scripts/run_adk_api_server.sh"]
```

### Kubernetes Deployment

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: adk-agents
spec:
  replicas: 3
  selector:
    matchLabels:
      app: adk-agents
  template:
    metadata:
      labels:
        app: adk-agents
    spec:
      containers:
      - name: adk-server
        image: adk-agents:latest
        ports:
        - containerPort: 8000
        env:
        - name: GOOGLE_API_KEY
          valueFrom:
            secretKeyRef:
              name: adk-secrets
              key: google-api-key
        - name: ADK_PORT
          value: "8000"
```

## 📋 Summary

✅ **All agents are now compatible with `adk api_server`**  
✅ **Each agent exposes a `root_agent` variable**  
✅ **Automated setup and configuration scripts**  
✅ **Comprehensive testing and validation**  
✅ **Production-ready deployment options**  

### Key Commands

```bash
# Setup
python scripts/setup_adk_integration.py

# Test
python scripts/test_adk_compatibility.py

# Run
./scripts/run_adk_api_server.sh

# Or direct ADK command
adk api_server --port 8000 agents/
```

The entire codebase is now fully compatible with Google ADK's `adk api_server` command while maintaining backward compatibility with existing A2A protocol implementations.