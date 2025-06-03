# Running Data Analysis Agent with Google ADK

## 🎯 Overview

This guide provides step-by-step instructions to run the Data Analysis agent using the Google Agent Development Kit (ADK) framework with A2A (Agent-to-Agent) protocol support.

## 📋 Prerequisites

### 1. System Requirements
- Python 3.11+ 
- Google Cloud account (for ADK services)
- 4GB+ RAM
- 2GB+ free disk space

### 2. Required API Keys
- **Google Cloud API Key** (for ADK services)
- **OpenAI API Key** (optional, for enhanced capabilities)
- **Anthropic API Key** (optional, for Claude integration)

## 🔧 Installation Steps

### Step 1: Environment Setup

```bash
# Navigate to project directory
cd /home/user/adk/adk-agents-boilerplate

# Create virtual environment
python -m venv adk_env
source adk_env/bin/activate  # On Windows: adk_env\Scripts\activate

# Upgrade pip
pip install --upgrade pip
```

### Step 2: Install Dependencies

```bash
# Install core dependencies
pip install poetry

# Install project dependencies using Poetry
poetry install

# Alternative: Install manually
pip install google-adk a2a-sdk fastapi uvicorn pandas numpy python-dotenv
```

### Step 3: Configure Environment Variables

Create a `.env` file in the project root:

```bash
# Create .env file
cat > .env << 'EOF'
# Google ADK Configuration
GOOGLE_APPLICATION_CREDENTIALS="/path/to/your/service-account-key.json"
GOOGLE_CLOUD_PROJECT="your-project-id"
GOOGLE_ADK_API_KEY="your-adk-api-key"

# A2A Protocol Configuration
A2A_SERVER_HOST="0.0.0.0"
A2A_SERVER_PORT="8000"
A2A_PROTOCOL_VERSION="1.0"

# Agent Configuration
AGENT_NAME="data_analysis"
AGENT_DESCRIPTION="Data analysis agent with statistical capabilities"
LOG_LEVEL="INFO"

# Optional: Enhanced capabilities
OPENAI_API_KEY="your-openai-key"
ANTHROPIC_API_KEY="your-anthropic-key"

# Data Analysis Specific
DATA_CACHE_SIZE="100"
MAX_DATASET_SIZE="10000"
ANALYSIS_TIMEOUT="300"
EOF
```

### Step 4: Google Cloud Setup

```bash
# Install Google Cloud CLI (if not already installed)
curl https://sdk.cloud.google.com | bash
exec -l $SHELL

# Initialize gcloud
gcloud init

# Set project
gcloud config set project YOUR_PROJECT_ID

# Enable required APIs
gcloud services enable aiplatform.googleapis.com
gcloud services enable cloudbuild.googleapis.com

# Create service account
gcloud iam service-accounts create adk-data-analysis \
    --description="Service account for ADK Data Analysis Agent" \
    --display-name="ADK Data Analysis"

# Create and download key
gcloud iam service-accounts keys create ~/adk-service-account.json \
    --iam-account=adk-data-analysis@YOUR_PROJECT_ID.iam.gserviceaccount.com

# Grant necessary permissions
gcloud projects add-iam-policy-binding YOUR_PROJECT_ID \
    --member="serviceAccount:adk-data-analysis@YOUR_PROJECT_ID.iam.gserviceaccount.com" \
    --role="roles/aiplatform.user"
```

## 🚀 Running the Agent

### Method 1: Using the Run Script (Recommended)

```bash
# Make sure you're in the project directory
cd /home/user/adk/adk-agents-boilerplate

# Activate virtual environment
source adk_env/bin/activate

# Run the data analysis agent
python scripts/run_agent.py data_analysis

# Or with custom port
python scripts/run_agent.py data_analysis --port 8001 --host localhost
```

### Method 2: Using A2A Protocol Runner

```bash
# Run with A2A protocol support
python scripts/run_a2a_agent.py data_analysis

# Run with custom configuration
python scripts/run_a2a_agent.py data_analysis --port 8080 --enable-logging
```

### Method 3: Direct Agent Execution

Create a custom runner script:

```python
# create_data_analysis_runner.py
import asyncio
import logging
from dotenv import load_dotenv
from agents.data_analysis.data_analysis_agent import DataAnalysisAgent
from common.a2a_server import A2AServer

load_dotenv()

async def run_data_analysis_agent():
    # Configure logging
    logging.basicConfig(level=logging.INFO)
    logger = logging.getLogger(__name__)
    
    # Create the data analysis agent
    agent = DataAnalysisAgent()
    logger.info(f"Created agent: {agent.name}")
    
    # Create A2A server
    server = A2AServer(
        name=agent.name,
        description=agent.description,
        capabilities=agent.get_capabilities(),
        tags=["data_analysis", "statistics", "analytics"]
    )
    
    # Register handler
    async def handle_request(request):
        return await agent.process_request(request)
    
    server.register_handler(handle_request)
    
    # Start server
    import uvicorn
    app = server.get_app()
    config = uvicorn.Config(app, host="0.0.0.0", port=8000)
    server = uvicorn.Server(config)
    
    logger.info("Starting Data Analysis Agent on http://0.0.0.0:8000")
    await server.serve()

if __name__ == "__main__":
    asyncio.run(run_data_analysis_agent())
```

Run it:
```bash
python create_data_analysis_runner.py
```

## 🔍 Verifying the Installation

### Step 1: Check Agent Status

```bash
# Check if agent is running
curl http://localhost:8000/health

# Expected response:
# {"status": "healthy", "agent": "data_analysis", "version": "1.0.0"}
```

### Step 2: Test Agent Capabilities

```bash
# Get agent information
curl http://localhost:8000/info

# Expected response includes:
# {
#   "name": "data_analysis", 
#   "description": "Data analysis agent...",
#   "capabilities": ["data_processing", "statistical_analysis", ...]
# }
```

### Step 3: Test Data Analysis

```bash
# Test with sample data
curl -X POST http://localhost:8000/process \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Analyze this sales data for trends",
    "context": {
      "data": [
        {"month": "Jan", "sales": 10000, "customers": 100},
        {"month": "Feb", "sales": 12000, "customers": 120},
        {"month": "Mar", "sales": 15000, "customers": 140}
      ]
    }
  }'
```

## 📊 Using the Agent

### A2A Protocol Communication

The agent supports the A2A protocol for agent-to-agent communication:

```python
import httpx
import asyncio

async def communicate_with_agent():
    async with httpx.AsyncClient() as client:
        response = await client.post(
            "http://localhost:8000/a2a/request",
            json={
                "method": "analyze_data",
                "params": {
                    "data": [
                        {"revenue": 1000, "cost": 600},
                        {"revenue": 1200, "cost": 720},
                        {"revenue": 1500, "cost": 900}
                    ],
                    "analysis_type": "statistical"
                },
                "id": "req_001"
            }
        )
        return response.json()

# Run the communication
result = asyncio.run(communicate_with_agent())
print(result)
```

### REST API Interface

Direct HTTP requests to the agent:

```python
import requests

# Analyze customer data
response = requests.post(
    "http://localhost:8000/process",
    json={
        "message": "Perform customer segmentation analysis",
        "context": {
            "data": [
                {"age": 25, "income": 50000, "purchases": 5},
                {"age": 35, "income": 70000, "purchases": 12},
                {"age": 45, "income": 90000, "purchases": 18}
            ],
            "business_context": "Customer retention strategy"
        }
    }
)

analysis_result = response.json()
print(analysis_result["message"])
```

## 🎮 Interactive Testing

### Step 1: Web Interface

The agent provides a simple web interface for testing:

```bash
# Open browser to
http://localhost:8000/docs

# This opens the FastAPI interactive documentation
# where you can test all endpoints
```

### Step 2: Python Client

Create a Python client for easy interaction:

```python
# data_analysis_client.py
import asyncio
import httpx
from typing import Dict, Any, List

class DataAnalysisClient:
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
    
    async def analyze_data(self, data: List[Dict], analysis_type: str = "descriptive", message: str = None):
        """Analyze data using the agent."""
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}/process",
                json={
                    "message": message or f"Perform {analysis_type} analysis",
                    "context": {
                        "data": data,
                        "analysis_type": analysis_type
                    }
                }
            )
            return response.json()
    
    async def get_agent_info(self):
        """Get agent information."""
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{self.base_url}/info")
            return response.json()

# Usage example
async def main():
    client = DataAnalysisClient()
    
    # Get agent info
    info = await client.get_agent_info()
    print(f"Agent: {info['name']}")
    print(f"Capabilities: {info['capabilities']}")
    
    # Analyze sample data
    sales_data = [
        {"month": "Q1", "revenue": 100000, "customers": 1000},
        {"month": "Q2", "revenue": 120000, "customers": 1200},
        {"month": "Q3", "revenue": 140000, "customers": 1300},
        {"month": "Q4", "revenue": 160000, "customers": 1500}
    ]
    
    result = await client.analyze_data(
        data=sales_data,
        analysis_type="statistical",
        message="Analyze quarterly performance and identify growth trends"
    )
    
    print(f"\nAnalysis Result:")
    print(result["message"])

if __name__ == "__main__":
    asyncio.run(main())
```

## 🔧 Advanced Configuration

### Performance Tuning

```bash
# .env additions for performance
UVICORN_WORKERS=4
MAX_CONCURRENT_REQUESTS=100
REQUEST_TIMEOUT=300
CACHE_ENABLED=true
CACHE_TTL=3600
```

### Security Configuration

```bash
# .env additions for security
CORS_ORIGINS="http://localhost:3000,https://yourdomain.com"
API_KEY_REQUIRED=true
API_KEY="your-secure-api-key"
RATE_LIMIT_ENABLED=true
RATE_LIMIT_REQUESTS=100
RATE_LIMIT_WINDOW=3600
```

### Monitoring Setup

```bash
# .env additions for monitoring
ENABLE_METRICS=true
METRICS_PORT=8001
HEALTH_CHECK_INTERVAL=30
LOG_FORMAT=json
LOG_FILE="/var/log/data-analysis-agent.log"
```

## 🐛 Troubleshooting

### Common Issues

#### 1. Import Errors
```bash
# Problem: ModuleNotFoundError: No module named 'google'
# Solution: Install Google ADK
pip install google-adk

# Or check if it's in your environment
python -c "import google.adk; print('ADK installed')"
```

#### 2. Port Already in Use
```bash
# Problem: Port 8000 is already in use
# Solution: Use a different port
python scripts/run_agent.py data_analysis --port 8001

# Or find and kill the process
lsof -ti:8000 | xargs kill -9
```

#### 3. Authentication Errors
```bash
# Problem: Google Cloud authentication failed
# Solution: Check service account key
export GOOGLE_APPLICATION_CREDENTIALS="/path/to/your/key.json"

# Verify authentication
gcloud auth application-default print-access-token
```

#### 4. Memory Issues
```bash
# Problem: Out of memory errors
# Solution: Increase memory limits in .env
MAX_DATASET_SIZE=5000
ANALYSIS_TIMEOUT=120
CACHE_SIZE=50
```

### Debugging Steps

1. **Check Logs**
```bash
# View agent logs
tail -f /var/log/data-analysis-agent.log

# Or check console output when running
python scripts/run_agent.py data_analysis --log-level DEBUG
```

2. **Validate Configuration**
```bash
# Check environment variables
python -c "from dotenv import load_dotenv; load_dotenv(); import os; print(os.getenv('GOOGLE_ADK_API_KEY'))"
```

3. **Test Network Connectivity**
```bash
# Test agent endpoint
curl -v http://localhost:8000/health

# Test Google Cloud connectivity
gcloud auth list
```

## 📈 Performance Monitoring

### Metrics Collection

The agent automatically collects performance metrics:

```python
# View metrics endpoint
curl http://localhost:8001/metrics

# Example metrics:
# data_analysis_requests_total 150
# data_analysis_request_duration_seconds 0.245
# data_analysis_errors_total 2
# data_analysis_active_connections 3
```

### Health Checks

```bash
# Basic health check
curl http://localhost:8000/health

# Detailed health check
curl http://localhost:8000/health/detailed
```

## 🎯 Next Steps

### Development
1. **Custom Analysis**: Add domain-specific analytical methods
2. **Data Sources**: Integrate with databases, APIs, file systems
3. **Visualization**: Add chart generation capabilities
4. **Machine Learning**: Integrate scikit-learn, TensorFlow

### Production Deployment
1. **Containerization**: Create Docker containers
2. **Orchestration**: Deploy with Kubernetes
3. **Load Balancing**: Configure multiple agent instances
4. **Monitoring**: Set up comprehensive monitoring

### Integration
1. **Frontend**: Build web dashboard for agent interaction
2. **Workflows**: Integrate with business process automation
3. **Analytics**: Connect to BI tools and dashboards
4. **Alerts**: Set up automated reporting and alerting

---

## 🎉 Success!

Your Data Analysis agent is now running with Google ADK support! You can:

- ✅ **Send data analysis requests** via HTTP API
- ✅ **Use A2A protocol** for agent-to-agent communication  
- ✅ **Monitor performance** with built-in metrics
- ✅ **Scale horizontally** with multiple instances
- ✅ **Integrate easily** with existing systems

The agent is production-ready and supports comprehensive data analysis capabilities with Google Cloud integration.