"""Tests for Master Architect Agent."""

import pytest
from agents.master_architect.architect_core import MasterArchitectAgent
from agents.master_architect.models import WorkflowStep, AgentDesignSpec


@pytest.fixture
def architect():
    """Create Master Architect instance."""
    return MasterArchitectAgent()


def test_architect_initialization(architect):
    """Test Master Architect initializes correctly."""
    assert architect is not None
    assert hasattr(architect, 'design_workflow')
    assert hasattr(architect, 'agent_builder')
    assert hasattr(architect, 'module_registry')
    assert hasattr(architect, 'validator')


def test_architect_capabilities(architect):
    """Test Master Architect reports correct capabilities."""
    capabilities = architect.get_capabilities()
    assert isinstance(capabilities, list)
    assert len(capabilities) > 0
    assert "Interactive agent design through 8-step process" in capabilities
    assert "Code generation and deployment packaging" in capabilities


def test_default_instruction(architect):
    """Test default instruction content."""
    instruction = architect.get_default_instruction()
    assert "MASTER ARCHITECT 1.0" in instruction
    assert "8-step process" in instruction
    assert "Project Initiation" in instruction


@pytest.mark.asyncio
async def test_project_initiation(architect):
    """Test project initiation step."""
    session_id = "test_session_001"
    
    # Start with project initiation
    response = await architect.process_request(
        "I want to build a customer service agent for answering product questions",
        session_id
    )
    
    assert response.success is True
    assert response.message is not None
    assert "Domain Knowledge Setup" in response.message or "domain" in response.message.lower()


@pytest.mark.asyncio
async def test_reset_workflow(architect):
    """Test workflow reset functionality."""
    session_id = "test_session_002"
    
    # Add some state
    await architect.process_request("test request", session_id)
    
    # Reset
    response = await architect.process_request("reset", session_id)
    
    assert response.success is True
    assert "reset" in response.message.lower()
    assert "Project Initiation" in response.message


@pytest.mark.asyncio
async def test_progress_tracking(architect):
    """Test progress tracking functionality."""
    session_id = "test_session_003"
    
    # Initialize some progress
    await architect.process_request(
        "Domain: customer service, Purpose: answer questions",
        session_id
    )
    
    # Check progress
    response = await architect.process_request("status", session_id)
    
    assert response.success is True
    assert "Design Progress" in response.message
    assert "Current Step" in response.message


@pytest.mark.asyncio
async def test_module_registry(architect):
    """Test module registry functionality."""
    modules = architect.module_registry.list_all_modules()
    
    assert len(modules) > 0
    assert any(m.id == "emotional_tone_engine" for m in modules)
    assert any(m.id == "bias_detection_filter" for m in modules)


@pytest.mark.asyncio
async def test_workflow_state_management(architect):
    """Test workflow state is properly managed."""
    session_id = "test_session_004"
    
    # Process multiple steps
    await architect.process_request(
        "I want a data analysis agent for financial reporting",
        session_id
    )
    
    # Check state exists
    assert session_id in architect.workflow_states
    state = architect.workflow_states[session_id]
    
    assert state.design_spec.domain != ""
    assert len(state.conversation_history) > 0


@pytest.mark.asyncio
async def test_error_handling(architect):
    """Test error handling."""
    session_id = "test_session_005"
    
    # Try to generate without completing workflow
    response = await architect.process_request("generate", session_id)
    
    assert response.success is False or "complete all design steps" in response.message