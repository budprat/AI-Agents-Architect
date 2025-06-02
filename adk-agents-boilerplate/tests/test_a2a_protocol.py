import pytest
import sys
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock

sys.path.append(str(Path(__file__).parent.parent))

from common.a2a_protocol_client import A2AProtocolClient
from common.a2a_protocol_server import A2AProtocolServer, A2AMessageRequest, A2AMessage, MessagePart


@pytest.mark.asyncio
class TestA2AProtocolClient:
    async def test_client_initialization(self):
        """Test A2A protocol client initialization."""
        client = A2AProtocolClient("http://localhost:8001")
        assert client.base_url == "http://localhost:8001"
        assert client.timeout == 30.0
        await client.close()
    
    async def test_message_send_format(self):
        """Test A2A message/send request format."""
        client = A2AProtocolClient("http://localhost:8001")
        
        # Mock the client to avoid actual HTTP calls
        client.client = AsyncMock()
        mock_response = MagicMock()
        mock_response.json.return_value = {
            "jsonrpc": "2.0",
            "id": "test-123",
            "result": {
                "task": {
                    "id": "task-456",
                    "status": "completed",
                    "message": {"parts": [{"contentType": "text", "content": "input"}]},
                    "response": {"parts": [{"contentType": "text", "content": "result"}]}
                }
            }
        }
        mock_response.raise_for_status = MagicMock()
        client.client.post = AsyncMock(return_value=mock_response)
        
        # Send message
        result = await client.message_send("Calculate 2 + 2")
        
        # Verify the request was made with correct format
        client.client.post.assert_called_once()
        call_args = client.client.post.call_args
        
        # Check URL
        assert call_args[0][0] == "http://localhost:8001/message/send"
        
        # Check request format
        request_data = call_args[1]["json"]
        assert request_data["jsonrpc"] == "2.0"
        assert request_data["method"] == "message/send"
        assert "id" in request_data
        assert "params" in request_data
        assert "message" in request_data["params"]
        assert "parts" in request_data["params"]["message"]
        assert request_data["params"]["message"]["parts"][0]["content"] == "Calculate 2 + 2"
        
        await client.close()
    
    async def test_compatibility_run_method(self):
        """Test backward compatibility run method."""
        client = A2AProtocolClient("http://localhost:8001")
        
        # Mock successful A2A response
        client.message_send = AsyncMock(return_value={
            "jsonrpc": "2.0",
            "id": "test-123",
            "result": {
                "task": {
                    "id": "task-456",
                    "status": "completed",
                    "metadata": {}
                },
                "message": {
                    "parts": [{"contentType": "text", "content": "The answer is 4"}]
                }
            }
        })
        
        # Use compatibility method
        response = await client.run("Calculate 2 + 2")
        
        # Verify conversion to AgentResponse
        assert response.message == "The answer is 4"
        assert response.status == "success"
        
        await client.close()


class TestA2AProtocolServer:
    def test_server_initialization(self):
        """Test A2A protocol server initialization."""
        server = A2AProtocolServer(
            name="test_agent",
            description="Test agent",
            capabilities=["testing"],
            streaming=True
        )
        
        assert server.name == "test_agent"
        assert server.description == "Test agent"
        assert server.capabilities == ["testing"]
        assert server.streaming == True
        assert server.app is not None
    
    def test_a2a_models(self):
        """Test A2A protocol models."""
        # Test MessagePart
        part = MessagePart(contentType="text", content="Hello world")
        assert part.contentType == "text"
        assert part.content == "Hello world"
        
        # Test A2AMessage
        message = A2AMessage(parts=[part])
        assert len(message.parts) == 1
        assert message.parts[0].content == "Hello world"
        
        # Test A2AMessageRequest
        request = A2AMessageRequest(
            method="message/send",
            params={"message": message.model_dump()}
        )
        assert request.jsonrpc == "2.0"
        assert request.method == "message/send"
        assert "id" in request.model_dump()
    
    @pytest.mark.asyncio
    async def test_endpoint_registration(self):
        """Test that A2A endpoints are properly registered."""
        server = A2AProtocolServer(
            name="test_agent",
            description="Test agent"
        )
        
        # Mock handler
        async def mock_handler(request):
            from common.models import AgentResponse
            return AgentResponse(message="Mock response")
        
        server.register_handler(mock_handler)
        
        # Check that routes are registered
        app = server.get_app()
        routes = [route.path for route in app.routes]
        
        assert "/message/send" in routes
        assert "/tasks/get" in routes
        assert "/tasks/cancel" in routes
        assert "/health" in routes
        assert "/.well-known/agent.json" in routes


class TestA2AProtocolCompliance:
    def test_jsonrpc_compliance(self):
        """Test JSON-RPC 2.0 compliance."""
        # Test request format
        request = A2AMessageRequest(
            method="message/send",
            params={
                "message": {
                    "parts": [{"contentType": "text", "content": "test"}]
                }
            }
        )
        
        request_dict = request.model_dump()
        
        # Check JSON-RPC 2.0 compliance
        assert request_dict["jsonrpc"] == "2.0"
        assert "id" in request_dict
        assert request_dict["method"] == "message/send"
        assert "params" in request_dict
    
    def test_endpoint_naming(self):
        """Test that endpoints follow A2A naming convention."""
        server = A2AProtocolServer("test", "test")
        app = server.get_app()
        
        # Get all route paths
        routes = [route.path for route in app.routes]
        
        # Check A2A endpoint naming
        assert "/message/send" in routes
        assert "/message/stream" in routes  # Should be present if streaming enabled
        assert "/tasks/get" in routes
        assert "/tasks/cancel" in routes
        
        # Should NOT have these endpoints (they're not A2A compliant)
        assert "/run" not in routes
        assert "/tasks/send" not in routes
    
    def test_metadata_format(self):
        """Test agent metadata follows A2A format."""
        server = A2AProtocolServer(
            name="test_agent",
            description="Test description",
            version="1.0.0",
            capabilities=["test_capability"],
            streaming=True,
            tags=["test"]
        )
        
        # This would be the metadata returned by /.well-known/agent.json
        expected_endpoints = {
            "message_send": "/message/send",
            "message_stream": "/message/stream",
            "tasks_get": "/tasks/get",
            "tasks_cancel": "/tasks/cancel",
            "health": "/health",
            "metadata": "/.well-known/agent.json"
        }
        
        # Verify server has proper configuration
        assert server.name == "test_agent"
        assert server.streaming == True
        assert "test_capability" in server.capabilities