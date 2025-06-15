# Customer

## Overview
create a customer service chatbot that can answer product questions, handle complaints, and remember past conversations

**Domain**: creative  
**Purpose**: Agent created from: create a customer service chatbot that can answer product questions, handle complaints, and remember...

## Capabilities
- question_answering
- context_tracking
- base_agent
- task_queue
- memory_module
- knowledge_retrieval
- multi_agent_orchestration

## Configuration
- **Model**: gemini-1.5-flash
- **Temperature**: 0.7
- **Output Format**: paragraphs
- **Emotional Tone**: professional

## Modules
- Core Memory
- Core Context Manager
- Specialized Multi Agent Orchestration
- Core Communication Bus
- Core Task Scheduler
- Specialized Ethical Scaffolding
- Specialized Content Filter
- Specialized Bias Detection
- Core Error Handler
- Core Monitoring

## Usage

### Basic Usage
```python
from agents.customer import root_agent

# Use with ADK
response = await root_agent.run("Your request here")
```

### Advanced Usage
```python
from agents.customer.customer import CustomerAgent

agent = CustomerAgent()
response = await agent.process_request("Your request", "session_id")
```

## Safety & Ethics
- Safety constraint: content_filtering=True

## API Reference
See the generated code documentation for detailed API reference.
