# Agent Development Guide

## Creating a New Agent

This guide walks through creating a new agent using the boilerplate.

## Step 1: Define Your Agent

Create a new directory and agent class:

```python
# agents/sentiment/sentiment_agent.py
from typing import List, Dict, Any
from ..base_agent import BaseAgent
from ..agent_factory import AgentFactory

def analyze_sentiment(text: str) -> str:
    """
    Analyze sentiment of text.
    
    Args:
        text: Text to analyze
        
    Returns:
        Sentiment analysis result
    """
    # Your sentiment analysis logic here
    return "positive"

class SentimentAgent(BaseAgent):
    def __init__(self, **kwargs):
        super().__init__(
            name="sentiment",
            description="Analyzes text sentiment",
            tools=[analyze_sentiment],
            **kwargs
        )
    
    def get_default_instruction(self) -> str:
        return """You are a sentiment analysis agent.
        Analyze the emotional tone of text and provide insights."""
    
    def get_capabilities(self) -> List[str]:
        return ["sentiment_analysis", "emotion_detection"]

# Register the agent
AgentFactory.register("sentiment", SentimentAgent)
```

## Step 2: Add Tools

Tools are Python functions that your agent can use:

```python
def detect_emotions(text: str) -> Dict[str, float]:
    """Detect specific emotions in text."""
    # Implementation
    return {"joy": 0.8, "sadness": 0.1}

def summarize_sentiment(results: List[Dict]) -> str:
    """Summarize sentiment analysis results."""
    # Implementation
    return "Overall positive sentiment"

# Add to agent initialization
tools=[analyze_sentiment, detect_emotions, summarize_sentiment]
```

## Step 3: Custom Processing

Override `_run_agent` for custom logic:

```python
async def _run_agent(self, message: str, context: Dict[str, Any], session_id: str) -> Dict[str, Any]:
    # Get analysis history
    history = context.get("sentiment_history", [])
    
    # Run base agent
    result = await super()._run_agent(message, context, session_id)
    
    # Track sentiment over time
    sentiment_data = {
        "text": message[:50],
        "result": result.get("data", {}).get("sentiment"),
        "timestamp": datetime.utcnow().isoformat()
    }
    history.append(sentiment_data)
    
    # Update context
    result["context_update"] = {
        "sentiment_history": history[-10:]  # Keep last 10
    }
    
    return result
```

## Step 4: Import and Register

Add import in `scripts/run_agent.py`:

```python
from agents.sentiment import SentimentAgent
```

## Step 5: Test Your Agent

Run the agent:
```bash
python scripts/run_agent.py sentiment --port 8005
```

Test with curl:
```bash
curl -X POST http://localhost:8005/run \
  -H "Content-Type: application/json" \
  -d '{"message": "I love this new feature!"}'
```

## Advanced Features

### Sub-Agents

Create agents that use other agents:

```python
class AnalysisCoordinator(BaseAgent):
    def __init__(self, **kwargs):
        sentiment_agent = AgentFactory.create("sentiment")
        translator_agent = AgentFactory.create("translator")
        
        super().__init__(
            name="analysis_coordinator",
            description="Coordinates multiple analysis agents",
            sub_agents=[sentiment_agent.agent, translator_agent.agent],
            **kwargs
        )
```

### Async Tools

Use async functions for I/O operations:

```python
async def fetch_external_data(query: str) -> Dict:
    """Fetch data from external API."""
    async with httpx.AsyncClient() as client:
        response = await client.get(f"https://api.example.com/{query}")
        return response.json()
```

### Error Handling

Implement robust error handling:

```python
try:
    result = await process_data(input_data)
except ValueError as e:
    return AgentResponse(
        message=f"Invalid input: {str(e)}",
        status=AgentStatus.ERROR,
        errors=[str(e)]
    )
except Exception as e:
    logger.error(f"Unexpected error: {str(e)}")
    return AgentResponse(
        message="An unexpected error occurred",
        status=AgentStatus.ERROR,
        errors=["Internal error"]
    )
```

## Best Practices

1. **Keep tools focused**: Each tool should do one thing well
2. **Use type hints**: Improve code clarity and IDE support
3. **Document tools**: ADK uses docstrings for tool descriptions
4. **Handle edge cases**: Validate inputs and handle errors
5. **Test thoroughly**: Write unit tests for tools and agents
6. **Log appropriately**: Use logging for debugging
7. **Manage state carefully**: Use context for stateful operations

## Testing Your Agent

Create tests in `tests/`:

```python
# tests/test_sentiment_agent.py
import pytest
from agents.sentiment import SentimentAgent

@pytest.mark.asyncio
async def test_sentiment_analysis():
    agent = SentimentAgent()
    request = AgentRequest(message="This is amazing!")
    response = await agent.process_request(request)
    
    assert response.status == AgentStatus.SUCCESS
    assert "positive" in response.message.lower()
```

## Debugging Tips

1. **Enable debug logging**:
```bash
LOG_LEVEL=DEBUG python scripts/run_agent.py sentiment
```

2. **Use the health endpoint**:
```bash
curl http://localhost:8005/health
```

3. **Check agent metadata**:
```bash
curl http://localhost:8005/.well-known/agent.json
```

4. **Monitor agent interactions** in the Streamlit UI

## Performance Optimization

1. **Cache expensive operations**
2. **Use connection pooling for external APIs**
3. **Implement rate limiting**
4. **Consider batch processing**
5. **Profile your agent's performance**