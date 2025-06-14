# MCP Orchestrator Agent

## Overview
An AI agent that connects to MCP servers for extended capabilities

**Domain**: tool orchestration  
**Purpose**: Orchestrate multiple MCP servers and tools

## Capabilities
- Connect to MCP servers
- Discover available tools
- Execute remote tools
- Aggregate results from multiple servers

## Configuration
- **Model**: gemini-1.5-flash
- **Temperature**: 0.7
- **Output Format**: json
- **Emotional Tone**: professional

## Modules
- Mcp Integration

## Usage

### Basic Usage
```python
from agents.mcp-orchestrator import root_agent

# Use with ADK
response = await root_agent.run("Your request here")
```

### Advanced Usage
```python
from agents.mcp-orchestrator.mcp_orchestrator import McpOrchestratorAgent

agent = McpOrchestratorAgent()
response = await agent.process_request("Your request", "session_id")
```

## Safety & Ethics


## API Reference
See the generated code documentation for detailed API reference.
