# Coordinator Agent Chat Dashboard

A Streamlit-based web interface for chatting with the Coordinator Agent via the ADK API server.

## 🎯 Features

### **Multi-Agent Orchestration Interface**
- **Real-time Chat**: Interactive chat interface with the coordinator agent
- **Session Management**: Create, manage, and reset chat sessions
- **Multi-Agent Coordination**: Coordinate calculator, weather, and translator agents
- **Workflow Orchestration**: Handle complex multi-step tasks

### **Dashboard Components**
- **Main Chat Area**: Real-time conversation with the coordinator
- **Sidebar Controls**: Session management and agent information
- **Example Queries**: Pre-built examples showcasing coordinator capabilities
- **Conversation Stats**: Track message counts and interaction history
- **Coordination Details**: View behind-the-scenes agent coordination

## 🚀 Quick Start

### **Prerequisites**
1. **ADK API Server Running**: 
   ```bash
   adk api_server --port 8000 agents
   ```

2. **Dependencies Installed**:
   ```bash
   pip install -r requirements-dashboard.txt
   ```

### **Launch Dashboard**
```bash
# Easy way - use the launcher script
./run_coordinator_dashboard.sh

# Manual way - run Streamlit directly
streamlit run coordinator_chat_dashboard.py --server.port 8501
```

### **Access Dashboard**
Open your browser to: **http://localhost:8501**

## 💡 Example Use Cases

### **Multi-Agent Coordination**
- "What is 25% of 180 and what's the weather in New York?"
- "Translate 'hello world' to Spanish and calculate 2^10"

### **Complex Workflows**
- "Create a workflow to: 1) Calculate circle area (radius 5), 2) Translate to French, 3) Get Paris weather"
- "How do you say 'good morning' in French and what's 15 × 23?"

### **Sequential Tasks**
- "Get weather for London and calculate the square root of 144"
- "Convert 100 USD to EUR and tell me the weather in Tokyo"

## 🛠️ Technical Architecture

### **Communication Flow**
```
Dashboard (Streamlit) → ADK API Server → Coordinator Agent → Sub-Agents
                                                         ├── Calculator
                                                         ├── Weather  
                                                         └── Translator
```

### **API Integration**
- **Session Creation**: `POST /apps/coordinator/users/{user}/sessions`
- **Message Sending**: `POST /run`
- **Response Handling**: Parse ADK event stream for agent responses

### **Key Components**
- `coordinator_chat_dashboard.py` - Main Streamlit application
- `run_coordinator_dashboard.sh` - Launcher script with health checks
- `requirements-dashboard.txt` - Python dependencies

## 📊 Dashboard Features

### **Session Management**
- ✅ **Start Session**: Creates new ADK session for coordinator agent
- 🔄 **Reset Chat**: Clears conversation history and starts fresh
- 📊 **Stats Display**: Shows message counts and session info

### **Chat Interface**
- 💬 **Real-time Messaging**: Send messages and receive coordinator responses
- ⏱️ **Timestamps**: Track when messages were sent/received
- 🔍 **Coordination Details**: Expandable view of multi-agent coordination events

### **Example Queries**
- 🎯 **Pre-built Examples**: Click to try sample multi-agent tasks
- 💡 **Capability Showcase**: Demonstrate coordinator's orchestration abilities

## 🔧 Configuration

### **Server Settings**
- **ADK Server URL**: `http://localhost:8000` (default)
- **Dashboard Port**: `8501` (Streamlit default)
- **Agent Name**: `coordinator`

### **Customization**
Modify `coordinator_chat_dashboard.py` to:
- Change server URLs
- Add custom styling
- Extend functionality
- Add new example queries

## 🚦 Troubleshooting

### **Common Issues**

1. **"ADK server not found"**
   - Ensure ADK server is running: `adk api_server --port 8000 agents`
   - Check if coordinator agent is properly loaded

2. **"Session creation failed"**
   - Verify coordinator agent is available in ADK server
   - Check ADK server logs for errors

3. **"No response from coordinator"**
   - Ensure coordinator agent is properly configured
   - Check that all sub-agents (calculator, weather, translator) are working

### **Health Checks**
```bash
# Check ADK server
curl http://localhost:8000/health

# Check coordinator agent availability
curl -X POST http://localhost:8000/apps/coordinator/users/test/sessions \
  -H "Content-Type: application/json" \
  -d '{"session_id": "test"}'
```

## 📁 File Structure
```
adk-agents-boilerplate/
├── coordinator_chat_dashboard.py      # Main Streamlit app
├── run_coordinator_dashboard.sh       # Launcher script
├── requirements-dashboard.txt         # Dependencies
├── COORDINATOR_DASHBOARD_README.md    # This file
└── agents/coordinator/                # Coordinator agent code
    ├── agent.py                       # ADK-compatible agent
    └── coordinator_agent.py           # Core agent logic
```

## 🎉 Success Indicators

When everything is working correctly, you should see:
- ✅ **ADK Session Created** in the sidebar
- 🤖 **Coordinator responses** to your messages
- 🔍 **Coordination details** showing multi-agent orchestration
- 📊 **Message stats** updating in real-time

The dashboard provides a user-friendly way to experience the power of multi-agent coordination through the coordinator agent!