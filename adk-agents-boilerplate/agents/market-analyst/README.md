# Market Analyst Agent

## Overview
An AI agent specialized in financial market analysis

**Domain**: financial market analysis  
**Purpose**: Analyze stock market trends and provide investment insights

## Capabilities
- Analyze market data
- Identify trends and patterns
- Generate investment reports
- Risk assessment

## Configuration
- **Model**: gemini-1.5-flash
- **Temperature**: 0.7
- **Output Format**: markdown
- **Emotional Tone**: professional

## Modules
- Analytics Module
- Data Validation Module
- Memory Module
- Web Research Module

## Usage

### Basic Usage
```python
from agents.market-analyst import root_agent

# Use with ADK
response = await root_agent.run("Your request here")
```

### Advanced Usage
```python
from agents.market-analyst.market_analyst import MarketAnalystAgent

agent = MarketAnalystAgent()
response = await agent.process_request("Your request", "session_id")
```

## Safety & Ethics
- Always include risk disclaimers
- No guaranteed return promises
- Transparent about limitations

## API Reference
See the generated code documentation for detailed API reference.
