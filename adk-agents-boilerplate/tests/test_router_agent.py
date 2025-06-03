import pytest
import asyncio
from agents.router import RouterAgent
from agents.agent_factory import AgentFactory


@pytest.fixture
async def router_agent():
    """Create a router agent for testing."""
    # Register required agents
    from agents.calculator import CalculatorAgent
    from agents.weather import WeatherAgent
    from agents.translator import TranslatorAgent
    
    return RouterAgent()


@pytest.mark.asyncio
async def test_router_simple_routing(router_agent):
    """Test simple single-agent routing."""
    response = await router_agent._run_agent(
        "What is 10 + 20?",
        {},
        "test_session"
    )
    
    assert response["status"] == "success"
    assert "30" in response["message"]
    assert response["data"]["routing"]["complexity"] == "simple"


@pytest.mark.asyncio
async def test_router_parallel_execution(router_agent):
    """Test parallel task execution."""
    response = await router_agent._run_agent(
        "Calculate 5 * 5 and translate hello to Spanish",
        {},
        "test_session"
    )
    
    assert response["status"] == "success"
    routing = response["data"]["routing"]
    assert routing["execution_mode"] == "parallel"
    assert len(routing["agents_used"]) >= 2


@pytest.mark.asyncio
async def test_router_task_analysis(router_agent):
    """Test task analysis functionality."""
    analysis = await router_agent.analyze_task(
        "Search for Python tutorials and calculate 100 / 4"
    )
    
    assert analysis.complexity is not None
    assert len(analysis.required_agents) > 0
    assert analysis.parallel_capable is True
    assert len(analysis.subtasks) == 2


@pytest.mark.asyncio
async def test_router_error_handling(router_agent):
    """Test router error handling."""
    response = await router_agent._run_agent(
        "Calculate the square root of negative one",
        {},
        "test_session"
    )
    
    # Router should handle errors gracefully
    assert response["status"] in ["success", "partial_success", "error"]
    assert "message" in response