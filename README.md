# 🤖 AI Architect - Advanced Agent Development Kit

A comprehensive, production-ready implementation of Google's Agent Development Kit (ADK) with advanced multi-agent orchestration, intelligent routing, web research capabilities, data analysis tools, and full A2A (Agent-to-Agent) protocol compliance.

[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)

---

## 📑 Table of Contents

- [Overview](#-overview)
- [Key Features](#-key-features)
- [Architecture](#-architecture)
- [Prerequisites](#-prerequisites)
- [Installation](#-installation)
- [Configuration](#-configuration)
- [Quick Start](#-quick-start)
- [Available Agents](#-available-agents)
- [Tools & Capabilities](#-tools--capabilities)
- [A2A Protocol](#-a2a-protocol-implementation)
- [MCP Integration](#-mcp-model-context-protocol-integration)
- [Development](#-development)
- [Deployment](#-deployment)
- [Testing & Evaluation](#-testing--evaluation)
- [Monitoring & Observability](#-monitoring--observability)
- [Troubleshooting](#-troubleshooting)
- [Contributing](#-contributing)
- [License](#-license)

---

## 🌟 Overview

**AI Architect** is an enterprise-grade agent development framework built on Google's ADK (Agent Development Kit) that provides:

- **🎯 Intelligent Agent Routing**: Automatically route requests to the most appropriate specialized agent
- **🔄 Full A2A Protocol Compliance**: Standardized agent-to-agent communication with JSON-RPC 2.0
- **🧰 Comprehensive Tool Framework**: Web scraping, database integration, data processing, and vision analysis
- **🚀 Production-Ready**: Complete deployment scripts for Vertex AI, Cloud Run, and Docker
- **📊 Built-in Monitoring**: Langfuse integration, health checks, and performance metrics
- **🔌 MCP Integration**: Model Context Protocol support for Notion, Supabase, Firecrawl, and more
- **💡 Multi-Modal Capabilities**: Text, vision, data analysis, and web research in one platform

This project extends the basic ADK concepts with enterprise features, best practices, and real-world agent patterns inspired by production AI systems.

---

## 🚀 Key Features

### Core Infrastructure

#### 🎯 Advanced Router Agent
- **Intelligent Task Analysis**: Automatically determines task complexity and required capabilities
- **Dynamic Agent Selection**: Routes requests to the most appropriate specialized agent
- **Parallel Execution**: Coordinates multiple agents working simultaneously on complex tasks
- **Context Management**: Maintains conversation context across multi-agent interactions
- **Fallback Handling**: Gracefully handles agent failures with automatic retry logic

#### 🔄 Complete A2A Protocol Implementation
- **Standard Endpoints**: `message/send`, `message/stream`, `tasks/get`, `tasks/cancel`
- **JSON-RPC 2.0**: Full compliance with the A2A specification
- **Server-Sent Events**: Real-time streaming with SSE support
- **Task Management**: Complete lifecycle management with task IDs and status tracking
- **Agent Discovery**: Standardized `/.well-known/agent.json` metadata
- **Authentication**: OAuth 2.0 and API key validation support

#### 🧰 Comprehensive Tool Framework
- **Web Tools**: Scraper, browser automation, URL navigation
- **Data Tools**: BigQuery integration, database connectors, data processors
- **Vision Tools**: Image analysis, OCR, document processing, chart interpretation
- **Utility Tools**: Calculator, translator, weather information

### Specialized Agents

#### 1. **Master Architect Agent** 🏗️
The flagship agent for AI system design and architecture:
- Complex system architecture planning
- Technology stack recommendations
- Best practices and patterns guidance
- Scalability and performance analysis
- Integration with Gemini 1.5 Flash and OpenAI GPT-4

#### 2. **Router Agent** 🎯
Intelligent request routing with multi-agent coordination:
- Automatic task complexity analysis
- Dynamic agent selection based on capabilities
- Parallel task execution and coordination
- Context preservation across agent interactions
- Performance monitoring and optimization

#### 3. **Vision Analyst Agent** 👁️
Advanced multi-modal image and document analysis:
- Object detection and scene understanding
- OCR (Optical Character Recognition) in multiple languages
- Document processing and text extraction
- Chart and graph analysis with data insights
- Visual question answering
- Image classification and tagging

#### 4. **Web Research Agent** 🔍
Comprehensive web intelligence and research:
- Multi-source web search and aggregation
- Intelligent content extraction and summarization
- Link discovery and website mapping
- Competitive analysis and market research
- Real-time information gathering
- Citation and source tracking

#### 5. **Data Analysis Agent** 📊
Advanced data processing and insights:
- Statistical analysis and modeling
- Predictive insights and trend detection
- Data quality assessment and cleaning
- Keyword generation and semantic analysis
- Data enhancement and enrichment
- Visualization recommendations

#### 6. **Calculator Agent** 🔢
Mathematical computations and expressions:
- Basic and advanced arithmetic operations
- Algebraic expressions and equation solving
- Statistical calculations
- Unit conversions
- Formula evaluation

#### 7. **Weather Agent** 🌤️
Weather information and forecasts:
- Current weather conditions
- Multi-day forecasts
- Weather alerts and warnings
- Historical weather data
- Location-based weather intelligence

#### 8. **Translator Agent** 🌐
Multi-language translation services:
- 100+ language support
- Context-aware translation
- Idiomatic expression handling
- Technical terminology translation
- Batch translation support

#### 9. **Notion Agent** 📝
Notion workspace integration via MCP:
- Page and database management
- Content creation and updates
- Search and retrieval
- Block-level operations
- Collaborative editing

#### 10. **Knowledge Assistant Agent** 📚
Specialized agents for domain-specific knowledge:
- Code Tutor: Programming education and code review
- Market Analyst: Financial analysis and market insights
- Research Assistant: Academic research and literature review
- Customer Support: Intelligent customer service automation

### Advanced Features

#### 🔐 Security & Authentication
- OAuth 2.0 token generation and validation
- API key authentication with rate limiting
- JWT token management with configurable expiration
- JWKS (JSON Web Key Set) endpoint for key rotation
- Role-based access control (RBAC) ready
- Secure credential management with environment variables

#### 📊 Monitoring & Observability
- **Langfuse Integration**: Complete LLM observability and tracing
- **Performance Metrics**: Request tracking, latency monitoring, success rates
- **Health Checks**: Automated health monitoring with configurable intervals
- **Logging**: Structured logging with multiple levels and formats
- **Evaluation Framework**: Comprehensive testing and metrics collection
- **Grafana Dashboards**: Pre-configured production monitoring (optional)

#### 🔌 MCP (Model Context Protocol) Integration
Seamless integration with external services:
- **Notion API**: Full workspace management
- **Supabase**: Database and authentication
- **Firecrawl**: Advanced web scraping
- **Brave Search**: Privacy-focused search
- **Context7**: Library documentation access

#### 🐳 Production Deployment
- **Docker & Docker Compose**: Containerized deployment
- **Vertex AI**: Google Cloud AI platform deployment
- **Cloud Run**: Serverless deployment with auto-scaling
- **Cloud Build**: Automated CI/CD pipelines
- **Kubernetes**: Enterprise-grade orchestration (manifests included)

---

## 🏗️ Architecture

### System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         Client Layer                             │
│  (Streamlit UI, API Clients, Web Applications)                  │
└────────────────────┬────────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────────┐
│                    A2A Protocol Server                           │
│  • JSON-RPC 2.0  • SSE Streaming  • Task Management             │
└────────────────────┬────────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────────┐
│                      Router Agent                                │
│  • Task Analysis  • Agent Selection  • Parallel Execution       │
└────────────────────┬────────────────────────────────────────────┘
                     │
       ┌─────────────┼─────────────┬──────────────┬──────────┐
       ▼             ▼             ▼              ▼          ▼
┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐
│ Master   │  │ Vision   │  │   Web    │  │  Data    │  │  Other   │
│Architect │  │ Analyst  │  │ Research │  │ Analysis │  │  Agents  │
└─────┬────┘  └─────┬────┘  └─────┬────┘  └─────┬────┘  └─────┬────┘
      │             │              │             │             │
      └─────────────┴──────────────┴─────────────┴─────────────┘
                                   │
                     ┌─────────────┴─────────────┐
                     ▼                           ▼
              ┌──────────────┐          ┌──────────────┐
              │   Tool Layer │          │  MCP Servers │
              │              │          │              │
              │ • Web Tools  │          │ • Notion     │
              │ • Data Tools │          │ • Supabase   │
              │ • Vision     │          │ • Firecrawl  │
              │ • Utilities  │          │ • Brave      │
              └──────────────┘          └──────────────┘
```

### Project Structure

```
ai-architect/
├── adk-agents-boilerplate/          # Main boilerplate directory
│   ├── agents/                      # Agent implementations
│   │   ├── base_agent.py           # Base agent class with ADK integration
│   │   ├── agent_factory.py        # Agent registration and creation
│   │   ├── router/                 # Intelligent router agent
│   │   │   ├── router_agent.py
│   │   │   └── task_analyzer.py
│   │   ├── web_research/           # Web research and analysis
│   │   │   ├── web_research_agent.py
│   │   │   └── research_tools.py
│   │   ├── data_analysis/          # Data processing and insights
│   │   │   ├── data_analysis_agent.py
│   │   │   └── analysis_tools.py
│   │   ├── vision-analyst/         # Vision and image analysis
│   │   │   └── vision_analyst_agent.py
│   │   ├── calculator/             # Mathematical operations
│   │   ├── weather/                # Weather information
│   │   ├── translator/             # Language translation
│   │   ├── coordinator/            # Legacy multi-agent coordinator
│   │   ├── master_architect/       # AI architecture design
│   │   ├── notion/                 # Notion integration
│   │   └── specialized/            # Domain-specific agents
│   │       ├── code-tutor/
│   │       ├── customer/
│   │       ├── data-analyst/
│   │       ├── knowledge-assistant/
│   │       ├── market-analyst/
│   │       └── research-assistant/
│   ├── tools/                      # Tool implementations
│   │   ├── base_tool.py           # Base tool class and registry
│   │   ├── web/                   # Web tools
│   │   │   ├── web_scraper.py
│   │   │   ├── browser_automation.py
│   │   │   └── url_navigator.py
│   │   ├── data/                  # Data tools
│   │   │   ├── bigquery_tool.py
│   │   │   ├── database_tool.py
│   │   │   └── data_processor.py
│   │   └── vision/                # Vision tools
│   │       ├── image_analyzer.py
│   │       └── ocr_tool.py
│   ├── evaluation/                 # Evaluation framework
│   │   ├── evaluator.py           # Core evaluation logic
│   │   ├── metrics.py             # Metrics collection and reporting
│   │   ├── test_suite.py          # Test management and suites
│   │   └── reports/               # Evaluation reports
│   ├── common/                     # Shared utilities
│   │   ├── models.py              # Pydantic models
│   │   ├── a2a_protocol_server.py # Full A2A protocol implementation
│   │   ├── a2a_server.py          # Legacy A2A server
│   │   ├── a2a_client.py          # A2A client implementation
│   │   ├── auth_handler.py        # Authentication and security
│   │   ├── session.py             # Session management
│   │   └── utils.py               # Utility functions
│   ├── deployment/                 # Deployment configurations
│   │   ├── vertex_ai_deploy.py    # Vertex AI deployment script
│   │   ├── deploy.sh              # Automated deployment script
│   │   ├── cloudbuild.yaml        # Cloud Build configuration
│   │   ├── docker-compose.yml     # Multi-container orchestration
│   │   ├── Dockerfile             # Base Docker image
│   │   └── Dockerfile.*           # Agent-specific Dockerfiles
│   ├── config/                     # Configuration management
│   │   ├── settings.py            # Centralized settings
│   │   └── adk_config.py          # ADK-specific configuration
│   ├── apps/                       # Streamlit applications
│   │   ├── chat_ui.py             # Single agent chat interface
│   │   ├── multi_agent_ui.py      # Multi-agent interface
│   │   └── admin_dashboard.py     # Admin monitoring dashboard
│   ├── scripts/                    # Utility scripts
│   │   ├── run_agent.py           # Run single agent (ADK /run endpoint)
│   │   ├── run_a2a_agent.py       # Run single agent (A2A protocol)
│   │   ├── run_all_agents.sh      # Start all agents (ADK mode)
│   │   ├── run_all_a2a_agents.sh  # Start all agents (A2A mode)
│   │   ├── test_complete_a2a.py   # Test complete A2A implementation
│   │   └── test_a2a_vs_run.py     # Compare A2A vs ADK endpoints
│   ├── tests/                      # Test files
│   │   ├── test_agents.py         # Agent tests
│   │   ├── test_tools.py          # Tool tests
│   │   ├── test_a2a_protocol.py   # A2A protocol tests
│   │   └── integration/           # Integration tests
│   ├── docs/                       # Documentation
│   │   ├── ARCHITECTURE.md        # Architecture deep dive
│   │   ├── API_REFERENCE.md       # API documentation
│   │   ├── DEPLOYMENT.md          # Deployment guide
│   │   └── AGENT_DEVELOPMENT.md   # Agent development guide
│   ├── .env.example               # Environment variables template
│   ├── pyproject.toml             # Poetry dependencies
│   ├── poetry.lock                # Locked dependencies
│   └── README.md                  # Boilerplate README
├── .env.example                    # Root environment template
├── .gitignore                      # Git ignore rules
└── README.md                       # This file
```

---

## 📋 Prerequisites

### Required Software

- **Python 3.11+** - Core runtime environment
- **Poetry** - Dependency management and packaging
- **Git** - Version control

### Optional Software

- **Docker & Docker Compose** - For containerized deployment
- **Google Cloud SDK** - For GCP deployment (Vertex AI, Cloud Run)
- **Node.js 18+** - For certain MCP servers
- **PostgreSQL** - For production database (optional, SQLite by default)
- **Redis** - For distributed state management (optional)

### Required API Keys

1. **Google API Key** (Required)
   - Used for: Gemini models, Google Generative AI
   - Get it at: [Google AI Studio](https://makersuite.google.com/app/apikey)

### Optional API Keys

2. **OpenAI API Key** (Optional)
   - Used for: GPT-4, GPT-3.5 powered agents
   - Get it at: [OpenAI Platform](https://platform.openai.com/api-keys)

3. **Langfuse Keys** (Optional)
   - Used for: LLM observability and tracing
   - Get it at: [Langfuse](https://langfuse.com)

4. **OpenWeatherMap API Key** (Optional)
   - Used for: Weather agent
   - Get it at: [OpenWeatherMap](https://openweathermap.org/api)

5. **Notion API Key** (Optional)
   - Used for: Notion integration via MCP
   - Get it at: [Notion Integrations](https://www.notion.so/my-integrations)

6. **Supabase Keys** (Optional)
   - Used for: Supabase integration via MCP
   - Get it at: [Supabase Dashboard](https://supabase.com/dashboard)

---

## 🛠️ Installation

### Method 1: Local Installation (Recommended for Development)

#### Step 1: Clone the Repository

```bash
git clone https://github.com/yourusername/ai-architect.git
cd ai-architect
```

#### Step 2: Install Poetry

```bash
# macOS/Linux
curl -sSL https://install.python-poetry.org | python3 -

# Windows (PowerShell)
(Invoke-WebRequest -Uri https://install.python-poetry.org -UseBasicParsing).Content | py -

# Verify installation
poetry --version
```

#### Step 3: Install Dependencies

```bash
cd adk-agents-boilerplate
poetry install
```

This will create a virtual environment and install all dependencies including:
- Google ADK SDK
- FastAPI and Uvicorn
- Streamlit
- Database drivers (SQLAlchemy, psycopg2, pymongo)
- ML libraries (numpy, pandas, scikit-learn)
- Web scraping tools (selenium, beautifulsoup4)
- Vision libraries (Pillow, opencv-python)
- Monitoring tools (langfuse, prometheus-client)

#### Step 4: Configure Environment Variables

```bash
# Copy the example environment file
cp .env.example .env

# Edit .env with your actual API keys
nano .env  # or use your preferred editor
```

**Minimum required configuration:**
```bash
GOOGLE_API_KEY=your_actual_google_api_key_here
```

#### Step 5: Verify Installation

```bash
# Activate the Poetry shell
poetry shell

# Run tests
poetry run pytest

# Check Python environment
python --version
```

### Method 2: Docker Installation (Recommended for Production)

#### Step 1: Install Docker

Follow the [official Docker installation guide](https://docs.docker.com/get-docker/) for your operating system.

#### Step 2: Configure Environment

```bash
# Copy environment file
cp .env.example .env

# Edit with your API keys
nano .env
```

#### Step 3: Build and Run

```bash
cd adk-agents-boilerplate

# Build all images
docker-compose build

# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop all services
docker-compose down
```

### Method 3: Google Cloud Deployment

See the [Deployment](#-deployment) section for detailed instructions on deploying to Vertex AI, Cloud Run, or Kubernetes.

---

## ⚙️ Configuration

### Environment Variables

The project uses environment variables for all configuration. See `.env.example` for the complete list of available variables.

#### Essential Variables

```bash
# Required
GOOGLE_API_KEY=your_google_api_key_here

# Recommended
OPENAI_API_KEY=your_openai_api_key_here
LANGFUSE_PUBLIC_KEY=your_langfuse_public_key_here
LANGFUSE_SECRET_KEY=your_langfuse_secret_key_here
```

#### Server Configuration

```bash
ADK_HOST=0.0.0.0
ADK_PORT=8000
ADK_WORKERS=1
LOG_LEVEL=INFO
```

#### Agent Configuration

```bash
DEFAULT_MODEL=gemini-1.5-flash-latest
AGENT_TEMPERATURE=0.7
AGENT_MAX_TOKENS=1000
ENABLE_STREAMING=true
```

#### Feature Flags

```bash
ENABLE_WEB_TOOLS=true
ENABLE_DATA_TOOLS=true
ENABLE_VISION_TOOLS=true
ENABLE_MCP_SERVERS=true
PARALLEL_EXECUTION=true
```

### Loading Environment Variables

The project automatically loads environment variables using `python-dotenv`:

```python
from dotenv import load_dotenv
import os

load_dotenv()  # Loads from .env file
api_key = os.getenv("GOOGLE_API_KEY")
```

### Configuration Files

- **`.env`** - Main environment configuration (not committed to git)
- **`.env.example`** - Template with all available variables
- **`config/settings.py`** - Centralized settings with validation
- **`config/adk_config.py`** - ADK-specific configuration

---

## 🚀 Quick Start

### Option 1: Interactive Chat UI

The fastest way to get started:

```bash
# Start all agents
cd adk-agents-boilerplate
./scripts/run_all_agents.sh

# In a new terminal, start the UI
streamlit run apps/chat_ui.py
```

Open http://localhost:8501 in your browser. You can now:
- Select an agent from the sidebar
- Start chatting with AI agents
- View response times and metrics
- Test different agent capabilities

### Option 2: Multi-Agent Orchestration

For complex tasks requiring multiple agents:

```bash
# Start the router and all specialized agents
./scripts/run_all_a2a_agents.sh

# Start the multi-agent UI
streamlit run apps/multi_agent_ui.py
```

Open http://localhost:8502 and watch as the router automatically:
- Analyzes your request
- Routes to appropriate agents
- Coordinates parallel execution
- Aggregates results

### Option 3: Direct API Usage

For programmatic access:

```python
import httpx

# A2A Protocol request
request = {
    "jsonrpc": "2.0",
    "id": "unique-request-id",
    "method": "message/send",
    "params": {
        "message": {
            "parts": [{
                "contentType": "text",
                "content": "Design a scalable microservices architecture for an e-commerce platform"
            }]
        }
    }
}

# Send to Master Architect Agent
response = httpx.post(
    "http://localhost:8000/message/send",
    json=request,
    timeout=60.0
)

result = response.json()
print(result["result"]["message"]["parts"][0]["content"])
```

### Option 4: Docker Quick Start

```bash
# Start everything with Docker
docker-compose up -d

# Access services
# - Chat UI: http://localhost:8501
# - Multi-Agent UI: http://localhost:8502
# - Router Agent: http://localhost:8000
# - Calculator: http://localhost:8001
# - Weather: http://localhost:8002
# - Translator: http://localhost:8003

# View logs
docker-compose logs -f router-agent

# Stop all services
docker-compose down
```

---

## 🤖 Available Agents

### Production Agents

| Agent | Port | Description | Key Capabilities |
|-------|------|-------------|------------------|
| **Master Architect** | 8000 | AI system design and architecture | System design, tech stack recommendations, best practices |
| **Router** | 8000 | Intelligent request routing | Task analysis, agent selection, parallel coordination |
| **Vision Analyst** | 8010 | Image and document analysis | OCR, object detection, chart analysis, document processing |
| **Web Research** | 8020 | Web intelligence and research | Multi-source search, content extraction, competitive analysis |
| **Data Analysis** | 8030 | Data processing and insights | Statistical analysis, predictive insights, data enhancement |
| **Calculator** | 8001 | Mathematical computations | Arithmetic, algebra, statistics, unit conversion |
| **Weather** | 8002 | Weather information | Current conditions, forecasts, alerts |
| **Translator** | 8003 | Language translation | 100+ languages, context-aware translation |
| **Notion** | 8040 | Notion workspace management | Page management, database operations, search |

### Specialized Domain Agents

| Agent | Directory | Domain | Use Cases |
|-------|-----------|--------|-----------|
| **Code Tutor** | `agents/code-tutor/` | Software Development | Code review, programming education, debugging |
| **Market Analyst** | `agents/market-analyst/` | Finance | Market analysis, financial insights, trend detection |
| **Research Assistant** | `agents/research-assistant/` | Academia | Literature review, research methodology, citation management |
| **Customer Support** | `agents/customer/` | Business | Customer service automation, ticket handling, FAQ |
| **Knowledge Assistant** | `agents/knowledge-assistant/` | General Knowledge | Information retrieval, question answering, knowledge synthesis |
| **Data Analyst** | `agents/data-analyst/` | Analytics | Advanced analytics, machine learning, data visualization |

---

## 🧰 Tools & Capabilities

### Web Tools

#### Web Scraper
```python
from tools.web.web_scraper import WebScraperTool

scraper = WebScraperTool()
result = scraper.scrape_url(
    url="https://example.com",
    selector=".content"
)
```

**Features:**
- CSS selector support
- JavaScript rendering
- Rate limiting
- Error handling and retries
- Content extraction and cleaning

#### Browser Automation
```python
from tools.web.browser_automation import BrowserTool

browser = BrowserTool()
result = browser.navigate_and_extract(
    url="https://example.com",
    actions=["click:.button", "wait:5", "extract:.result"]
)
```

**Features:**
- Selenium-based automation
- Headless mode support
- Complex user interactions
- Screenshot capture
- Cookie management

#### URL Navigator
```python
from tools.web.url_navigator import URLNavigator

navigator = URLNavigator()
urls = navigator.discover_urls(
    base_url="https://example.com",
    max_depth=2
)
```

**Features:**
- Sitemap discovery
- Link crawling
- URL filtering
- Depth-limited exploration
- Robots.txt compliance

### Data Tools

#### BigQuery Integration
```python
from tools.data.bigquery_tool import BigQueryTool

bq = BigQueryTool(project_id="your-project")
results = bq.query(
    "SELECT * FROM dataset.table LIMIT 100"
)
```

**Features:**
- Direct BigQuery access
- Query execution
- Dataset management
- Cost estimation
- Result caching

#### Database Tool
```python
from tools.data.database_tool import DatabaseTool

db = DatabaseTool(connection_string="postgresql://...")
results = db.execute_query("SELECT * FROM users")
```

**Supported Databases:**
- PostgreSQL
- MySQL
- SQLite
- MongoDB
- Redis

#### Data Processor
```python
from tools.data.data_processor import DataProcessor

processor = DataProcessor()
enhanced_data = processor.enhance_data(
    data=raw_data,
    operations=["clean", "analyze", "generate_keywords"]
)
```

**Features:**
- Data cleaning and normalization
- Statistical analysis
- Keyword generation
- Trend detection
- Data quality assessment

### Vision Tools

#### Image Analyzer
```python
from tools.vision.image_analyzer import ImageAnalyzer

analyzer = ImageAnalyzer()
result = analyzer.analyze_image(
    image_path="path/to/image.jpg",
    tasks=["objects", "scene", "text"]
)
```

**Capabilities:**
- Object detection
- Scene understanding
- Text extraction (OCR)
- Face detection
- Image classification

#### OCR Tool
```python
from tools.vision.ocr_tool import OCRTool

ocr = OCRTool()
text = ocr.extract_text(
    image_path="document.jpg",
    language="en"
)
```

**Features:**
- Multi-language support (100+ languages)
- Handwriting recognition
- Layout preservation
- Table extraction
- PDF support

---

## 🔄 A2A Protocol Implementation

### Overview

This project implements the complete Agent-to-Agent (A2A) protocol specification, enabling standardized communication between AI agents.

### A2A vs ADK `/run` Endpoint

| Aspect | A2A Protocol | ADK `/run` Endpoint |
|--------|-------------|-------------------|
| **Compliance** | ✅ Official A2A specification | ❌ Custom implementation |
| **Endpoints** | `message/send`, `message/stream`, `tasks/*` | `/run` only |
| **Request Format** | JSON-RPC 2.0 | Simple JSON |
| **Task Management** | Full lifecycle with task IDs | Direct response only |
| **Streaming** | Server-Sent Events (SSE) | Basic response |
| **Discovery** | Standardized metadata | Basic info endpoint |
| **Authentication** | OAuth 2.0 + API keys | Basic auth |
| **Use Case** | Production multi-agent systems | Development/prototyping |

### Core A2A Endpoints

#### 1. Message Send (`/message/send`)
Send a message and receive a complete response.

```python
request = {
    "jsonrpc": "2.0",
    "id": "request-123",
    "method": "message/send",
    "params": {
        "message": {
            "parts": [
                {
                    "contentType": "text",
                    "content": "Your message here"
                }
            ]
        },
        "context": {
            "sessionId": "session-456"
        }
    }
}

response = requests.post(
    "http://localhost:8000/message/send",
    json=request
)
```

#### 2. Message Stream (`/message/stream`)
Stream responses in real-time using Server-Sent Events.

```python
import sseclient

request = {
    "jsonrpc": "2.0",
    "id": "stream-123",
    "method": "message/stream",
    "params": {
        "message": {
            "parts": [{"contentType": "text", "content": "Stream this"}]
        }
    }
}

response = requests.post(
    "http://localhost:8000/message/stream",
    json=request,
    stream=True
)

client = sseclient.SSEClient(response)
for event in client.events():
    print(event.data)
```

#### 3. Tasks Get (`/tasks/get`)
Retrieve the status and result of a task.

```python
request = {
    "jsonrpc": "2.0",
    "id": "task-status-123",
    "method": "tasks/get",
    "params": {
        "taskId": "task-abc-123"
    }
}

response = requests.post(
    "http://localhost:8000/tasks/get",
    json=request
)
```

#### 4. Tasks Cancel (`/tasks/cancel`)
Cancel a running task.

```python
request = {
    "jsonrpc": "2.0",
    "id": "cancel-123",
    "method": "tasks/cancel",
    "params": {
        "taskId": "task-abc-123"
    }
}

response = requests.post(
    "http://localhost:8000/tasks/cancel",
    json=request
)
```

#### 5. Agent Discovery (`/.well-known/agent.json`)
Retrieve agent metadata and capabilities.

```python
response = requests.get(
    "http://localhost:8000/.well-known/agent.json"
)

metadata = response.json()
print(metadata["name"])
print(metadata["capabilities"])
```

### Authentication Endpoints

#### OAuth Token Generation
```python
data = {
    "grant_type": "client_credentials",
    "client_id": "your_client_id",
    "client_secret": "your_client_secret"
}

response = requests.post(
    "http://localhost:8000/auth/token",
    data=data
)

token = response.json()["access_token"]
```

#### API Key Validation
```python
headers = {
    "X-API-Key": "your_api_key"
}

response = requests.post(
    "http://localhost:8000/auth/validate-key",
    headers=headers
)
```

### Running Agents with A2A Protocol

```bash
# Start individual agent with A2A protocol
python scripts/run_a2a_agent.py router --port 8000

# Start all agents with A2A protocol
./scripts/run_all_a2a_agents.sh

# Test A2A implementation
python scripts/test_complete_a2a.py
```

---

## 🔌 MCP (Model Context Protocol) Integration

### Overview

The project integrates with Model Context Protocol (MCP) servers to provide extended capabilities through standardized interfaces.

### Configured MCP Servers

#### 1. Notion Integration
```python
# Use the Notion agent
response = notion_agent.process(
    "Create a new page in my workspace titled 'Meeting Notes'"
)
```

**Capabilities:**
- Page creation and management
- Database queries
- Block-level operations
- Search functionality
- Comments management

#### 2. Supabase Integration
```python
# Database operations through Supabase
response = supabase_agent.process(
    "Query the users table for active subscriptions"
)
```

**Capabilities:**
- Database queries
- Real-time subscriptions
- Authentication management
- Storage operations

#### 3. Firecrawl Integration
```python
# Advanced web scraping
response = firecrawl_agent.process(
    "Scrape and analyze the homepage of example.com"
)
```

**Capabilities:**
- JavaScript rendering
- Dynamic content extraction
- Multi-page crawling
- Structured data extraction

#### 4. Brave Search
```python
# Privacy-focused search
response = brave_agent.process(
    "Search for recent AI research papers"
)
```

**Capabilities:**
- Web search
- News search
- Image search
- Ad-free results

### Adding New MCP Servers

1. Install MCP server package
2. Configure in `config/settings.py`
3. Add server credentials to `.env`
4. Create agent wrapper in `agents/`

---

## 💻 Development

### Creating a New Agent

#### Step 1: Create Agent Class

```python
# agents/my_agent/my_agent.py
from agents.base_agent import BaseAgent
from agents.agent_factory import AgentFactory
from typing import List

class MyCustomAgent(BaseAgent):
    """My custom agent description."""

    def __init__(self, **kwargs):
        super().__init__(
            name="my_custom_agent",
            description="A custom agent for specific tasks",
            tools=[my_tool_function],
            **kwargs
        )

    def get_default_instruction(self) -> str:
        """Return the system instruction for this agent."""
        return """
        You are a specialized agent that...
        Your capabilities include...
        """

    def get_capabilities(self) -> List[str]:
        """Return list of agent capabilities."""
        return [
            "capability_1",
            "capability_2",
            "capability_3"
        ]

    async def process_request(self, message: str, context: dict) -> str:
        """Process a request and return response."""
        # Your custom logic here
        response = await self.generate_response(message, context)
        return response

# Register the agent
AgentFactory.register("my_custom_agent", MyCustomAgent)
```

#### Step 2: Create Agent Tool

```python
# agents/my_agent/tools.py
from tools.base_tool import BaseTool

class MyCustomTool(BaseTool):
    """Tool for specific functionality."""

    def __init__(self):
        super().__init__(
            name="my_custom_tool",
            description="Performs specific operations"
        )

    async def execute(self, **kwargs) -> dict:
        """Execute the tool."""
        # Tool logic here
        result = perform_operation(kwargs)
        return {"success": True, "data": result}
```

#### Step 3: Create Configuration

```python
# agents/my_agent/.env.example
# My Custom Agent Configuration
MY_AGENT_API_KEY=your_api_key_here
MY_AGENT_SETTING=value
```

#### Step 4: Add Tests

```python
# tests/test_my_agent.py
import pytest
from agents.my_agent import MyCustomAgent

@pytest.mark.asyncio
async def test_my_agent():
    agent = MyCustomAgent(agent_id="test")
    response = await agent.process_request(
        "test message",
        {}
    )
    assert response is not None
    assert len(response) > 0
```

#### Step 5: Register in Factory

```python
# agents/__init__.py
from agents.my_agent import MyCustomAgent

__all__ = ["MyCustomAgent"]
```

#### Step 6: Run Your Agent

```bash
# ADK /run endpoint
python scripts/run_agent.py my_custom_agent --port 8050

# A2A protocol
python scripts/run_a2a_agent.py my_custom_agent --port 8050
```

### Creating a New Tool

```python
# tools/my_category/my_tool.py
from tools.base_tool import BaseTool, register_tool

@register_tool
class MyNewTool(BaseTool):
    """Tool description."""

    name = "my_new_tool"
    description = "What this tool does"

    async def execute(
        self,
        param1: str,
        param2: int = 10
    ) -> dict:
        """
        Execute the tool.

        Args:
            param1: Description of param1
            param2: Description of param2

        Returns:
            Dictionary with results
        """
        # Tool implementation
        result = process_data(param1, param2)

        return {
            "success": True,
            "data": result,
            "metadata": {}
        }
```

### Development Workflow

```bash
# 1. Create feature branch
git checkout -b feature/my-new-agent

# 2. Set up development environment
poetry install
poetry shell

# 3. Run in development mode with hot reload
export HOT_RELOAD=true
python scripts/run_agent.py my_agent --port 8000

# 4. Run tests
poetry run pytest tests/test_my_agent.py -v

# 5. Format code
poetry run black agents/my_agent/
poetry run isort agents/my_agent/

# 6. Lint code
poetry run pylint agents/my_agent/
poetry run mypy agents/my_agent/

# 7. Commit changes
git add .
git commit -m "feat: add my new agent"

# 8. Push and create PR
git push origin feature/my-new-agent
```

---

## 🚀 Deployment

### Docker Deployment

#### Single Agent

```bash
# Build
docker build -t my-agent -f deployment/Dockerfile.agent .

# Run
docker run -p 8000:8000 \
  -e GOOGLE_API_KEY=your_key \
  my-agent
```

#### Multi-Agent System

```bash
# Start all services
docker-compose up -d

# Scale specific agent
docker-compose up -d --scale router-agent=3

# View logs
docker-compose logs -f

# Stop all
docker-compose down
```

### Vertex AI Deployment

```bash
# Configure GCP
gcloud config set project YOUR_PROJECT_ID

# Deploy to Vertex AI
cd deployment
python vertex_ai_deploy.py \
  --agent-name router \
  --region us-central1 \
  --machine-type n1-standard-4

# Or use the script
./deploy.sh --platform vertex --agent router
```

### Cloud Run Deployment

```bash
# Build and deploy
gcloud builds submit --config deployment/cloudbuild.yaml

# Or use the deployment script
./deployment/deploy.sh --platform cloudrun --agent router
```

### Kubernetes Deployment

```bash
# Apply configurations
kubectl apply -f deployment/k8s/

# Check status
kubectl get pods -n ai-architect

# View logs
kubectl logs -f deployment/router-agent -n ai-architect

# Scale deployment
kubectl scale deployment router-agent --replicas=3 -n ai-architect
```

---

## 🧪 Testing & Evaluation

### Running Tests

```bash
# Run all tests
poetry run pytest

# Run specific test file
poetry run pytest tests/test_agents.py

# Run with coverage
poetry run pytest --cov=agents --cov-report=html

# Run integration tests
poetry run pytest tests/integration/ -v

# Run performance tests
poetry run pytest tests/performance/ --benchmark
```

### Evaluation Framework

```python
from evaluation.evaluator import AgentEvaluator
from evaluation.test_suite import TestSuite

# Create evaluator
evaluator = AgentEvaluator(agent_name="router")

# Load test suite
test_suite = TestSuite.from_file("tests/router_tests.json")

# Run evaluation
results = await evaluator.evaluate(test_suite)

# Generate report
evaluator.generate_report(
    results,
    format="markdown",
    output="evaluation_report.md"
)
```

### Test Suites

```json
{
  "name": "Router Agent Tests",
  "tests": [
    {
      "id": "test-1",
      "input": "Calculate 25% of 180",
      "expected_agent": "calculator",
      "expected_contains": ["45"],
      "timeout": 10
    },
    {
      "id": "test-2",
      "input": "What's the weather in Tokyo?",
      "expected_agent": "weather",
      "expected_contains": ["Tokyo", "temperature"],
      "timeout": 15
    }
  ]
}
```

### Performance Metrics

The evaluation framework tracks:
- **Response Time**: Latency for each request
- **Success Rate**: Percentage of successful completions
- **Agent Selection Accuracy**: Correct routing percentage
- **Token Usage**: Input/output tokens per request
- **Cost Estimation**: Estimated API costs
- **Error Rates**: Types and frequency of errors

---

## 📊 Monitoring & Observability

### Langfuse Integration

```python
# Automatic tracing with Langfuse
from common.langfuse_client import init_langfuse

# Initialize (done automatically if enabled in .env)
langfuse = init_langfuse()

# All agent calls are automatically traced
response = await agent.process_request(message, context)

# View traces at https://cloud.langfuse.com
```

### Health Checks

```bash
# Check agent health
curl http://localhost:8000/health

# Response
{
  "status": "healthy",
  "agent": "router",
  "version": "1.0.0",
  "uptime": 3600,
  "requests_handled": 1234,
  "error_rate": 0.02
}
```

### Metrics Endpoint

```bash
# Prometheus metrics
curl http://localhost:8000/metrics

# Sample output
# HELP agent_requests_total Total agent requests
# TYPE agent_requests_total counter
agent_requests_total{agent="router",status="success"} 1234
agent_requests_total{agent="router",status="error"} 23

# HELP agent_response_time_seconds Agent response time
# TYPE agent_response_time_seconds histogram
agent_response_time_seconds_bucket{agent="router",le="0.5"} 456
```

### Logging

```python
# Structured logging
import logging

logger = logging.getLogger(__name__)

logger.info(
    "Agent request processed",
    extra={
        "agent": "router",
        "request_id": "req-123",
        "latency_ms": 234,
        "tokens": 450
    }
)
```

---

## 🔧 Troubleshooting

### Common Issues

#### Issue: "GOOGLE_API_KEY environment variable not set"

**Solution:**
```bash
# Ensure .env file exists
cp .env.example .env

# Add your API key
echo "GOOGLE_API_KEY=your_key_here" >> .env

# Verify it's loaded
poetry run python -c "import os; print(os.getenv('GOOGLE_API_KEY'))"
```

#### Issue: Port already in use

**Solution:**
```bash
# Find process using the port
lsof -i :8000

# Kill the process
kill -9 <PID>

# Or use a different port
python scripts/run_agent.py router --port 8888
```

#### Issue: Agent not responding

**Solution:**
```bash
# Check agent logs
tail -f logs/agent.log

# Check health endpoint
curl http://localhost:8000/health

# Restart agent
docker-compose restart router-agent
```

#### Issue: Out of memory errors

**Solution:**
```bash
# Increase memory limit in docker-compose.yml
services:
  router-agent:
    mem_limit: 4g

# Or adjust agent settings
export MAX_MEMORY_MB=4096
export AGENT_MAX_TOKENS=500
```

### Debug Mode

```bash
# Enable debug mode
export DEBUG=true
export LOG_LEVEL=DEBUG

# Run with verbose output
python scripts/run_agent.py router --port 8000 --debug

# Enable request tracing
export LANGFUSE_ENABLED=true
```

### Getting Help

- **Documentation**: Check the `docs/` directory
- **Issues**: Open an issue on GitHub
- **Discussions**: Join GitHub Discussions
- **Discord**: Join our community server (link in repo)

---

## 🤝 Contributing

We welcome contributions! Here's how to get started:

### Development Setup

```bash
# Fork and clone
git clone https://github.com/yourusername/ai-architect.git
cd ai-architect

# Create virtual environment
poetry install

# Install pre-commit hooks
poetry run pre-commit install

# Create feature branch
git checkout -b feature/my-feature
```

### Code Style

- **Python**: Follow PEP 8, use Black formatter
- **Imports**: Sorted with isort
- **Type Hints**: Required for all functions
- **Docstrings**: Google style docstrings
- **Tests**: Required for new features

### Pull Request Process

1. Create a feature branch
2. Make your changes
3. Add tests
4. Run linters and tests
5. Update documentation
6. Submit PR with clear description

### Areas for Contribution

- 🤖 New specialized agents
- 🧰 Additional tools and integrations
- 📚 Documentation improvements
- 🐛 Bug fixes
- ✨ Performance optimizations
- 🧪 Additional tests

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

- **Google ADK Team**: For the Agent Development Kit framework
- **A2A Protocol**: For standardized agent communication
- **Model Context Protocol**: For MCP specification
- **Open Source Community**: For the amazing tools and libraries

---

## 📚 Additional Resources

- [Google ADK Documentation](https://github.com/google/adk)
- [A2A Protocol Specification](https://github.com/google-a2a/a2a-spec)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Langfuse Documentation](https://langfuse.com/docs)
- [Streamlit Documentation](https://docs.streamlit.io/)

---

## 🗺️ Roadmap

### Current Version (v1.0)
- ✅ Complete A2A protocol implementation
- ✅ 10+ production-ready agents
- ✅ Comprehensive tool framework
- ✅ MCP integration
- ✅ Docker deployment
- ✅ Evaluation framework

### Upcoming (v1.1)
- 🔄 Memory and context persistence
- 🔄 Multi-turn conversation management
- 🔄 Agent marketplace
- 🔄 Enhanced security features
- 🔄 GraphQL API

### Future (v2.0)
- 📋 Agent composition framework
- 📋 Visual agent builder
- 📋 Distributed agent execution
- 📋 Enterprise authentication (SSO)
- 📋 Advanced monitoring dashboard

---

## 💬 Support

For questions, issues, or feature requests:

- 📧 Email: support@ai-architect.dev
- 💬 Discord: [Join our community](https://discord.gg/ai-architect)
- 🐛 Issues: [GitHub Issues](https://github.com/yourusername/ai-architect/issues)
- 📖 Docs: [Full Documentation](https://docs.ai-architect.dev)

---

**Made with ❤️ by the AI Architect Team**

Star ⭐ this repo if you find it useful!
