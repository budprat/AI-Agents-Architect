# Streamlit WebSocket Connection Fix

## Problem
WebSocket connection errors in cloud environments:
```
WebSocket connection to 'wss://...' failed
Client Error: WebSocket onerror
```

## Root Cause
Cloud workstations and proxy environments often have issues with:
- WebSocket connections over HTTPS/WSS
- CORS policies
- XSRF protection
- WebSocket compression

## Solutions

### Option 1: Use Simple Dashboard (Recommended for Cloud)
```bash
./run_simple_dashboard.sh
```

The simple dashboard (`coordinator_chat_simple.py`) has:
- ✅ Reduced WebSocket dependency
- ✅ Form-based input (more reliable than chat_input)
- ✅ Manual refresh instead of auto-refresh
- ✅ Better error handling for cloud environments

### Option 2: Fix Full Dashboard
```bash
./run_coordinator_dashboard.sh
```

The launcher now includes WebSocket fixes:
- Disables WebSocket compression
- Disables XSRF protection
- Enables CORS
- Uses 0.0.0.0 address binding

### Option 3: Manual Streamlit Configuration

If you want to run manually, use these flags:
```bash
streamlit run coordinator_chat_dashboard.py \
  --server.port 8501 \
  --server.address 0.0.0.0 \
  --server.enableCORS false \
  --server.enableXsrfProtection false \
  --server.enableWebsocketCompression false \
  --browser.gatherUsageStats false
```

### Option 4: Environment Variables
Set these before running Streamlit:
```bash
export STREAMLIT_SERVER_ENABLE_WEBSOCKET_COMPRESSION=false
export STREAMLIT_SERVER_ENABLE_XSRF_PROTECTION=false
export STREAMLIT_BROWSER_GATHER_USAGE_STATS=false
```

## File Structure

### Full-Featured Dashboard
- `coordinator_chat_dashboard.py` - Complete dashboard with all features
- `run_coordinator_dashboard.sh` - Launcher with WebSocket fixes

### Cloud-Optimized Dashboard  
- `coordinator_chat_simple.py` - Simplified version for cloud environments
- `run_simple_dashboard.sh` - Cloud-friendly launcher

### Configuration
- `.streamlit/config.toml` - Streamlit configuration file with fixes

## Testing the Fix

1. **Start ADK Server**:
   ```bash
   adk api_server --port 8000 agents
   ```

2. **Try Simple Dashboard First**:
   ```bash
   ./run_simple_dashboard.sh
   ```

3. **If Issues Persist, Check**:
   - Browser console for specific errors
   - Network tab in dev tools
   - ADK server accessibility: `curl http://localhost:8000`

## Features Comparison

| Feature | Full Dashboard | Simple Dashboard |
|---------|---------------|------------------|
| Real-time chat | ✅ | ✅ |
| Session management | ✅ | ✅ |
| Example queries | ✅ | ✅ |
| Auto-refresh | ✅ | ❌ (manual) |
| Chat input widget | ✅ | ❌ (form-based) |
| Coordination details | ✅ | ❌ |
| Conversation stats | ✅ | ❌ |
| Cloud compatibility | ⚠️ | ✅ |

## Troubleshooting

### Still Getting WebSocket Errors?
1. **Use the simple dashboard** - it's designed for cloud environments
2. **Check browser console** for specific error messages
3. **Try different port**: Change `8501` to `8502` in scripts
4. **Disable browser extensions** that might interfere with WebSockets

### Connection Refused?
1. **Check ADK server**: `curl http://localhost:8000`
2. **Verify port availability**: `netstat -an | grep 8501`
3. **Try localhost instead of 0.0.0.0** in server address

The simple dashboard should work reliably in most cloud environments!