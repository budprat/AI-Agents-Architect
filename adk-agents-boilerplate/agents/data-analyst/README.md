# Data Analyst Agent

## Overview
An AI agent that analyzes data from databases

**Domain**: data analysis  
**Purpose**: Query databases and analyze data patterns

## Capabilities


## Configuration
- **Model**: gemini-1.5-flash
- **Temperature**: 0.7
- **Output Format**: json
- **Emotional Tone**: professional

## Modules
- Analytics Module
- Data Validation Module

## Usage

### Basic Usage
```python
from agents.data-analyst import root_agent

# Use with ADK
response = await root_agent.run("Your request here")
```

### Advanced Usage
```python
from agents.data-analyst.data_analyst import DataAnalystAgent

agent = DataAnalystAgent()
response = await agent.process_request("Your request", "session_id")
```

## Safety & Ethics


## API Reference
See the generated code documentation for detailed API reference.
