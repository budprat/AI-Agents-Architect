"""Centralized ADK imports with fallback support for development.

This module provides a single source of truth for all Google ADK imports,
with development fallbacks when ADK is not available.
"""

import logging
from typing import List, Dict, Any, Optional, Callable
from dataclasses import dataclass

logger = logging.getLogger(__name__)

# Try to import official ADK
try:
    # Core ADK imports - using correct import paths from Context7 docs
    from google.adk.agents import Agent
    from google.adk.agents.llm_agent import LlmAgent
    try:
        from google.adk.agents.base_agent import BaseAgent
    except ImportError:
        from google.adk.agents import BaseAgent
    
    # Sessions and services - correct paths
    from google.adk.sessions import InMemorySessionService as SessionService
    try:
        from google.adk.artifacts.in_memory_artifact_service import InMemoryArtifactService as ArtifactService
    except ImportError:
        from google.adk.artifacts import InMemoryArtifactService as ArtifactService
    
    # Runners
    from google.adk.runners import Runner
    
    # Tools - use correct imports from Context7 docs
    from google.adk.tools import FunctionTool, BaseTool
    from google.adk.tools.agent_tool import AgentTool
    
    # Models
    from google.adk.models.lite_llm import LiteLlm
    
    # Context
    from google.adk.tools.tool_context import ToolContext
    
    # Types imports
    from google.genai import types
    
    # Create aliases for orchestration patterns
    # ADK doesn't have built-in Sequential/Parallel/Loop agents
    # These should be implemented using sub_agents parameter
    class SequentialAgent(Agent):
        """Sequential execution using sub_agents."""
        pass
    
    class ParallelAgent(Agent):
        """Parallel execution using sub_agents."""  
        pass
    
    class LoopAgent(Agent):
        """Loop execution using sub_agents."""
        pass
    
    ADK_AVAILABLE = True
    logger.info("Successfully imported Google ADK")
    
except ImportError as e:
    ADK_AVAILABLE = False
    logger.warning(f"Google ADK not available: {e}. Using development fallbacks.")
    
    # Development fallback implementations
    
    @dataclass
    class Agent:
        """Development fallback for ADK Agent."""
        name: str
        model: str
        instruction: str
        description: str = ""
        tools: List[Callable] = None
        sub_agents: List['Agent'] = None
        output_key: Optional[str] = None
        
        def __post_init__(self):
            if self.tools is None:
                self.tools = []
            if self.sub_agents is None:
                self.sub_agents = []
            logger.debug(f"Created fallback Agent: {self.name}")
    
    # Alias for backward compatibility
    LlmAgent = Agent
    BaseAgent = Agent
    
    @dataclass
    class SequentialAgent(Agent):
        """Development fallback for Sequential Agent."""
        pass
    
    @dataclass
    class ParallelAgent(Agent):
        """Development fallback for Parallel Agent."""
        pass
    
    @dataclass
    class LoopAgent(Agent):
        """Development fallback for Loop Agent."""
        max_iterations: int = 3
    
    class FunctionTool:
        """Development fallback for FunctionTool."""
        def __init__(self, name: str, description: str, func: Callable):
            self.name = name
            self.description = description
            self.func = func
    
    class BaseTool:
        """Development fallback for BaseTool."""
        pass
    
    class AgentTool:
        """Development fallback for AgentTool."""
        def __init__(self, agent: Agent, skip_summarization: bool = False):
            self.agent = agent
            self.skip_summarization = skip_summarization
    
    class Runner:
        """Development fallback for Runner."""
        def __init__(self, agent: Agent, app_name: str = "test", session_service=None):
            self.agent = agent
            self.app_name = app_name
            self.session_service = session_service
    
    class SessionService:
        """Development fallback for SessionService."""
        def __init__(self):
            self.sessions = {}
    
    # Alias
    ArtifactService = SessionService
    
    class LiteLlm:
        """Development fallback for LiteLlm."""
        def __init__(self, model: str):
            self.model = model
    
    class ToolContext:
        """Development fallback for ToolContext."""
        def __init__(self):
            self.state = {}
    
    # Types fallback
    class types:
        @staticmethod
        def Content(**kwargs):
            return kwargs
        
        @staticmethod
        def Part(**kwargs):
            return kwargs
        
        Event = Dict[str, Any]


def check_adk_availability() -> bool:
    """Check if ADK is available."""
    return ADK_AVAILABLE


# Export all classes and constants
__all__ = [
    # Core classes
    'Agent',
    'LlmAgent', 
    'BaseAgent',
    'SequentialAgent',
    'ParallelAgent',
    'LoopAgent',
    
    # Tools
    'FunctionTool',
    'BaseTool',
    'AgentTool',
    
    # Runner and services
    'Runner',
    'SessionService',
    'ArtifactService',
    
    # Models
    'LiteLlm',
    
    # Context
    'ToolContext',
    
    # Types
    'types',
    
    # Constants
    'ADK_AVAILABLE',
    'check_adk_availability'
]