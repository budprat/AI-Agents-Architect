import pytest
from tools.tool_registry import ToolRegistry
from tools.base_tool import BaseTool, ToolResponse


class MockTool(BaseTool):
    """Mock tool for testing."""
    
    def __init__(self):
        super().__init__(
            name="mock_tool",
            description="A mock tool for testing",
            parameters={"input": {"type": "string"}}
        )
        self.capabilities = ["testing"]
    
    async def execute(self, **kwargs) -> ToolResponse:
        return ToolResponse(
            success=True,
            data={"echo": kwargs.get("input", "")},
            metadata={"tool": "mock"}
        )
    
    def validate_parameters(self, **kwargs) -> bool:
        return "input" in kwargs


def test_tool_registry():
    """Test tool registry functionality."""
    # Clear registry first
    ToolRegistry.clear()
    
    # Register tool
    ToolRegistry.register("mock", MockTool)
    
    # Get tool
    tool = ToolRegistry.get("mock")
    assert tool is not None
    assert tool.name == "mock_tool"
    
    # List tools
    tools = ToolRegistry.list_tools()
    assert "mock" in tools


def test_tool_capabilities():
    """Test getting tools by capability."""
    ToolRegistry.clear()
    ToolRegistry.register("mock", MockTool)
    
    # Get by capability
    tools = ToolRegistry.get_tools_by_capability("testing")
    assert len(tools) == 1
    assert tools[0].name == "mock_tool"


@pytest.mark.asyncio
async def test_tool_execution():
    """Test tool execution."""
    tool = MockTool()
    
    # Test successful execution
    response = await tool(input="test message")
    assert response.success is True
    assert response.data["echo"] == "test message"
    
    # Test invalid parameters
    response = await tool()  # Missing required parameter
    assert response.success is False
    assert response.error == "Invalid parameters"


@pytest.mark.asyncio
async def test_tool_response():
    """Test ToolResponse model."""
    response = ToolResponse(
        success=True,
        data={"result": "test"},
        metadata={"key": "value"},
        artifacts=[{"type": "file", "name": "test.txt"}]
    )
    
    assert response.success is True
    assert response.data["result"] == "test"
    assert len(response.artifacts) == 1
    assert response.error is None