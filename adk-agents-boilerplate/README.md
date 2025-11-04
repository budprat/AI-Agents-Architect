# ADK Agents Boilerplate - Enhanced Edition

A comprehensive implementation of Google's Agent Development Kit (ADK) patterns with advanced features inspired by the brand search optimization sample. This enhanced edition includes intelligent routing, web research capabilities, data analysis tools, and production-ready deployment options.

## 🚀 Key Features

### Core Infrastructure
- **Advanced Router Agent Pattern**: Intelligent task routing with complexity analysis and parallel execution
- **Enhanced A2A Protocol**: Full artifact support, multiple content types, and tool integration
- **Comprehensive Tool Framework**: Web scraping, database integration, and data processing tools
- **Production-Ready Deployment**: Vertex AI and Cloud Run deployment scripts with Cloud Build support

### Tools & Capabilities

#### Web Tools
- **Web Scraper**: Extract content from web pages with CSS selectors
- **Browser Automation**: Selenium-based dynamic content interaction
- **URL Navigator**: Discover and map website structures

#### Data Tools
- **BigQuery Integration**: Direct BigQuery operations and data warehouse management
- **Database Tool**: Support for PostgreSQL, MySQL, and MongoDB
- **Data Processor**: Advanced data analysis, keyword generation, and enhancement

#### Vision Tools
- **Image Analysis**: Object detection, scene understanding, and visual question answering
- **Document Processing**: PDF and document text extraction and analysis
- **OCR Capabilities**: Text extraction from images in multiple languages
- **Chart Analysis**: Data visualization interpretation and insights extraction

### Specialized Agents

1. **Router Agent**: Intelligent request routing with parallel execution capabilities
2. **Vision Agent**: Multi-modal image analysis, document processing, and OCR capabilities  
3. **Web Research Agent**: Comprehensive web search, scraping, and analysis
4. **Data Analysis Agent**: Statistical analysis, predictive insights, and data enhancement
5. **Calculator Agent**: Mathematical computations and expressions
6. **Weather Agent**: Weather information and forecasts
7. **Translator Agent**: Multi-language translation services
8. **Coordinator Agent**: Legacy multi-agent coordination (use Router for new projects)

### Evaluation & Monitoring
- **Comprehensive Evaluation Framework**: Test suites, metrics collection, and performance analysis
- **Multiple Report Formats**: Text, JSON, and Markdown reporting
- **Real-time Metrics**: Request tracking, success rates, and performance monitoring

## 📋 Prerequisites

- Python 3.11+
- Poetry for dependency management
- Google Cloud SDK (for deployment)
- Docker and Docker Compose (for containerization)
- Google API Key (for Gemini models)
- Optional: OpenAI API Key (for OpenAI-powered agents)
- Optional: Langfuse API Keys (for observability and tracing)
- Optional: OpenWeatherMap API key for weather agent
- Optional: Google Cloud Project with enabled APIs (for production deployment)

## 🔐 Environment Variables & Security

**IMPORTANT:** This project uses environment variables for all API keys and secrets. **Never hardcode credentials in your code.**

### Required Environment Variables

Create a `.env` file in the project root with the following variables:

```bash
# Google Gemini API (Required for Gemini-powered agents)
GOOGLE_API_KEY=your_google_api_key_here

# OpenAI API (Optional - for OpenAI-powered agents)
OPENAI_API_KEY=your_openai_api_key_here

# Langfuse (Optional - for observability)
LANGFUSE_PUBLIC_KEY=your_langfuse_public_key_here
LANGFUSE_SECRET_KEY=your_langfuse_secret_key_here

# OAuth Test Credentials (Optional - for testing authentication)
TEST_CLIENT_ID=your_test_client_id
TEST_CLIENT_SECRET=your_test_client_secret

# Weather API (Optional - for weather agent)
OPENWEATHER_API_KEY=your_openweather_api_key_here
```

### How to Get API Keys

1. **Google API Key (Gemini)**:
   - Go to [Google AI Studio](https://makersuite.google.com/app/apikey)
   - Create a new API key
   - Enable the Generative AI API

2. **OpenAI API Key**:
   - Go to [OpenAI Platform](https://platform.openai.com/api-keys)
   - Create a new API key
   - Add billing information if required

3. **Langfuse Keys**:
   - Sign up at [Langfuse](https://langfuse.com)
   - Go to Settings → API Keys
   - Create a new key pair (public + secret)

### Security Best Practices

✅ **DO:**
- Store all API keys in `.env` file (already in `.gitignore`)
- Use environment variables: `os.getenv("API_KEY_NAME")`
- Rotate API keys regularly
- Use different keys for development and production
- Add `.env` files to `.gitignore`

❌ **DON'T:**
- Never commit `.env` files to git
- Never hardcode API keys in source code
- Never share API keys in public repositories
- Never use production keys in test files

### Loading Environment Variables

The project uses `python-dotenv` to automatically load `.env` files:

```python
from dotenv import load_dotenv
import os

load_dotenv()  # Load variables from .env file
api_key = os.getenv("GOOGLE_API_KEY")
```

### Environment Variable Validation

All test scripts include validation to ensure required environment variables are set:

```python
if not os.getenv("GOOGLE_API_KEY"):
    print("❌ Error: GOOGLE_API_KEY environment variable is not set")
    sys.exit(1)
```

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
├── agents/                      # Agent implementations
│   ├── base_agent.py           # Base agent class with ADK integration
│   ├── agent_factory.py        # Agent registration and creation
│   ├── router/                 # Intelligent router agent
│   ├── web_research/           # Web research and analysis
│   ├── data_analysis/          # Data processing and insights
│   ├── calculator/             # Mathematical operations
│   ├── weather/                # Weather information
│   ├── translator/             # Language translation
│   └── coordinator/            # Legacy coordinator
├── tools/                      # Tool implementations
│   ├── base_tool.py           # Base tool class and registry
│   ├── web/                   # Web tools (scraper, browser, navigator)
│   └── data/                  # Data tools (BigQuery, databases, processor)
├── evaluation/                 # Evaluation framework
│   ├── evaluator.py           # Core evaluation logic
│   ├── metrics.py             # Metrics collection and reporting
│   └── test_suite.py          # Test management and suites
├── common/                     # Shared utilities
│   ├── models.py              # Enhanced Pydantic models
│   ├── a2a_protocol_server.py # Full A2A protocol implementation
│   ├── a2a_server.py          # Legacy A2A server
│   ├── a2a_client.py          # A2A client implementation
│   └── session.py             # Session management
├── deployment/                 # Deployment configurations
│   ├── vertex_ai_deploy.py    # Vertex AI deployment script
│   ├── deploy.sh              # Automated deployment script
│   ├── cloudbuild.yaml        # Cloud Build configuration
│   └── Dockerfile.*           # Agent-specific Dockerfiles
├── config/                     # Configuration management
│   └── settings.py            # Centralized settings with validation
├── apps/                       # Streamlit applications
│   ├── chat_ui.py             # Single agent chat interface
│   └── multi_agent_ui.py      # Multi-agent interface
├── scripts/                    # Utility scripts
├── tests/                      # Test files
└── docs/                       # Documentation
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