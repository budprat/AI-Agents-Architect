import pytest
import base64
from agents.vision_analyst.vision_analyst.agent import VisionAnalystAgent as VisionAgent
from agents.agent_factory import AgentFactory


@pytest.fixture
def vision_agent():
    """Create a vision agent for testing."""
    return VisionAgent()


@pytest.fixture
def sample_image_base64():
    """Provide a sample image in base64 format (1x1 pixel PNG)."""
    return "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=="


@pytest.mark.asyncio
async def test_vision_agent_creation(vision_agent):
    """Test vision agent creation and basic properties."""
    assert vision_agent.name == "vision"
    assert "image_analysis" in vision_agent.get_capabilities()
    assert "document_processing" in vision_agent.get_capabilities()
    assert "visual_question_answering" in vision_agent.get_capabilities()


@pytest.mark.asyncio
async def test_process_image_from_base64(vision_agent, sample_image_base64):
    """Test processing image from base64 data."""
    result = await vision_agent.process_image_from_base64(
        sample_image_base64,
        "Describe this image"
    )
    
    assert result["success"] is True
    assert "analysis" in result
    assert "image_info" in result
    assert result["image_info"]["format"] == "PNG"
    assert result["image_info"]["size"] == (1, 1)


@pytest.mark.asyncio
async def test_vision_agent_with_image_context(vision_agent, sample_image_base64):
    """Test vision agent with image in context."""
    response = await vision_agent._run_agent(
        "What do you see in this image?",
        {
            "files": [{
                "name": "test.png",
                "type": "image",
                "content": sample_image_base64,
                "encoding": "base64",
                "mimeType": "image/png"
            }]
        },
        "test_session"
    )
    
    assert response["status"] == "success"
    assert "vision_analysis" in response["data"]
    assert "tools_used" in response["data"]
    assert "vision_model" in response["data"]["tools_used"]


@pytest.mark.asyncio
async def test_vision_agent_chart_analysis(vision_agent, sample_image_base64):
    """Test chart analysis functionality."""
    response = await vision_agent._run_agent(
        "Analyze this chart for trends",
        {
            "files": [{
                "name": "chart.png",
                "type": "image",
                "content": sample_image_base64,
                "encoding": "base64",
                "mimeType": "image/png"
            }]
        },
        "test_session"
    )
    
    assert response["status"] == "success"
    assert "chart" in response["message"].lower() or "analysis" in response["message"].lower()


@pytest.mark.asyncio
async def test_vision_agent_ocr(vision_agent, sample_image_base64):
    """Test OCR text extraction."""
    response = await vision_agent._run_agent(
        "Extract text from this image",
        {
            "files": [{
                "name": "document.png",
                "type": "image",
                "content": sample_image_base64,
                "encoding": "base64",
                "mimeType": "image/png"
            }]
        },
        "test_session"
    )
    
    assert response["status"] == "success"
    assert "text" in response["message"].lower() or "ocr" in response["message"].lower()


@pytest.mark.asyncio
async def test_vision_agent_document_processing(vision_agent):
    """Test document processing functionality."""
    # Mock PDF content in base64
    mock_pdf = "JVBERi0xLjQKJcOkw7zDtsO1CjEgMCBvYmoKPDwKL1R5cGUgL0NhdGFsb2cKL1BhZ2VzIDIgMCBSCj4+CmVuZG9iago"
    
    response = await vision_agent._run_agent(
        "What is the main topic of this document?",
        {
            "files": [{
                "name": "report.pdf",
                "type": "document",
                "content": mock_pdf,
                "encoding": "base64",
                "mimeType": "application/pdf"
            }]
        },
        "test_session"
    )
    
    assert response["status"] == "success"
    assert "document" in response["message"].lower() or "analysis" in response["message"].lower()


@pytest.mark.asyncio
async def test_vision_agent_no_content():
    """Test vision agent response when no visual content is provided."""
    vision_agent = VisionAgent()
    
    response = await vision_agent._run_agent(
        "What can you help me with?",
        {},
        "test_session"
    )
    
    assert response["status"] == "success"
    assert "vision agent" in response["message"].lower()
    assert "image" in response["message"].lower()
    assert "capabilities" in response["data"]


@pytest.mark.asyncio
async def test_vision_agent_invalid_image():
    """Test vision agent with invalid image data."""
    vision_agent = VisionAgent()
    
    result = await vision_agent.process_image_from_base64(
        "invalid_base64_data",
        "Describe this image"
    )
    
    assert result["success"] is False
    assert "error" in result
    assert "Invalid image data" in result["error"]


@pytest.mark.asyncio
async def test_vision_agent_capabilities():
    """Test vision agent capabilities."""
    vision_agent = VisionAgent()
    capabilities = vision_agent.get_capabilities()
    
    expected_capabilities = [
        "image_analysis",
        "document_processing", 
        "visual_question_answering",
        "ocr",
        "multi_modal_reasoning",
        "chart_analysis",
        "object_detection",
        "scene_understanding"
    ]
    
    for capability in expected_capabilities:
        assert capability in capabilities


@pytest.mark.asyncio
async def test_vision_agent_factory_registration():
    """Test that vision agent is properly registered in factory."""
    agent_wrapper = AgentFactory.create("vision")
    assert agent_wrapper is not None
    assert isinstance(agent_wrapper.agent, VisionAgent)
    assert agent_wrapper.agent.name == "vision"


@pytest.mark.asyncio
async def test_chart_analysis_specific(vision_agent, sample_image_base64):
    """Test specific chart analysis method."""
    result = await vision_agent.analyze_chart_or_graph(
        sample_image_base64,
        "sales_trends"
    )
    
    assert result["success"] is True
    assert "chart_analysis" in result
    assert result["chart_analysis"]["analysis_type"] == "sales_trends"


@pytest.mark.asyncio
async def test_ocr_specific(vision_agent, sample_image_base64):
    """Test specific OCR extraction method."""
    result = await vision_agent.extract_text_from_image(
        sample_image_base64,
        "en"
    )
    
    assert result["success"] is True
    assert "ocr_analysis" in result
    assert result["ocr_analysis"]["target_language"] == "en"