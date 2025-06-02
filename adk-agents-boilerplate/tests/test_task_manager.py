import pytest
import sys
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock

sys.path.append(str(Path(__file__).parent.parent))

from common.task_manager import TaskManager
from common.models import AgentStatus
from agents.calculator import CalculatorAgent


@pytest.mark.asyncio
class TestTaskManager:
    async def test_task_manager_initialization(self):
        """Test TaskManager initialization."""
        agent = CalculatorAgent()
        task_manager = TaskManager(agent.agent, "test_app")
        
        assert task_manager.agent == agent.agent
        assert task_manager.app_name == "test_app"
        assert task_manager.runner is not None
        assert task_manager.streaming_handler is not None
    
    async def test_process_simple_task(self):
        """Test processing a simple calculation task."""
        agent = CalculatorAgent()
        task_manager = TaskManager(agent.agent, "test_app")
        
        result = await task_manager.process_task("Calculate 2 + 2")
        
        assert result["status"] in [AgentStatus.SUCCESS, AgentStatus.ERROR]
        assert "message" in result
        assert isinstance(result["data"], dict)
        assert "metadata" in result
    
    async def test_process_task_with_context(self):
        """Test processing a task with context."""
        agent = CalculatorAgent()
        task_manager = TaskManager(agent.agent, "test_app")
        
        context = {
            "last_result": 10,
            "calculation_history": [
                {"expression": "5 + 5", "result": 10}
            ]
        }
        
        result = await task_manager.process_task(
            "Multiply the result by 2",
            context=context,
            session_id="test_session"
        )
        
        assert result["session_id"] == "test_session"
        assert "execution_metadata" in result["data"]
    
    async def test_enhance_message_with_context(self):
        """Test message enhancement with context."""
        agent = CalculatorAgent()
        task_manager = TaskManager(agent.agent, "test_app")
        
        context = {
            "last_result": 42,
            "calculation_history": [
                {"expression": "6 * 7", "result": 42}
            ],
            "location_history": ["New York", "London"]
        }
        
        enhanced = task_manager._enhance_message_with_context(
            "What's the weather?",
            context
        )
        
        assert "Previous result: 42" in enhanced
        assert "Recent calculations:" in enhanced
        assert "Recent locations: New York, London" in enhanced
        assert "What's the weather?" in enhanced
    
    async def test_format_results(self):
        """Test result formatting."""
        agent = CalculatorAgent()
        task_manager = TaskManager(agent.agent, "test_app")
        
        results = [
            {"type": "text", "content": "Hello"},
            {"type": "text", "content": " World"},
            {"type": "error", "content": "Test error"}
        ]
        
        artifacts = [
            {"name": "test.txt", "type": "text", "data": "content"}
        ]
        
        tool_calls = [
            {"tool": "calculate", "args": {"expression": "2+2"}, "result": 4}
        ]
        
        formatted = task_manager._format_results(
            results, artifacts, tool_calls, "test_session"
        )
        
        assert formatted["message"] == "Hello World"
        assert formatted["status"] == AgentStatus.ERROR  # Due to error in results
        assert len(formatted["errors"]) == 1
        assert formatted["data"]["tool_calls"] == tool_calls
        assert formatted["data"]["artifacts"] == artifacts
        assert formatted["session_id"] == "test_session"
    
    async def test_streaming_task(self):
        """Test streaming task processing."""
        agent = CalculatorAgent()
        task_manager = TaskManager(agent.agent, "test_app")
        
        chunks = []
        async for chunk in task_manager.stream_task("Calculate 10 / 2"):
            chunks.append(chunk)
            # Limit chunks to avoid infinite loop in test
            if len(chunks) >= 5:
                break
        
        assert len(chunks) > 0
        # Each chunk should have a timestamp
        for chunk in chunks:
            assert "timestamp" in chunk
    
    async def test_error_handling(self):
        """Test error handling in task processing."""
        agent = CalculatorAgent()
        task_manager = TaskManager(agent.agent, "test_app")
        
        # Mock the runner to raise an exception
        task_manager.runner = AsyncMock()
        task_manager.runner.run = AsyncMock(side_effect=Exception("Test error"))
        
        result = await task_manager.process_task("This will fail")
        
        assert result["status"] == AgentStatus.ERROR
        assert "Test error" in result["message"]
        assert len(result["errors"]) > 0


class TestTaskManagerUtilities:
    def test_context_enhancement_empty(self):
        """Test context enhancement with empty context."""
        agent = CalculatorAgent()
        task_manager = TaskManager(agent.agent, "test_app")
        
        enhanced = task_manager._enhance_message_with_context(
            "Simple message",
            {}
        )
        
        assert enhanced == "Simple message"
    
    def test_format_results_empty(self):
        """Test formatting with empty results."""
        agent = CalculatorAgent()
        task_manager = TaskManager(agent.agent, "test_app")
        
        formatted = task_manager._format_results([], [], [], None)
        
        assert formatted["message"] == "Task completed successfully"
        assert formatted["status"] == AgentStatus.SUCCESS
        assert len(formatted["errors"]) == 0
        assert formatted["data"]["execution_metadata"]["total_results"] == 0