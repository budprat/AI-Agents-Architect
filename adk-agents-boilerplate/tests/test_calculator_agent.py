import pytest
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent))

from agents.calculator import CalculatorAgent, calculate, format_number
from common.models import AgentRequest, AgentStatus


class TestCalculatorFunctions:
    def test_calculate_basic_arithmetic(self):
        assert calculate("2 + 2") == 4
        assert calculate("10 - 5") == 5
        assert calculate("3 * 4") == 12
        assert calculate("15 / 3") == 5
    
    def test_calculate_with_functions(self):
        assert calculate("sqrt(16)") == 4
        assert calculate("pow(2, 3)") == 8
        assert abs(calculate("sin(0)")) < 0.0001
    
    def test_calculate_invalid_expression(self):
        with pytest.raises(ValueError):
            calculate("2 +++ 2")
        with pytest.raises(ValueError):
            calculate("import os")
    
    def test_format_number(self):
        assert format_number(3.14159, 2) == "3.14"
        assert format_number(10.0, 2) == "10"
        assert format_number(123.456789, 4) == "123.4568"


@pytest.mark.asyncio
class TestCalculatorAgent:
    async def test_agent_initialization(self):
        agent = CalculatorAgent()
        assert agent.name == "calculator"
        assert "calculate" in [t.__name__ for t in agent.tools]
        assert "basic_arithmetic" in agent.get_capabilities()
    
    async def test_process_simple_calculation(self):
        agent = CalculatorAgent()
        request = AgentRequest(message="What is 5 times 7?")
        response = await agent.process_request(request)
        
        assert response.status == AgentStatus.SUCCESS
        assert "35" in response.message
        assert response.session_id is not None
    
    async def test_calculation_history(self):
        agent = CalculatorAgent()
        
        # First calculation
        request1 = AgentRequest(message="Calculate 10 + 20")
        response1 = await agent.process_request(request1)
        session_id = response1.session_id
        
        # Second calculation with same session
        request2 = AgentRequest(
            message="Multiply the result by 2",
            session_id=session_id
        )
        response2 = await agent.process_request(request2)
        
        # Check history is maintained
        assert response2.session_id == session_id
        assert "history" in response2.data