#!/usr/bin/env python3
"""
Master Architect Demo - Works without API key
Shows the full 8-step workflow with example responses
"""

import streamlit as st
import asyncio
from typing import AsyncGenerator
import sys
import os
import gc
import psutil
import time

# Add the parent directory to the path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from common.models import ChatMessage, ChatSession, MessageRole

def get_memory_usage():
    """Get current memory usage in MB"""
    process = psutil.Process(os.getpid())
    return process.memory_info().rss / 1024 / 1024

class DemoMasterArchitectAgent:
    """Demo Master Architect with rich example responses"""
    
    def __init__(self, agent_id: str, config: dict):
        self.agent_id = agent_id
        self.config = config
        self.conversation_history = []
        self.workflow_state = {}
    
    async def process_streaming(
        self, 
        message: str, 
        session: ChatSession,
        stream_handler=None
    ) -> AsyncGenerator[ChatMessage, None]:
        """Process message with streaming response"""
        
        # Get appropriate response
        response = self._get_detailed_response(message)
        
        # Stream the response word by word
        for word in response.split():
            yield ChatMessage(role=MessageRole.ASSISTANT, content=word + " ")
            await asyncio.sleep(0.01)  # Faster streaming for demo
        
        # Save to history
        self.conversation_history.append({"role": "user", "content": message})
        self.conversation_history.append({"role": "assistant", "content": response})
    
    def _get_detailed_response(self, message: str) -> str:
        """Generate detailed demo responses"""
        message_lower = message.lower()
        
        if "help" in message_lower or "what can" in message_lower or "start" in message_lower:
            return """Welcome to Master Architect v2.0! 🏗️

I'm here to help you design and build custom AI agents through our comprehensive 8-step workflow:

**1. 📋 Understanding Requirements** - We'll clarify exactly what your agent needs to do
**2. 🔍 Domain Analysis** - Identify the problem space, constraints, and opportunities
**3. 🎯 Capability Design** - Define specific features and behaviors
**4. 🛠️ Tool Selection** - Choose the right tools and integrations
**5. 🏗️ Architecture Creation** - Design the system structure
**6. 💻 Implementation** - Build the agent with clean, maintainable code
**7. 🧪 Testing & Validation** - Ensure quality and reliability
**8. 🚀 Deployment Planning** - Prepare for production use

**Popular agent types I can help you design:**
- 🤖 Customer Service Agents
- 📊 Data Analysis Assistants
- 🔍 Research Agents
- 📝 Content Creation Agents
- 🎓 Educational Tutors
- 🛡️ Security Monitoring Agents

What type of agent would you like to design today?"""

        elif "customer service" in message_lower or "support" in message_lower:
            return """Excellent choice! Let's design a Customer Service Agent together. 🤖

**Step 1: Understanding Requirements**

Based on best practices, here's what I recommend for your customer service agent:

**Core Requirements:**
- **24/7 Availability**: Handle inquiries round the clock
- **Multi-language Support**: Serve global customers
- **Sentiment Analysis**: Detect frustrated customers for priority handling
- **Context Retention**: Remember conversation history
- **Escalation Logic**: Know when to transfer to human agents

**Step 2: Domain Analysis**

**Industry Considerations:**
- E-commerce: Order tracking, returns, product inquiries
- SaaS: Technical support, billing, feature requests
- Healthcare: Appointment scheduling, basic health queries
- Banking: Balance inquiries, transaction history, security

**Step 3: Key Capabilities**

```python
class CustomerServiceAgent:
    capabilities = {
        "natural_language": "Understanding customer intent",
        "knowledge_base": "Access to product/service information",
        "ticket_management": "Create and track support tickets",
        "sentiment_analysis": "Detect customer emotions",
        "personalization": "Tailor responses to customer history"
    }
```

**Step 4: Recommended Tools**
- **NLP Engine**: LangChain or Google Dialogflow
- **Database**: PostgreSQL for customer data
- **Analytics**: Mixpanel for conversation insights
- **Integration**: REST APIs for CRM systems

Would you like me to continue with the architecture design (Step 5)?"""

        elif "data analysis" in message_lower or "data analyst" in message_lower:
            return """Perfect! Let's create a Data Analysis Agent. 📊

**Step 1: Understanding Requirements**

A modern data analysis agent should handle:
- **Multiple Data Sources**: CSV, Excel, JSON, SQL databases, APIs
- **Automated Insights**: Detect patterns and anomalies
- **Natural Language Queries**: "Show me sales trends for Q3"
- **Visualization**: Generate charts and dashboards
- **Report Generation**: Automated summaries and recommendations

**Step 2: Domain Analysis**

**Key Use Cases:**
- Business Intelligence: KPIs, performance metrics
- Scientific Research: Statistical analysis, hypothesis testing
- Financial Analysis: Risk assessment, portfolio analysis
- Marketing Analytics: Campaign performance, customer segmentation

**Step 3: Core Capabilities**

```python
class DataAnalysisAgent:
    def __init__(self):
        self.capabilities = [
            "data_ingestion",     # Load from multiple sources
            "data_cleaning",      # Handle missing values, outliers
            "statistical_analysis", # Mean, median, correlation
            "ml_insights",        # Clustering, forecasting
            "visualization",      # Charts, graphs, dashboards
            "natural_language"    # Query understanding
        ]
```

**Step 4: Essential Tools**

```yaml
tools:
  data_processing:
    - pandas: Data manipulation
    - numpy: Numerical computations
    - polars: High-performance dataframes
  
  visualization:
    - plotly: Interactive charts
    - matplotlib: Static plots
    - dash: Web dashboards
  
  ml_libraries:
    - scikit-learn: ML algorithms
    - statsmodels: Statistical tests
    - prophet: Time series forecasting
  
  databases:
    - sqlalchemy: SQL connectivity
    - pymongo: MongoDB integration
    - redis: Caching layer
```

**Step 5: Architecture Design**

```
┌─────────────────┐     ┌──────────────────┐
│   User Query    │────▶│  NLP Processor   │
└─────────────────┘     └──────────────────┘
                               │
                               ▼
                        ┌──────────────────┐
                        │ Intent Analyzer  │
                        └──────────────────┘
                               │
        ┌──────────────────────┼──────────────────────┐
        ▼                      ▼                      ▼
┌───────────────┐   ┌───────────────┐   ┌───────────────┐
│ Data Loader   │   │ Analysis Engine│   │ Visualizer    │
└───────────────┘   └───────────────┘   └───────────────┘
        │                      │                      │
        └──────────────────────┼──────────────────────┘
                               ▼
                        ┌──────────────────┐
                        │ Report Generator │
                        └──────────────────┘
```

Shall I proceed with implementation details (Step 6)?"""

        elif "code review" in message_lower or "code analysis" in message_lower:
            return """Great choice! A Code Review Agent is invaluable for maintaining code quality. 👨‍💻

**Step 1: Understanding Requirements**

**Core Functions:**
- **Syntax Analysis**: Detect errors and potential bugs
- **Style Checking**: Enforce coding standards (PEP8, ESLint, etc.)
- **Security Scanning**: Identify vulnerabilities
- **Performance Analysis**: Spot inefficient code patterns
- **Documentation Check**: Ensure proper comments and docstrings
- **Test Coverage**: Verify adequate testing

**Step 2: Domain Analysis**

**Supported Languages:**
- Python: Most popular for AI/ML projects
- JavaScript/TypeScript: Web development
- Java: Enterprise applications
- Go: Cloud-native services
- Rust: System programming

**Step 3: Key Capabilities**

```python
class CodeReviewAgent:
    def __init__(self):
        self.analyzers = {
            "static_analysis": self.check_syntax_errors,
            "code_smell_detection": self.find_code_smells,
            "security_audit": self.scan_vulnerabilities,
            "complexity_analysis": self.measure_complexity,
            "dependency_check": self.analyze_dependencies,
            "test_coverage": self.calculate_coverage
        }
    
    def review_code(self, code_path):
        results = {
            "critical_issues": [],
            "warnings": [],
            "suggestions": [],
            "metrics": {}
        }
        return results
```

**Step 4: Recommended Tools**

```yaml
analysis_tools:
  static_analysis:
    - pylint: Python linting
    - mypy: Type checking
    - bandit: Security linting
    - sonarqube: Multi-language analysis
  
  ast_tools:
    - ast: Python AST parsing
    - babel: JavaScript parsing
    - tree-sitter: Universal parser
  
  security:
    - semgrep: Pattern-based analysis
    - snyk: Vulnerability detection
    - gitleaks: Secret scanning
```

**Step 5: Architecture Design**

```
Code Input ──▶ Parser ──▶ AST Generator
                              │
                              ▼
                    ┌─────────────────────┐
                    │  Analysis Pipeline  │
                    ├─────────────────────┤
                    │ • Syntax Checker    │
                    │ • Style Analyzer    │
                    │ • Security Scanner  │
                    │ • Complexity Meter  │
                    │ • Test Coverage     │
                    └─────────────────────┘
                              │
                              ▼
                    ┌─────────────────────┐
                    │  Report Generator   │
                    │ • Priority Issues   │
                    │ • Code Suggestions  │
                    │ • Metrics Dashboard │
                    └─────────────────────┘
```

Would you like to see the implementation approach (Step 6)?"""

        elif "architecture" in message_lower or "continue" in message_lower or "step 5" in message_lower:
            return """**Step 5: Architecture Creation** 🏗️

Let me design a comprehensive architecture for your agent:

**Microservices Architecture Pattern**

```
┌─────────────────────────────────────────────────────────┐
│                    API Gateway                          │
│              (Authentication & Routing)                 │
└─────────────────────────────────────────────────────────┘
                            │
        ┌───────────────────┼───────────────────┐
        ▼                   ▼                   ▼
┌─────────────┐   ┌─────────────┐   ┌─────────────┐
│   Core      │   │   NLP       │   │   Data      │
│   Service   │   │   Service   │   │   Service   │
│             │   │             │   │             │
│ • Workflow  │   │ • Intent    │   │ • Storage   │
│ • Logic     │   │ • Entity    │   │ • Processing│
│ • State     │   │ • Sentiment │   │ • Analytics │
└─────────────┘   └─────────────┘   └─────────────┘
        │                   │                   │
        └───────────────────┼───────────────────┘
                            ▼
                  ┌─────────────────┐
                  │   Message Bus   │
                  │   (RabbitMQ)    │
                  └─────────────────┘
                            │
                  ┌─────────┴─────────┐
                  ▼                   ▼
          ┌─────────────┐   ┌─────────────┐
          │  Monitoring │   │   Logging   │
          │  (Grafana)  │   │   (ELK)     │
          └─────────────┘   └─────────────┘
```

**Key Design Patterns:**

1. **Event-Driven Architecture**
   - Async message processing
   - Event sourcing for audit trails
   - CQRS for read/write optimization

2. **Repository Pattern**
   ```python
   class AgentRepository:
       def save_conversation(self, session_id, messages):
           # Implementation
       
       def get_history(self, session_id):
           # Implementation
   ```

3. **Strategy Pattern for Tools**
   ```python
   class ToolStrategy:
       def execute(self, input_data):
           raise NotImplementedError
   
   class DatabaseTool(ToolStrategy):
       def execute(self, query):
           return self.db.execute(query)
   ```

**Next: Implementation (Step 6)?**"""

        elif "implement" in message_lower or "step 6" in message_lower or "code" in message_lower:
            return """**Step 6: Implementation** 💻

Here's a production-ready implementation structure:

**Project Structure:**
```
my-agent/
├── src/
│   ├── core/
│   │   ├── __init__.py
│   │   ├── agent.py
│   │   ├── workflow.py
│   │   └── state_manager.py
│   ├── services/
│   │   ├── nlp_service.py
│   │   ├── data_service.py
│   │   └── tool_service.py
│   ├── tools/
│   │   ├── base_tool.py
│   │   ├── database_tool.py
│   │   └── api_tool.py
│   └── utils/
│       ├── logger.py
│       └── config.py
├── tests/
├── docker/
├── requirements.txt
└── README.md
```

**Core Agent Implementation:**

```python
# src/core/agent.py
from typing import List, Dict, Any
from datetime import datetime
import asyncio

class MasterAgent:
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.tools = self._load_tools()
        self.memory = ConversationMemory()
        self.state_manager = StateManager()
    
    async def process_message(self, message: str, session_id: str) -> str:
        \"\"\"Main entry point for processing user messages\"\"\"
        
        # Step 1: Update conversation context
        self.memory.add_message(session_id, "user", message)
        
        # Step 2: Analyze intent
        intent = await self.nlp_service.analyze_intent(message)
        
        # Step 3: Execute workflow based on intent
        workflow = self.get_workflow(intent)
        result = await workflow.execute(
            message=message,
            context=self.memory.get_context(session_id),
            tools=self.tools
        )
        
        # Step 4: Generate response
        response = await self.generate_response(result)
        
        # Step 5: Update memory
        self.memory.add_message(session_id, "assistant", response)
        
        return response
    
    def _load_tools(self) -> Dict[str, Tool]:
        \"\"\"Load and initialize all available tools\"\"\"
        tools = {}
        for tool_config in self.config['tools']:
            tool_class = get_tool_class(tool_config['type'])
            tools[tool_config['name']] = tool_class(tool_config)
        return tools
```

**Workflow Implementation:**

```python
# src/core/workflow.py
class Workflow:
    def __init__(self, steps: List[WorkflowStep]):
        self.steps = steps
    
    async def execute(self, **kwargs) -> Dict[str, Any]:
        context = kwargs
        
        for step in self.steps:
            try:
                result = await step.execute(context)
                context.update(result)
            except Exception as e:
                return self.handle_error(e, step, context)
        
        return context
```

**Would you like to see Testing & Validation (Step 7)?**"""

        elif "test" in message_lower or "step 7" in message_lower or "validation" in message_lower:
            return """**Step 7: Testing & Validation** 🧪

Comprehensive testing ensures your agent works reliably:

**Testing Strategy:**

**1. Unit Tests**
```python
# tests/test_agent.py
import pytest
from src.core.agent import MasterAgent

class TestMasterAgent:
    @pytest.fixture
    def agent(self):
        config = {
            "name": "test-agent",
            "tools": [{"type": "database", "name": "db"}]
        }
        return MasterAgent(config)
    
    async def test_process_message(self, agent):
        response = await agent.process_message(
            "What's the weather?",
            "test-session"
        )
        assert response is not None
        assert len(response) > 0
    
    async def test_error_handling(self, agent):
        response = await agent.process_message(
            "trigger_error",
            "test-session"
        )
        assert "I encountered an issue" in response
```

**2. Integration Tests**
```python
# tests/test_integration.py
async def test_full_conversation_flow():
    agent = create_test_agent()
    session = "test-session"
    
    # Test multi-turn conversation
    responses = []
    messages = [
        "Hello",
        "I need help with data analysis",
        "Load the sales data from last month",
        "Show me the top performing products"
    ]
    
    for message in messages:
        response = await agent.process_message(message, session)
        responses.append(response)
        assert response is not None
    
    # Verify context retention
    assert "sales data" in responses[-1].lower()
```

**3. Performance Tests**
```python
# tests/test_performance.py
import time
import asyncio

async def test_response_time():
    agent = create_test_agent()
    
    start_time = time.time()
    tasks = []
    
    # Simulate 100 concurrent requests
    for i in range(100):
        task = agent.process_message(f"Query {i}", f"session-{i}")
        tasks.append(task)
    
    responses = await asyncio.gather(*tasks)
    end_time = time.time()
    
    avg_time = (end_time - start_time) / 100
    assert avg_time < 1.0  # Average response under 1 second
```

**4. Validation Checklist**

✅ **Functional Testing**
- Intent recognition accuracy > 95%
- Tool execution success rate > 99%
- Error recovery mechanisms work

✅ **Performance Metrics**
- Response time < 2 seconds (p95)
- Handle 100+ concurrent users
- Memory usage < 500MB per instance

✅ **Security Validation**
- Input sanitization working
- API authentication secure
- No sensitive data in logs

✅ **User Experience**
- Natural conversation flow
- Helpful error messages
- Consistent response format

**Ready for Deployment Planning (Step 8)?**"""

        elif "deploy" in message_lower or "step 8" in message_lower or "production" in message_lower:
            return """**Step 8: Deployment Planning** 🚀

Let's prepare your agent for production deployment:

**Deployment Architecture:**

```yaml
# docker-compose.yml
version: '3.8'
services:
  agent-api:
    build: .
    ports:
      - "8080:8080"
    environment:
      - ENV=production
      - LOG_LEVEL=info
    deploy:
      replicas: 3
      resources:
        limits:
          memory: 1G
          cpus: '1.0'
  
  redis:
    image: redis:alpine
    volumes:
      - redis-data:/data
  
  postgres:
    image: postgres:15
    environment:
      POSTGRES_DB: agent_db
      POSTGRES_USER: agent_user
      POSTGRES_PASSWORD: ${DB_PASSWORD}
    volumes:
      - postgres-data:/var/lib/postgresql/data
  
  nginx:
    image: nginx:alpine
    ports:
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf
      - ./certs:/etc/nginx/certs
```

**Kubernetes Deployment:**

```yaml
# k8s/deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: master-agent
spec:
  replicas: 5
  selector:
    matchLabels:
      app: master-agent
  template:
    metadata:
      labels:
        app: master-agent
    spec:
      containers:
      - name: agent
        image: your-registry/master-agent:latest
        ports:
        - containerPort: 8080
        env:
        - name: OPENAI_API_KEY
          valueFrom:
            secretKeyRef:
              name: api-secrets
              key: openai-key
        resources:
          requests:
            memory: "512Mi"
            cpu: "500m"
          limits:
            memory: "1Gi"
            cpu: "1000m"
        livenessProbe:
          httpGet:
            path: /health
            port: 8080
          initialDelaySeconds: 30
          periodSeconds: 10
```

**CI/CD Pipeline (GitHub Actions):**

```yaml
# .github/workflows/deploy.yml
name: Deploy to Production
on:
  push:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v3
    - name: Run Tests
      run: |
        pip install -r requirements.txt
        pytest tests/
  
  deploy:
    needs: test
    runs-on: ubuntu-latest
    steps:
    - name: Deploy to Cloud
      run: |
        # Deploy to your cloud provider
        echo "Deploying to production..."
```

**Monitoring Setup:**

```python
# src/utils/monitoring.py
from prometheus_client import Counter, Histogram, Gauge

# Metrics
request_count = Counter('agent_requests_total', 'Total requests')
response_time = Histogram('agent_response_duration_seconds', 'Response time')
active_sessions = Gauge('agent_active_sessions', 'Active sessions')

# Logging
import structlog
logger = structlog.get_logger()

def log_request(session_id, message, response, duration):
    logger.info(
        "request_processed",
        session_id=session_id,
        message_length=len(message),
        response_length=len(response),
        duration=duration
    )
```

**Production Checklist:**

✅ **Infrastructure**
- [ ] Auto-scaling configured
- [ ] Load balancer setup
- [ ] SSL certificates installed
- [ ] Backup strategy implemented

✅ **Security**
- [ ] API keys in secure vault
- [ ] Rate limiting enabled
- [ ] Input validation active
- [ ] CORS properly configured

✅ **Monitoring**
- [ ] Prometheus metrics
- [ ] Grafana dashboards
- [ ] Alert rules defined
- [ ] Error tracking (Sentry)

✅ **Documentation**
- [ ] API documentation
- [ ] Runbook for incidents
- [ ] Architecture diagrams
- [ ] User guide

**🎉 Congratulations! Your agent is ready for production!**

Would you like me to help you with any specific aspect of the deployment?"""

        else:
            # Generic response for other queries
            return f"""I understand you want to: "{message}"

Let me guide you through our comprehensive 8-step workflow to design this agent:

**Step 1: Understanding Requirements**
First, let's clarify what your agent needs to do:
- What specific problems will it solve?
- Who are the target users?
- What are the expected outcomes?
- What constraints do we need to consider?

**Step 2: Domain Analysis**
We'll examine:
- The problem space and existing solutions
- Industry best practices
- Regulatory requirements
- Technical constraints

**Step 3: Capability Design**
Define the agent's abilities:
- Core functions
- Optional features
- Future enhancements

**Step 4: Tool Selection**
Choose appropriate technologies:
- Programming languages
- Frameworks and libraries
- External services and APIs

Would you like to start with understanding the specific requirements for your "{message.split()[0]}" agent?"""

def initialize_session_state():
    """Initialize Streamlit session state"""
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "session" not in st.session_state:
        st.session_state.session = ChatSession(
            id="demo-session",
            user_id="demo-user",
            messages=[]
        )
    if "agent" not in st.session_state:
        st.session_state.agent = None

async def get_or_create_agent():
    """Get or create the demo agent"""
    if st.session_state.agent is None:
        st.session_state.agent = DemoMasterArchitectAgent(
            agent_id="master-architect-demo",
            config={
                "name": "Master Architect Demo",
                "description": "Full-featured demo without API requirements"
            }
        )
    return st.session_state.agent

async def process_message(user_input: str):
    """Process a user message"""
    # Add user message
    user_message = ChatMessage(
        role=MessageRole.USER,
        content=user_input
    )
    st.session_state.messages.append(user_message)
    st.session_state.session.messages.append(user_message)
    
    # Get agent
    agent = await get_or_create_agent()
    
    # Create assistant message placeholder
    assistant_message = ChatMessage(
        role=MessageRole.ASSISTANT,
        content=""
    )
    st.session_state.messages.append(assistant_message)
    
    # Process with streaming
    message_placeholder = st.empty()
    full_response = ""
    
    start_time = time.time()
    async for chunk in agent.process_streaming(
        message=user_input,
        session=st.session_state.session
    ):
        if chunk.content:
            full_response += chunk.content
            message_placeholder.markdown(full_response + "▌")
    
    elapsed_time = time.time() - start_time
    message_placeholder.markdown(full_response)
    assistant_message.content = full_response
    st.session_state.session.messages.append(assistant_message)
    
    # Show metrics
    col1, col2 = st.columns(2)
    with col1:
        st.caption(f"⏱️ Response time: {elapsed_time:.1f}s")
    with col2:
        st.caption(f"📝 Length: {len(full_response)} characters")

def main():
    st.set_page_config(
        page_title="Master Architect v2.0 Demo",
        page_icon="🏗️",
        layout="wide"
    )
    
    st.title("🏗️ Master Architect v2.0 - Interactive Demo")
    st.caption("Experience the full 8-step agent design workflow")
    
    # Info box
    with st.expander("ℹ️ About This Demo", expanded=False):
        st.markdown("""
        This demo showcases Master Architect v2.0's complete agent design workflow:
        
        **Features:**
        - ✅ Full 8-step workflow demonstration
        - ✅ Rich, detailed responses
        - ✅ No API key required
        - ✅ Production-ready examples
        - ✅ Code snippets and architecture diagrams
        
        **Try these commands:**
        - "help" - Get started
        - "design a customer service agent"
        - "create a data analysis assistant"
        - "build a code review agent"
        - "show me the architecture" (after choosing an agent type)
        - "continue with implementation"
        - "show testing strategy"
        - "how do I deploy this?"
        """)
    
    # Memory and stats
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Memory", f"{get_memory_usage():.1f} MB")
    with col2:
        st.metric("Messages", len(st.session_state.messages))
    with col3:
        st.metric("Mode", "Demo")
    with col4:
        if st.button("🔄 Reset"):
            st.session_state.messages = []
            st.session_state.agent = None
            gc.collect()
            st.rerun()
    
    initialize_session_state()
    
    # Display messages
    for message in st.session_state.messages:
        with st.chat_message(message.role.value):
            st.markdown(message.content)
    
    # Chat input
    if prompt := st.chat_input("Ask about agent design..."):
        with st.chat_message("user"):
            st.markdown(prompt)
        
        with st.chat_message("assistant"):
            asyncio.run(process_message(prompt))
    
    # Sidebar
    with st.sidebar:
        st.header("🎯 Quick Actions")
        
        if st.button("👋 Get Started"):
            asyncio.run(process_message("help"))
            st.rerun()
        
        if st.button("🤖 Customer Service Agent"):
            asyncio.run(process_message("design a customer service agent"))
            st.rerun()
        
        if st.button("📊 Data Analysis Agent"):
            asyncio.run(process_message("create a data analysis assistant"))
            st.rerun()
        
        if st.button("🔍 Code Review Agent"):
            asyncio.run(process_message("build a code review agent"))
            st.rerun()
        
        st.divider()
        
        st.header("📚 8-Step Workflow")
        st.markdown("""
        1. 📋 **Requirements** - Define needs
        2. 🔍 **Domain Analysis** - Understand space
        3. 🎯 **Capabilities** - Design features
        4. 🛠️ **Tools** - Select technologies
        5. 🏗️ **Architecture** - System design
        6. 💻 **Implementation** - Build it
        7. 🧪 **Testing** - Validate quality
        8. 🚀 **Deployment** - Go to production
        """)
        
        st.divider()
        st.caption("Master Architect v2.0 - Demo Mode")

if __name__ == "__main__":
    main()