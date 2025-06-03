# How to Run Data Analysis Agent with Google ADK

## 🎯 Quick Start (Recommended)

### Step 1: Basic Setup
```bash
# Navigate to project directory
cd /home/user/adk/adk-agents-boilerplate

# Create and activate virtual environment
python -m venv adk_env
source adk_env/bin/activate  # On Windows: adk_env\Scripts\activate

# Install minimal dependencies
pip install pandas numpy python-dotenv fastapi uvicorn httpx
```

### Step 2: Run the Agent
```bash
# Test mode (quick verification)
python run_agent_simple.py --mode test

# Server mode (HTTP API)
python run_agent_simple.py --mode server

# Console mode (interactive)
python run_agent_simple.py --mode console
```

### Step 3: Test the Agent
```bash
# Test via HTTP (if running in server mode)
curl -X POST http://localhost:8000/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Analyze quarterly sales performance", 
    "context": {
      "data": [
        {"quarter": "Q1", "sales": 100000, "customers": 1000},
        {"quarter": "Q2", "sales": 120000, "customers": 1200},
        {"quarter": "Q3", "sales": 140000, "customers": 1400}
      ]
    }
  }'
```

---

## 🔧 Complete Google ADK Setup

### Option A: Automated Setup
```bash
# Run the automated setup script
python setup_google_adk.py

# Follow the prompts to configure
```

### Option B: Manual Setup

#### 1. Environment Configuration
```bash
# Create .env file
cat > .env << 'EOF'
# Google ADK Configuration
GOOGLE_APPLICATION_CREDENTIALS="/path/to/service-account.json"
GOOGLE_CLOUD_PROJECT="your-project-id"
GOOGLE_ADK_API_KEY="your-adk-api-key"

# A2A Protocol Configuration
A2A_SERVER_HOST="0.0.0.0"
A2A_SERVER_PORT="8000"

# Agent Configuration
AGENT_NAME="data_analysis"
LOG_LEVEL="INFO"

# Optional API Keys
OPENAI_API_KEY="your-openai-key"
ANTHROPIC_API_KEY="your-anthropic-key"
EOF
```

#### 2. Google Cloud Setup
```bash
# Install Google Cloud CLI
curl https://sdk.cloud.google.com | bash

# Initialize and authenticate
gcloud init
gcloud auth application-default login

# Enable required APIs
gcloud services enable aiplatform.googleapis.com

# Create service account
gcloud iam service-accounts create adk-data-analysis
gcloud iam service-accounts keys create ~/adk-service-account.json \
  --iam-account=adk-data-analysis@YOUR_PROJECT_ID.iam.gserviceaccount.com
```

#### 3. Install Google ADK
```bash
# Install Google ADK and A2A SDK
pip install google-adk a2a-sdk

# Or use Poetry
poetry add google-adk a2a-sdk
```

#### 4. Run with Full ADK Support
```bash
# Using the original run script
python scripts/run_agent.py data_analysis

# Using A2A protocol
python scripts/run_a2a_agent.py data_analysis

# Custom runner
python run_data_analysis_agent.py
```

---

## 📊 Available Run Modes

### Mode 1: Simple Agent (No External Dependencies)
**File**: `run_agent_simple.py`
- ✅ Works immediately without setup
- ✅ Full data analysis capabilities
- ✅ HTTP server with REST API
- ✅ Perfect for testing and development

```bash
# Test mode
python run_agent_simple.py --mode test

# Server mode on custom port
python run_agent_simple.py --mode server --host 0.0.0.0 --port 8080

# Interactive console
python run_agent_simple.py --mode console
```

### Mode 2: ADK Framework Integration
**File**: `scripts/run_agent.py`
- 🔧 Requires Google Cloud setup
- ✅ Full ADK framework integration
- ✅ A2A protocol support
- ✅ Production-ready deployment

```bash
# Run data analysis agent
python scripts/run_agent.py data_analysis --port 8000

# With custom configuration
python scripts/run_agent.py data_analysis --host localhost --port 8001
```

### Mode 3: A2A Protocol Mode
**File**: `scripts/run_a2a_agent.py`
- 🔧 Requires A2A SDK setup
- ✅ Agent-to-agent communication
- ✅ JSON-RPC 2.0 protocol
- ✅ Multi-agent orchestration

```bash
# Run with A2A protocol
python scripts/run_a2a_agent.py data_analysis

# Enable additional logging
python scripts/run_a2a_agent.py data_analysis --enable-logging
```

---

## 🧪 Testing the Agent

### Quick Test (All Modes)
```bash
# Health check
curl http://localhost:8000/health

# Agent information
curl http://localhost:8000/info
```

### Data Analysis Test
```bash
# Sales trend analysis
curl -X POST http://localhost:8000/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Analyze sales trends and growth",
    "context": {
      "data": [
        {"month": "Jan", "sales": 10000, "customers": 100},
        {"month": "Feb", "sales": 12000, "customers": 120},
        {"month": "Mar", "sales": 15000, "customers": 140}
      ]
    }
  }'

# Customer segmentation
curl -X POST http://localhost:8000/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Perform customer segmentation analysis",
    "context": {
      "data": [
        {"age": 25, "income": 50000, "purchases": 5},
        {"age": 35, "income": 70000, "purchases": 12},
        {"age": 45, "income": 90000, "purchases": 18}
      ]
    }
  }'

# A/B test evaluation
curl -X POST http://localhost:8000/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Evaluate A/B test results for statistical significance",
    "context": {
      "data": [
        {"variant": "A", "conversions": 120, "visitors": 1000},
        {"variant": "B", "conversions": 145, "visitors": 1000}
      ]
    }
  }'
```

### Python Client Testing
```python
import httpx
import asyncio
import json

async def test_agent():
    async with httpx.AsyncClient() as client:
        # Test health
        health = await client.get("http://localhost:8000/health")
        print("Health:", health.json())
        
        # Test analysis
        response = await client.post(
            "http://localhost:8000/analyze",
            json={
                "message": "Analyze financial performance",
                "context": {
                    "data": [
                        {"quarter": "Q1", "revenue": 100000, "profit": 20000},
                        {"quarter": "Q2", "revenue": 120000, "profit": 25000},
                        {"quarter": "Q3", "revenue": 140000, "profit": 30000}
                    ]
                }
            }
        )
        result = response.json()
        print("Analysis:", result["message"])

asyncio.run(test_agent())
```

---

## 🔍 Agent Capabilities

### Data Analysis Types
- **Descriptive**: Summary statistics, data quality assessment
- **Statistical**: Correlations, distributions, significance tests
- **Predictive**: Trend analysis, forecasting, pattern recognition
- **Exploratory**: Data discovery, anomaly detection

### Supported Data Formats
- JSON objects and arrays
- CSV data (as strings)
- Python lists and dictionaries
- Pandas DataFrame compatible formats

### Analysis Features
- ✅ **Summary Statistics**: Mean, median, std dev, quartiles
- ✅ **Correlation Analysis**: Pearson correlations, strong relationships
- ✅ **Trend Detection**: Linear trends, growth patterns
- ✅ **Outlier Identification**: Z-score based anomaly detection
- ✅ **Data Quality**: Completeness, missing values, duplicates
- ✅ **Business Insights**: Contextual recommendations

---

## 🚨 Troubleshooting

### Common Issues

#### 1. Import Errors
```bash
# Problem: ModuleNotFoundError
# Solution: Install dependencies
pip install pandas numpy python-dotenv

# For full ADK support
pip install google-adk a2a-sdk
```

#### 2. Port Already in Use
```bash
# Problem: Address already in use
# Solution: Use different port
python run_agent_simple.py --mode server --port 8001

# Or kill existing process
lsof -ti:8000 | xargs kill -9
```

#### 3. Google Cloud Authentication
```bash
# Problem: Authentication failed
# Solution: Set up service account
export GOOGLE_APPLICATION_CREDENTIALS="/path/to/your/key.json"
gcloud auth application-default login
```

#### 4. Permission Denied
```bash
# Problem: Permission denied on port 80/443
# Solution: Use port > 1024 or run with sudo
python run_agent_simple.py --mode server --port 8080
```

### Debug Mode
```bash
# Enable debug logging
LOG_LEVEL=DEBUG python run_agent_simple.py --mode server

# Verbose output
python run_agent_simple.py --mode test 2>&1 | tee debug.log
```

---

## 📈 Production Deployment

### Docker Deployment
```dockerfile
# Dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY . .

RUN pip install pandas numpy fastapi uvicorn python-dotenv
EXPOSE 8000

CMD ["python", "run_agent_simple.py", "--mode", "server", "--host", "0.0.0.0"]
```

```bash
# Build and run
docker build -t data-analysis-agent .
docker run -p 8000:8000 data-analysis-agent
```

### Kubernetes Deployment
```yaml
# k8s-deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: data-analysis-agent
spec:
  replicas: 3
  selector:
    matchLabels:
      app: data-analysis-agent
  template:
    metadata:
      labels:
        app: data-analysis-agent
    spec:
      containers:
      - name: agent
        image: data-analysis-agent:latest
        ports:
        - containerPort: 8000
        env:
        - name: LOG_LEVEL
          value: "INFO"
---
apiVersion: v1
kind: Service
metadata:
  name: data-analysis-service
spec:
  selector:
    app: data-analysis-agent
  ports:
  - port: 80
    targetPort: 8000
  type: LoadBalancer
```

### Process Manager (PM2)
```bash
# Install PM2
npm install -g pm2

# Start agent
pm2 start run_agent_simple.py --name data-analysis-agent \
  --interpreter python3 -- --mode server

# Monitor
pm2 status
pm2 logs data-analysis-agent
```

---

## 📊 Performance Monitoring

### Metrics Collection
```bash
# Check agent performance
curl http://localhost:8000/info

# Monitor system resources
htop
```

### Load Testing
```bash
# Install Apache Bench
sudo apt-get install apache2-utils

# Test load
ab -n 100 -c 10 -T 'application/json' \
  -p test_data.json \
  http://localhost:8000/analyze
```

### Health Monitoring
```bash
# Health check script
#!/bin/bash
while true; do
  curl -s http://localhost:8000/health | jq '.status'
  sleep 30
done
```

---

## 🎯 Success Indicators

### ✅ Setup Successful When:
- Agent starts without errors
- Health endpoint returns "healthy"
- Test analysis completes successfully
- All endpoints respond correctly

### ✅ Ready for Production When:
- Load testing passes
- Error handling works properly
- Monitoring is configured
- Security measures implemented

---

## 🎉 Summary

You now have multiple ways to run the Data Analysis agent:

1. **🚀 Quick Start**: `run_agent_simple.py` - Works immediately
2. **🔧 Full ADK**: `scripts/run_agent.py` - Complete Google integration
3. **🤝 A2A Protocol**: `scripts/run_a2a_agent.py` - Agent communication

Choose the method that best fits your needs:
- **Development/Testing**: Use Simple Agent
- **Production/Scale**: Use Full ADK Integration
- **Multi-Agent Systems**: Use A2A Protocol

All methods provide the same powerful data analysis capabilities with different levels of integration complexity.