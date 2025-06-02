# AI Agents Boilerplate with Google ADK and A2A Protocol

A comprehensive boilerplate for building AI agents using Google's Agent Development Kit (ADK) with Agent-to-Agent (A2A) protocol support and Streamlit-based chat interfaces.

## 🚀 Features

- **Google ADK Integration**: Built on Google's Agent Development Kit for robust agent development
- **A2A Protocol**: Standardized agent-to-agent communication protocol
- **Multiple Agent Types**: Pre-built agents for calculator, weather, translation, and coordination
- **Streamlit UIs**: Interactive chat interfaces for single and multi-agent interactions
- **Docker Support**: Easy deployment with Docker and Docker Compose
- **Extensible Architecture**: Simple patterns for adding new agents
- **Session Management**: Built-in session handling for stateful conversations

## 📋 Prerequisites

- Python 3.10+
- Google API Key (for Gemini models)
- Optional: OpenWeatherMap API key for weather agent
- Docker and Docker Compose (for containerized deployment)

## 🛠️ Installation

### Local Installation

1. Clone the repository:
```bash
git clone <your-repo-url>
cd adk-agents-boilerplate
```

2. Install dependencies using Poetry:
```bash
pip install poetry
poetry install
```

3. Set up environment variables:
```bash
cp .env.example .env
# Edit .env with your API keys
```

### Docker Installation

```bash
docker-compose up -d
```

## 🏃‍♂️ Running the Agents

### A2A Protocol vs ADK Endpoints

This boilerplate supports **two different approaches**:

#### 1. **Proper A2A Protocol Compliance** ✅ (Recommended)
Uses official A2A endpoints: `message/send`, `message/stream`, `tasks/get`, `tasks/cancel`

```bash
# Run individual A2A agents
python scripts/run_a2a_agent.py calculator --port 8001
python scripts/run_a2a_agent.py weather --port 8002
python scripts/run_a2a_agent.py translator --port 8003
python scripts/run_a2a_agent.py coordinator --port 8004

# Run all A2A agents
./scripts/run_all_a2a_agents.sh
```

#### 2. **ADK-Style Simplified Endpoints** (For compatibility)
Uses simplified `/run` endpoint for easier development

```bash
# Run individual agents with /run endpoint
python scripts/run_agent.py calculator --port 8001
python scripts/run_agent.py weather --port 8002
python scripts/run_agent.py translator --port 8003
python scripts/run_agent.py coordinator --port 8004

# Run all agents with /run endpoints
./scripts/run_all_agents.sh
```

### Key Differences

| Aspect | A2A Protocol | ADK `/run` Endpoint |
|--------|-------------|-------------------|
| **Compliance** | ✅ Official A2A specification | ❌ Custom implementation |
| **Endpoints** | `message/send`, `message/stream`, `tasks/get` | `/run` only |
| **Request Format** | JSON-RPC 2.0 | Simple JSON |
| **Task Management** | Full lifecycle with task IDs | Direct response |
| **Streaming** | Server-Sent Events | Basic response |
| **Discovery** | Standardized metadata | Basic info |
| **Use Case** | Production multi-agent systems | Development/prototyping |

### Complete A2A Protocol Implementation

Our implementation includes **ALL** A2A protocol endpoints:

#### ✅ **Core Endpoints** (Required)
- `message/send` - Send messages (JSON-RPC 2.0)
- `message/stream` - Real-time streaming with SSE
- `tasks/get` - Retrieve task status
- `tasks/cancel` - Cancel running tasks
- `/.well-known/agent.json` - Agent discovery
- `/health` - Health monitoring

#### ✅ **Advanced Endpoints** (Recommended)
- `tasks/pushNotificationConfig/set` - Configure webhooks
- `tasks/pushNotificationConfig/get` - Get webhook config
- `tasks/resubscribe` - Reconnect to interrupted streams
- `agent/authenticatedExtendedCard` - Extended agent info

#### ✅ **Authentication Endpoints** (Optional)
- `/auth/token` - OAuth 2.0 token generation
- `/auth/validate-key` - API key validation
- `/auth/key-info` - Authentication information
- `/auth/jwks` - JSON Web Key Set

### Testing All Features

```bash
# Test complete A2A protocol implementation
python scripts/test_complete_a2a.py

# Test A2A vs ADK /run differences
python scripts/test_a2a_vs_run.py
```

### Docker Deployment

```bash
# Docker uses A2A protocol by default
docker-compose up
```

### Running the Streamlit UI

```bash
# Single agent chat interface
streamlit run apps/chat_ui.py

# Multi-agent interface
streamlit run apps/multi_agent_ui.py
```

## 🏗️ Architecture

### Project Structure

```
adk-agents-boilerplate/
├── agents/                 # Agent implementations
│   ├── base_agent.py      # Base agent class
│   ├── agent_factory.py   # Agent registration and creation
│   ├── calculator/        # Calculator agent
│   ├── weather/           # Weather agent
│   ├── translator/        # Translator agent
│   └── coordinator/       # Multi-agent coordinator
├── common/                # Shared utilities
│   ├── models.py         # Pydantic models
│   ├── a2a_server.py     # A2A server implementation
│   ├── a2a_client.py     # A2A client implementation
│   └── session.py        # Session management
├── apps/                  # Streamlit applications
│   ├── chat_ui.py        # Single agent chat
│   └── multi_agent_ui.py # Multi-agent interface
├── scripts/              # Utility scripts
├── tests/                # Test files
└── docs/                 # Documentation
```

### A2A Protocol

The A2A (Agent-to-Agent) protocol provides standardized communication:

- **Endpoints**:
  - `POST /run` - Execute agent task
  - `GET /health` - Health check
  - `GET /.well-known/agent.json` - Agent metadata

- **Request/Response Models**:
  - Standardized request format with message, context, and session
  - Consistent response structure with status, data, and errors

## 🔧 Creating a New Agent

1. Create a new directory in `agents/`:
```python
# agents/my_agent/my_agent.py
from ..base_agent import BaseAgent
from ..agent_factory import AgentFactory

class MyAgent(BaseAgent):
    def __init__(self, **kwargs):
        super().__init__(
            name="my_agent",
            description="My custom agent",
            tools=[my_tool_function],
            **kwargs
        )
    
    def get_default_instruction(self) -> str:
        return "Instructions for the agent..."
    
    def get_capabilities(self) -> List[str]:
        return ["capability1", "capability2"]

# Register the agent
AgentFactory.register("my_agent", MyAgent)
```

2. Import the agent in `scripts/run_agent.py`:
```python
from agents.my_agent import MyAgent
```

3. Run your agent:
```bash
python scripts/run_agent.py my_agent --port 8005
```

## 🎯 Example Usage

### Using the Chat UI

1. Start the agents and UI:
```bash
./scripts/run_all_agents.sh
streamlit run apps/chat_ui.py
```

2. Open http://localhost:8501 in your browser
3. Select an agent from the sidebar
4. Start chatting!

### Making Direct API Calls

#### A2A Protocol (Recommended)

```python
import httpx

# A2A protocol request
a2a_request = {
    "jsonrpc": "2.0",
    "id": "test-123",
    "method": "message/send",
    "params": {
        "message": {
            "parts": [{"contentType": "text", "content": "Calculate 25% of 180"}]
        }
    }
}

response = httpx.post("http://localhost:8001/message/send", json=a2a_request)
print(response.json())
```

#### ADK `/run` Endpoint (Simple)

```python
import httpx

# Simple /run request
response = httpx.post(
    "http://localhost:8001/run",
    json={
        "message": "Calculate 25% of 180",
        "context": {},
        "session_id": None
    }
)
print(response.json())
```

## 🐳 Docker Deployment

### Build and run all services:
```bash
docker-compose up -d
```

### Access the services:
- Chat UI: http://localhost:8501
- Multi-Agent UI: http://localhost:8502
- Calculator Agent: http://localhost:8001
- Weather Agent: http://localhost:8002
- Translator Agent: http://localhost:8003
- Coordinator Agent: http://localhost:8004

### View logs:
```bash
docker-compose logs -f [service-name]
```

## 🧪 Testing

Run tests with pytest:
```bash
poetry run pytest
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- Built with [Google ADK](https://github.com/google/adk)
- Inspired by [adk-made-simple](https://github.com/chongdashu/adk-made-simple)
- Uses Streamlit for UI components