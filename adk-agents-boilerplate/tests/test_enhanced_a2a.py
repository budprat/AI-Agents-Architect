import pytest
import httpx
from common.a2a_protocol_server import (
    A2AProtocolServer, MessagePart, A2AMessage, 
    A2AMessageRequest, Artifact
)


@pytest.fixture
def a2a_server():
    """Create an A2A protocol server for testing."""
    server = A2AProtocolServer(
        name="test_agent",
        description="Test agent",
        capabilities=["test", "artifact_support"]
    )
    return server


def test_message_part_content_types():
    """Test MessagePart with different content types."""
    # Text content
    text_part = MessagePart(contentType="text", content="Hello")
    assert text_part.contentType == "text"
    assert text_part.content == "Hello"
    
    # JSON content
    json_part = MessagePart(
        contentType="json", 
        content='{"key": "value"}'
    )
    assert json_part.contentType == "json"
    
    # File content
    file_part = MessagePart(
        contentType="file",
        content="base64encodedcontent",
        encoding="base64",
        name="document.pdf",
        mimeType="application/pdf"
    )
    assert file_part.contentType == "file"
    assert file_part.encoding == "base64"
    assert file_part.name == "document.pdf"


def test_artifact_model():
    """Test Artifact model."""
    artifact = Artifact(
        type="image",
        name="screenshot.png",
        contentType="image/png",
        size=1024,
        content="base64imagedata"
    )
    
    assert artifact.id is not None  # Auto-generated
    assert artifact.type == "image"
    assert artifact.size == 1024
    assert artifact.created_at is not None


def test_a2a_message_multi_part():
    """Test A2AMessage with multiple parts."""
    message = A2AMessage(
        parts=[
            MessagePart(contentType="text", content="Analyze this data:"),
            MessagePart(contentType="json", content='[1,2,3,4,5]')
        ],
        metadata={"request_type": "analysis"}
    )
    
    assert len(message.parts) == 2
    assert message.parts[0].contentType == "text"
    assert message.parts[1].contentType == "json"
    assert message.metadata["request_type"] == "analysis"


def test_a2a_task_with_artifacts():
    """Test A2ATask with artifacts."""
    from common.a2a_protocol_server import A2ATask
    
    task = A2ATask(
        id="test-123",
        status="completed",
        message=A2AMessage(parts=[MessagePart(content="Test")]),
        artifacts=[
            Artifact(
                type="csv",
                name="results.csv",
                contentType="text/csv",
                content="col1,col2\n1,2\n3,4"
            )
        ],
        tools_used=["data_processor", "bigquery"]
    )
    
    assert task.id == "test-123"
    assert len(task.artifacts) == 1
    assert task.artifacts[0].name == "results.csv"
    assert len(task.tools_used) == 2


def test_enhanced_endpoints(a2a_server):
    """Test enhanced A2A endpoints."""
    app = a2a_server.app
    
    # Check all endpoints exist
    routes = [route.path for route in app.routes]
    
    # Core endpoints
    assert "/message/send" in routes
    assert "/message/stream" in routes
    assert "/tasks/get" in routes
    assert "/tasks/cancel" in routes
    
    # Enhanced endpoints
    assert "/artifacts/{artifact_id}" in routes
    assert "/artifacts/upload" in routes
    assert "/agent/authenticatedExtendedCard" in routes
    
    # Metadata endpoint
    assert "/.well-known/agent.json" in routes


@pytest.mark.asyncio
async def test_content_type_processing():
    """Test processing different content types in messages."""
    server = A2AProtocolServer(
        name="test",
        description="test"
    )
    
    # Mock handler
    async def mock_handler(request):
        # Check that JSON data was properly extracted
        assert "json_data" in request.context
        assert request.context["json_data"][0] == {"numbers": [1, 2, 3]}
        
        # Check files were extracted
        assert "files" in request.context
        assert len(request.context["files"]) == 1
        assert request.context["files"][0]["name"] == "data.csv"
        
        return {
            "message": "Processed",
            "status": "success",
            "data": {
                "artifacts": [{
                    "type": "result",
                    "name": "analysis.json",
                    "content": '{"result": "done"}'
                }]
            }
        }
    
    server.register_handler(mock_handler)
    
    # Test request with multiple content types
    with httpx.Client(app=server.app, base_url="http://test") as client:
        request = A2AMessageRequest(
            method="message/send",
            params={
                "message": {
                    "parts": [
                        {"contentType": "text", "content": "Analyze this:"},
                        {"contentType": "json", "content": '{"numbers": [1,2,3]}'},
                        {
                            "contentType": "file",
                            "content": "Y29sMSxjb2wyCjEsMgozLDQ=",
                            "encoding": "base64",
                            "name": "data.csv",
                            "mimeType": "text/csv"
                        }
                    ]
                }
            }
        )
        
        response = client.post("/message/send", json=request.dict())
        assert response.status_code == 200
        
        result = response.json()
        assert result["result"]["task"]["status"] == "completed"
        assert len(result["result"]["task"]["artifacts"]) == 1