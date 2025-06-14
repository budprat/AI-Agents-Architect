# Knowledge Assistant Agent

## Overview
An AI assistant with vector search and retrieval capabilities

**Domain**: knowledge management  
**Purpose**: Answer questions using a knowledge base with RAG

## Capabilities
- Search knowledge base
- Answer questions with citations
- Add new documents to knowledge base
- Provide contextual answers

## Configuration
- **Model**: gemini-1.5-flash
- **Temperature**: 0.7
- **Output Format**: markdown
- **Emotional Tone**: encouraging

## Modules
- Rag Module
- Memory Module
- Analytics Module

## Usage

### Basic Usage
```python
from agents.knowledge-assistant import root_agent

# Use with ADK
response = await root_agent.run("Your request here")
```

### Advanced Usage
```python
from agents.knowledge-assistant.knowledge_assistant import KnowledgeAssistantAgent

agent = KnowledgeAssistantAgent()
response = await agent.process_request("Your request", "session_id")
```

## Safety & Ethics
- Cite sources
- Acknowledge uncertainty

## API Reference
See the generated code documentation for detailed API reference.
