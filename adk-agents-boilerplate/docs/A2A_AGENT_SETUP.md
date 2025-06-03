# Running Data Analysis Agent with A2A Protocol

## 🎯 Understanding the Architecture

### Correct Setup: ADK Server + A2A Agents

```
┌─────────────────────────┐                    ┌─────────────────────────┐
│   Google ADK Server     │                    │   A2A Agents (This Repo)│
│   (Orchestrator)        │  <─── HTTP ──────> │   - Calculator          │
│                         │    A2A Protocol     │   - Weather             │
│   Runs separately!      │                    │   - Data Analysis       │
│   (NOT in this repo)    │                    │   - etc.                │
└─────────────────────────┘                    └─────────────────────────┘
```

**Key Points:**
- This repository contains **A2A-compliant agents** (the workers)
- The **ADK Server** (orchestrator) runs separately and is NOT included
- Communication happens via **A2A protocol** (JSON-RPC 2.0 over HTTP)

## 🚀 Quick Start (Without Google ADK)

### Option 1: Simple A2A Agent (No Dependencies)

```bash
# 1. Navigate to project
cd /home/user/adk/adk-agents-boilerplate

# 2. Create virtual environment
python -m venv a2a_env
source a2a_env/bin/activate

# 3. Install minimal dependencies
pip install fastapi uvicorn pandas numpy

# 4. Run the data analysis agent with A2A protocol
python run_a2a_agent_simple.py --port 8003

# Agent is now running with A2A protocol on port 8003!
```

### Option 2: Fix and Run Original Scripts

If you want to use the original scripts but get `ModuleNotFoundError: No module named 'google.adk'`:

```bash
# Install mock Google ADK (for testing without Google Cloud)
pip install google-cloud-aiplatform  # Provides some Google Cloud APIs

# Or create mock modules
python scripts/run_a2a_agent_standalone.py data_analysis --port 8003
```

## 📡 A2A Protocol Endpoints

Once your agent is running, it exposes these standard A2A endpoints:

### 1. Agent Discovery
```bash
curl http://localhost:8003/.well-known/agent.json
```

Response:
```json
{
  "name": "data_analysis",
  "description": "Data analysis agent with statistical capabilities",
  "version": "1.0.0",
  "protocol_version": "1.0",
  "capabilities": ["data_processing", "statistical_analysis", ...],
  "endpoints": {
    "base_url": "http://localhost:8003",
    "message_send": "/message/send",
    "message_stream": "/message/stream",
    "tasks_get": "/tasks/get",
    "tasks_cancel": "/tasks/cancel"
  }
}
```

### 2. Send Message (Main Endpoint)
```bash
curl -X POST http://localhost:8003/message/send \
  -H "Content-Type: application/json" \
  -d '{
    "jsonrpc": "2.0",
    "id": "req-001",
    "method": "message/send",
    "params": {
      "message": {
        "parts": [{
          "contentType": "text",
          "content": "Analyze this sales data: [100, 120, 150, 130, 160]"
        }]
      },
      "session_id": "session-123"
    }
  }'
```

Response:
```json
{
  "jsonrpc": "2.0",
  "id": "req-001",
  "result": {
    "task": {
      "id": "task-uuid",
      "status": "completed",
      "message": {...},
      "response": {
        "parts": [{
          "contentType": "text",
          "content": "📊 Data Analysis Results...\n\nSummary Statistics:\n..."
        }]
      }
    }
  }
}
```

### 3. Get Task Status
```bash
curl "http://localhost:8003/tasks/get?task_id=task-uuid"
```

### 4. Cancel Task
```bash
curl -X POST http://localhost:8003/tasks/cancel \
  -H "Content-Type: application/json" \
  -d '{"task_id": "task-uuid"}'
```

## 🧪 Testing the A2A Agent

### Test 1: Basic Analysis
```bash
curl -X POST http://localhost:8003/message/send \
  -H "Content-Type: application/json" \
  -d '{
    "jsonrpc": "2.0",
    "id": "test-1",
    "params": {
      "message": {
        "parts": [{
          "contentType": "text",
          "content": "Analyze this data: [10, 20, 30, 40, 50]"
        }]
      }
    }
  }'
```

### Test 2: Complex Data Analysis
```bash
curl -X POST http://localhost:8003/message/send \
  -H "Content-Type: application/json" \
  -d '{
    "jsonrpc": "2.0",
    "id": "test-2",
    "params": {
      "message": {
        "parts": [{
          "contentType": "json",
          "content": "[{\"month\": \"Jan\", \"sales\": 10000}, {\"month\": \"Feb\", \"sales\": 12000}, {\"month\": \"Mar\", \"sales\": 15000}]"
        }, {
          "contentType": "text",
          "content": "Perform statistical analysis and identify trends"
        }]
      }
    }
  }'
```

### Test 3: With Python Client
```python
import httpx
import asyncio
import json

async def test_a2a_agent():
    async with httpx.AsyncClient() as client:
        # Test A2A message send
        request = {
            "jsonrpc": "2.0",
            "id": "python-test-1",
            "method": "message/send",
            "params": {
                "message": {
                    "parts": [{
                        "contentType": "text",
                        "content": "Analyze quarterly revenue: [250000, 280000, 320000, 350000]"
                    }]
                }
            }
        }
        
        response = await client.post(
            "http://localhost:8003/message/send",
            json=request
        )
        
        result = response.json()
        print(json.dumps(result, indent=2))

asyncio.run(test_a2a_agent())
```

## 🔧 Integrating with ADK Server

To use these agents with a Google ADK Server:

### Step 1: Configure ADK Server
The ADK Server needs to know about your A2A agents. Configure it with:

```yaml
# adk-server-config.yaml (example)
agents:
  - name: data_analysis
    endpoint: http://localhost:8003
    protocol: a2a
    capabilities:
      - statistical_analysis
      - data_visualization
    
  - name: calculator
    endpoint: http://localhost:8001
    protocol: a2a
    
  - name: weather
    endpoint: http://localhost:8002
    protocol: a2a
```

### Step 2: Run Multiple Agents
```bash
# Terminal 1: Calculator Agent
python run_a2a_agent_simple.py --port 8001

# Terminal 2: Weather Agent  
python run_a2a_agent_simple.py --port 8002

# Terminal 3: Data Analysis Agent
python run_a2a_agent_simple.py --port 8003
```

### Step 3: ADK Server Routes Requests
The ADK Server will:
1. Receive user requests
2. Determine which agent(s) to use
3. Send A2A protocol messages to agents
4. Aggregate responses
5. Return results to user

## 🐛 Troubleshooting

### Error: No module named 'google.adk'
**Problem**: The original scripts require Google ADK SDK  
**Solution**: Use `run_a2a_agent_simple.py` which doesn't require Google ADK

### Error: Port already in use
**Solution**: Use a different port
```bash
python run_a2a_agent_simple.py --port 8004
```

### Error: ModuleNotFoundError
**Solution**: Install required dependencies
```bash
pip install fastapi uvicorn pandas numpy
```

### Testing Connection
```bash
# Check if agent is running
curl http://localhost:8003/health

# Check A2A discovery
curl http://localhost:8003/.well-known/agent.json
```

## 📊 Production Deployment

### Docker Deployment
```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY . .

RUN pip install fastapi uvicorn pandas numpy

EXPOSE 8003

CMD ["python", "run_a2a_agent_simple.py", "--host", "0.0.0.0", "--port", "8003"]
```

### Kubernetes Deployment
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: data-analysis-a2a-agent
spec:
  replicas: 3
  selector:
    matchLabels:
      app: data-analysis-a2a
  template:
    metadata:
      labels:
        app: data-analysis-a2a
    spec:
      containers:
      - name: agent
        image: data-analysis-a2a:latest
        ports:
        - containerPort: 8003
        env:
        - name: PORT
          value: "8003"
```

### Multiple Agent Deployment
```bash
# Run all agents with systemd or docker-compose
docker-compose up -d

# Or with PM2
pm2 start ecosystem.config.js
```

## 🎯 Summary

1. **This repository contains A2A agents** - not the ADK server
2. **Agents run independently** - each on its own port
3. **ADK Server orchestrates** - runs separately, calls agents via A2A
4. **A2A Protocol** - standard JSON-RPC 2.0 communication
5. **No Google Cloud required** - for testing with standalone scripts

The Data Analysis agent is now running with full A2A protocol support and can be integrated with any ADK server or A2A-compliant orchestration system!