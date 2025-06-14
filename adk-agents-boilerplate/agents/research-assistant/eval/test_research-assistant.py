"""Tests for Research Assistant Agent."""

import pytest
from agents.research-assistant.research_assistant import ResearchAssistantAgent


@pytest.fixture
def agent():
    return ResearchAssistantAgent()


def test_agent_initialization(agent):
    """Test agent initializes correctly."""
    assert agent is not None
    assert agent.domain == "research and information gathering"
    assert agent.emotional_tone == "professional"


def test_agent_capabilities(agent):
    """Test agent reports correct capabilities."""
    capabilities = agent.get_capabilities()
    assert isinstance(capabilities, list)
    assert len(capabilities) > 0
    assert "research and information gathering domain expertise" in capabilities


@pytest.mark.asyncio
async def test_process_request(agent):
    """Test agent processes requests."""
    response = await agent.process_request(
        "Test request for research and information gathering",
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
