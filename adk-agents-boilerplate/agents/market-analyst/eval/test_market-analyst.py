"""Tests for Market Analyst Agent."""

import pytest
from agents.market-analyst.market_analyst import MarketAnalystAgent


@pytest.fixture
def agent():
    return MarketAnalystAgent()


def test_agent_initialization(agent):
    """Test agent initializes correctly."""
    assert agent is not None
    assert agent.domain == "financial market analysis"
    assert agent.emotional_tone == "professional"


def test_agent_capabilities(agent):
    """Test agent reports correct capabilities."""
    capabilities = agent.get_capabilities()
    assert isinstance(capabilities, list)
    assert len(capabilities) > 0
    assert "financial market analysis domain expertise" in capabilities


@pytest.mark.asyncio
async def test_process_request(agent):
    """Test agent processes requests."""
    response = await agent.process_request(
        "Test request for financial market analysis",
        "test_session_123"
    )
    
    assert response is not None
    assert response.success is True
    assert response.message is not None
    assert len(response.message) > 0


@pytest.mark.asyncio  
async def test_error_handling(agent):
    """Test agent handles errors gracefully."""
    # Test with invalid input
    response = await agent.process_request(None, "test_session")
    assert response.success is False
