# How to Test Data Analysis Agent

## Prerequisites

Before testing, ensure you have:

1. **Google ADK installed**: `pip install google-adk`
2. **Required environment variables set**:
   ```bash
   export GOOGLE_API_KEY="your_api_key_here"
   export ADK_HOST="0.0.0.0"  # optional, defaults to 0.0.0.0
   export ADK_PORT="8000"     # optional, defaults to 8000
   ```

## Method 1: Start ADK API Server & Test

### Step 1: Start the ADK API Server
```bash
# Using the startup script
./scripts/run_adk_api_server.sh

# Or directly
adk api_server --port 8000 --host 0.0.0.0 agents/

# Or using Python script
python scripts/run_adk_api_server.py
```

The server will start and show:
```
🚀 ADK API Server starting...
📊 Data Analysis Agent ready
🔗 Endpoints: http://0.0.0.0:8000
```

### Step 2: Test with Curl Commands

#### Health Check
```bash
curl http://localhost:8000/health
```

#### Basic Data Analysis
```bash
curl -X POST http://localhost:8000/run \
  -H "Content-Type: application/json" \
  -d '{
    "app_name": "data_analysis",
    "user_id": "test-user",
    "session_id": "test-session-123",
    "new_message": {
      "role": "user",
      "parts": [{"text": "Analyze this data: [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]"}]
    }
  }'
```

#### Advanced Statistical Analysis
```bash
curl -X POST http://localhost:8000/run \
  -H "Content-Type: application/json" \
  -d '{
    "app_name": "data_analysis",
    "user_id": "analyst",
    "session_id": "advanced-session",
    "new_message": {
      "role": "user",
      "parts": [{"text": "Perform statistical analysis on: [23, 45, 67, 89, 12, 34, 56, 78, 90, 11, 33, 55, 77, 99, 22]"}]
    }
  }'
```

#### CSV Data Analysis
```bash
curl -X POST http://localhost:8000/run \
  -H "Content-Type: application/json" \
  -d '{
    "app_name": "data_analysis",
    "user_id": "csv-user",
    "session_id": "csv-session",
    "new_message": {
      "role": "user",
      "parts": [{"text": "Analyze this CSV data:\nProduct,Sales,Revenue\nA,100,5000\nB,150,7500\nC,120,6000\nD,180,9000"}]
    }
  }'
```

### Step 3: Test with Interactive Chat Script

```bash
# Run the interactive test script
python scripts/test_adk_data_analysis_chat.py

# Or run automated tests
python scripts/test_adk_data_analysis_chat.py --automated
```

## Method 2: Direct Agent Testing (Without ADK Server)

If you can't run the ADK server, test the agent directly:

```bash
# Test the data analysis agent directly
python test_data_analysis_simple.py

# Run comprehensive tests
python test_agent_comprehensive.py
```

## Method 3: Using Test Scripts

### Available Test Scripts:

1. **`test_data_analysis_simple.py`** - Basic functionality tests
2. **`scripts/test_adk_data_analysis_chat.py`** - ADK API server tests
3. **`test_agent_comprehensive.py`** - Full test suite

### Run All Tests:
```bash
# Basic test
python test_data_analysis_simple.py

# ADK-specific test (requires running ADK server)
python scripts/test_adk_data_analysis_chat.py

# Comprehensive test
python test_agent_comprehensive.py
```

## Expected Responses

### Successful Health Check:
```json
{
  "status": "healthy",
  "agent": "data_analysis",
  "mode": "adk_compatible"
}
```

### Successful Data Analysis:
```json
{
  "response": {
    "role": "assistant",
    "parts": [
      {
        "text": "{\n  \"analysis_type\": \"statistical\",\n  \"statistics\": {\n    \"count\": 10,\n    \"mean\": 5.5,\n    \"median\": 5.5,\n    \"std_dev\": 2.87,\n    \"variance\": 8.25,\n    \"min\": 1,\n    \"max\": 10,\n    \"range\": 9,\n    \"sum\": 55\n  },\n  \"data_points\": [1,2,3,4,5,6,7,8,9,10],\n  \"message\": \"Statistical analysis completed for 10 data points\"\n}"
      }
    ]
  },
  "session_id": "test-session-123",
  "app_name": "data_analysis"
}
```

## Data Analysis Capabilities

The agent supports these analysis types:

### 1. Descriptive Analysis
```bash
curl -X POST http://localhost:8000/run \
  -H "Content-Type: application/json" \
  -d '{
    "app_name": "data_analysis",
    "user_id": "user1",
    "session_id": "desc-session",
    "new_message": {
      "role": "user",
      "parts": [{"text": "Provide descriptive analysis of: [100, 200, 150, 300, 250, 180, 220]"}]
    }
  }'
```

### 2. Statistical Analysis
```bash
curl -X POST http://localhost:8000/run \
  -H "Content-Type: application/json" \
  -d '{
    "app_name": "data_analysis",
    "user_id": "user2",
    "session_id": "stat-session",
    "new_message": {
      "role": "user",
      "parts": [{"text": "Perform statistical analysis on sales data: [1000, 1200, 1100, 1300, 1150, 1250, 1180]"}]
    }
  }'
```

### 3. Exploratory Analysis
```bash
curl -X POST http://localhost:8000/run \
  -H "Content-Type: application/json" \
  -d '{
    "app_name": "data_analysis",
    "user_id": "user3",
    "session_id": "explore-session",
    "new_message": {
      "role": "user",
      "parts": [{"text": "Explore this dataset for patterns: [45, 67, 89, 23, 56, 78, 34, 90, 12, 65, 87, 43]"}]
    }
  }'
```

### 4. Predictive Analysis
```bash
curl -X POST http://localhost:8000/run \
  -H "Content-Type: application/json" \
  -d '{
    "app_name": "data_analysis",
    "user_id": "user4",
    "session_id": "predict-session",
    "new_message": {
      "role": "user",
      "parts": [{"text": "Predict future trends based on: [100, 110, 120, 125, 130, 140, 145, 150, 160, 165]"}]
    }
  }'
```

## Troubleshooting

### Issue: Connection Refused
**Solution:** Ensure ADK server is running:
```bash
# Check if server is running
curl http://localhost:8000/health

# Start server if not running
adk api_server --port 8000 agents/
```

### Issue: "google-adk not found"
**Solution:** Install Google ADK:
```bash
pip install google-adk
```

### Issue: Import Errors
**Solution:** Check Python path and dependencies:
```bash
python -c "
import sys
sys.path.append('.')
from agents.data_analysis.data_analysis_agent import DataAnalysisAgent
print('✅ Import successful')
"
```

### Issue: API Key Errors
**Solution:** Set your Google API key:
```bash
export GOOGLE_API_KEY="your_actual_api_key_here"
```

## Advanced Testing

### Load Testing
```bash
# Run multiple requests in parallel
for i in {1..10}; do
  curl -X POST http://localhost:8000/run \
    -H "Content-Type: application/json" \
    -d "{\"app_name\": \"data_analysis\", \"user_id\": \"user$i\", \"session_id\": \"session$i\", \"new_message\": {\"role\": \"user\", \"parts\": [{\"text\": \"Analyze: [1,2,3,4,5]\"}]}}" &
done
wait
```

### Performance Testing
```bash
# Time a request
time curl -X POST http://localhost:8000/run \
  -H "Content-Type: application/json" \
  -d '{
    "app_name": "data_analysis",
    "user_id": "perf-user",
    "session_id": "perf-session",
    "new_message": {
      "role": "user",
      "parts": [{"text": "Analyze large dataset: [1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26,27,28,29,30]"}]
    }
  }'
```

## Summary

The data analysis agent is fully configured for ADK API server testing. Once you have `google-adk` installed and the server running, you can test all the analysis capabilities using the methods above.

**Key endpoints:**
- Health: `GET /health`
- Analysis: `POST /run`
- Streaming: `POST /run_sse`

**Key features tested:**
- Statistical analysis
- Descriptive analysis
- Exploratory analysis  
- Predictive analysis
- CSV/JSON data processing
- Session management