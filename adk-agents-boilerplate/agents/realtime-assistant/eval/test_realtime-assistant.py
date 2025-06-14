"""Tests for Realtime Assistant Agent."""

import pytest
from agents.realtime-assistant.realtime_assistant import RealtimeAssistantAgent


@pytest.fixture
def agent():
    return RealtimeAssistantAgent()


def test_agent_initialization(agent):
    """Test agent initializes correctly."""
    assert agent is not None
    assert agent.domain == "conversational AI"
    assert agent.emotional_tone == "professional"


def test_agent_capabilities(agent):
    """Test agent reports correct capabilities."""
    capabilities = agent.get_capabilities()
    assert isinstance(capabilities, list)
    assert len(capabilities) > 0
    assert "conversational AI domain expertise" in capabilities


@pytest.mark.asyncio
async def test_process_request(agent):
    """Test agent processes requests."""
    response = await agent.process_request(
        "Test request for conversational AI",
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
