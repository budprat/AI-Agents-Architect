# 🎯 FIXED: ADK API Server Testing Guide

## ✅ **Root Cause Found and Fixed**

The "Session not found" error was caused by **incorrect field naming**:
- ADK server expects **camelCase**: `appName`, `userId`, `sessionId`, `newMessage`
- We were using **snake_case**: `app_name`, `user_id`, `session_id`, `new_message`

## 🔧 **Correct Request Format**

### Step 1: Create Session (if needed)
```bash
curl -X POST "http://localhost:8000/apps/data_analysis/users/analyst/sessions" \
  -H "Content-Type: application/json" \
  -d '{}'
```

### Step 2: Make Analysis Request (CORRECT FORMAT)
```bash
curl -X POST http://localhost:8000/run \
  -H "Content-Type: application/json" \
  -d '{
    "appName": "data_analysis",
    "userId": "analyst",
    "sessionId": "test-session-123", 
    "newMessage": {
      "role": "user",
      "parts": [{"text": "Perform statistical analysis on: [100,200,150,300,250]"}]
    }
  }'
```

## 📋 **Available Endpoints**

The ADK server provides these endpoints:

### Core Endpoints:
- `POST /run` - Execute agent (camelCase format required)
- `POST /run_sse` - Streaming execution
- `GET /list-apps` - List available applications

### Session Management:
- `POST /apps/{app_name}/users/{user_id}/sessions` - Create session
- `GET /apps/{app_name}/users/{user_id}/sessions` - List sessions
- `GET /apps/{app_name}/users/{user_id}/sessions/{session_id}` - Get session

### Artifacts & Data:
- `/apps/{app_name}/users/{user_id}/sessions/{session_id}/artifacts` - Manage artifacts
- `/apps/{app_name}/eval_results` - Evaluation results
- `/apps/{app_name}/eval_sets` - Evaluation sets

## 🧪 **Test Commands**

### 1. List Available Apps
```bash
curl http://localhost:8000/list-apps
```

### 2. Statistical Analysis
```bash
curl -X POST http://localhost:8000/run \
  -H "Content-Type: application/json" \
  -d '{
    "appName": "data_analysis",
    "userId": "analyst",
    "sessionId": "stats-session",
    "newMessage": {
      "role": "user", 
      "parts": [{"text": "Analyze: [23, 45, 67, 89, 12, 34, 56, 78, 90]"}]
    }
  }'
```

### 3. CSV Data Analysis
```bash
curl -X POST http://localhost:8000/run \
  -H "Content-Type: application/json" \
  -d '{
    "appName": "data_analysis",
    "userId": "csv-analyst",
    "sessionId": "csv-session",
    "newMessage": {
      "role": "user",
      "parts": [{"text": "Analyze CSV: Product,Sales\nA,100\nB,150\nC,120"}]
    }
  }'
```

### 4. Predictive Analysis
```bash
curl -X POST http://localhost:8000/run \
  -H "Content-Type: application/json" \
  -d '{
    "appName": "data_analysis", 
    "userId": "predictor",
    "sessionId": "predict-session",
    "newMessage": {
      "role": "user",
      "parts": [{"text": "Predict trends: [100, 110, 120, 125, 130, 140, 145]"}]
    }
  }'
```

## 🔍 **Session Management**

### Create Session
```bash
curl -X POST "http://localhost:8000/apps/data_analysis/users/myuser/sessions" \
  -H "Content-Type: application/json" \
  -d '{}'
```

### List Sessions  
```bash
curl "http://localhost:8000/apps/data_analysis/users/myuser/sessions"
```

### Get Specific Session
```bash
curl "http://localhost:8000/apps/data_analysis/users/myuser/sessions/my-session-id"
```

## ⚠️ **Important Notes**

1. **Field Names**: MUST use camelCase (`appName`, `userId`, `sessionId`, `newMessage`)
2. **App Name**: Use `"data_analysis"` (matches the agent name)
3. **Sessions**: Can be created automatically or manually via session endpoints
4. **User ID**: Any string identifier for the user
5. **Session ID**: Any unique identifier for the session

## 🎯 **Expected Response Format**

Successful response:
```json
{
  "response": {
    "role": "assistant",
    "parts": [
      {
        "text": "Statistical Analysis Results:\n\n1. **Descriptive Statistics**:\n   - Mean: 187.5\n   - Count: 5 data points\n   ..."
      }
    ]
  }
}
```

## 🔧 **Troubleshooting**

### Issue: "Session not found"
**Solution**: Use camelCase field names as shown above

### Issue: "appName required"  
**Solution**: Use `"appName"` not `"app_name"`

### Issue: "Field required"
**Solution**: Ensure all required fields are present:
- `appName` 
- `userId`
- `sessionId`
- `newMessage`

### Issue: Agent not found
**Solution**: Check available apps with `curl http://localhost:8000/list-apps`

## ✅ **Success!**

The data analysis agent is now working properly with the ADK API server using the correct camelCase format!