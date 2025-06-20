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
    # Core agent imports
    from google.adk.agents import Agent, LlmAgent, BaseAgent
    from google.adk.agents import SequentialAgent, ParallelAgent, LoopAgent
    
    # Tool imports
    from google.adk.tools import Tool, AgentTool
    from google.adk.tools.function_tool import FunctionTool
    
    # Runner and session imports
    from google.adk.runners import Runner, InMemoryRunner
    from google.adk.sessions import InMemorySessionService, Session
    
    # Model imports
    from google.adk.models.lite_llm import LiteLlm
    
    # Types imports
    from google.genai.types import Part, Content, Event
    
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
    
    # Alias for compatibility
    LlmAgent = Agent
    
    class BaseAgent:
        """Development fallback for ADK BaseAgent."""
        def __init__(self, name: str, description: str = ""):
            self.name = name
            self.description = description
    
    @dataclass
    class SequentialAgent:
        """Development fallback for ADK SequentialAgent."""
        name: str
        sub_agents: List[Agent]
        description: str = ""
        
        def __post_init__(self):
            logger.debug(f"Created fallback SequentialAgent: {self.name}")
    
    @dataclass
    class ParallelAgent:
        """Development fallback for ADK ParallelAgent."""
        name: str
        sub_agents: List[Agent]
        description: str = ""
        
        def __post_init__(self):
            logger.debug(f"Created fallback ParallelAgent: {self.name}")
    
    @dataclass
    class LoopAgent:
        """Development fallback for ADK LoopAgent."""
        name: str
        sub_agents: List[Agent]
        max_iterations: int = 3
        description: str = ""
        
        def __post_init__(self):
            logger.debug(f"Created fallback LoopAgent: {self.name}")
    
    class Tool:
        """Development fallback for ADK Tool."""
        def __init__(self, function: Callable, name: Optional[str] = None):
            self.function = function
            self.name = name or function.__name__
    
    class AgentTool:
        """Development fallback for ADK AgentTool."""
        def __init__(self, agent: Agent):
            self.agent = agent
            self.name = agent.name
    
    FunctionTool = Tool  # Alias
    
    class Runner:
        """Development fallback for ADK Runner."""
        def __init__(self, agent: Agent, app_name: str = "default", 
                     session_service: Any = None):
            self.agent = agent
            self.app_name = app_name
            self.session_service = session_service or InMemorySessionService()
    
    InMemoryRunner = Runner  # Alias
    
    class InMemorySessionService:
        """Development fallback for ADK InMemorySessionService."""
        def __init__(self):
            self.sessions = {}
        
        async def create_session(self, app_name: str, user_id: str, 
                               session_id: Optional[str] = None) -> Dict:
            session = {
                'id': session_id or f"session_{len(self.sessions)}",
                'app_name': app_name,
                'user_id': user_id,
                'state': {},
                'events': []
            }
            self.sessions[session['id']] = session
            return session
    
    Session = Dict[str, Any]  # Type alias
    
    class LiteLlm:
        """Development fallback for ADK LiteLlm."""
        def __init__(self, model: str):
            self.model = model
            
        def __str__(self):
            return f"LiteLlm({self.model})"
    
    # Type fallbacks
    class Part:
        """Development fallback for genai Part."""
        def __init__(self, text: str = "", data: bytes = None):
            self.text = text
            self.data = data
    
    class Content:
        """Development fallback for genai Content."""
        def __init__(self, parts: List[Part]):
            self.parts = parts
    
    class Event:
        """Development fallback for genai Event."""
        def __init__(self, content: Content, author: str = "agent"):
            self.content = content
            self.author = author


# Model constants (ADK-compatible)
MODEL_GEMINI_2_FLASH = "gemini-2.0-flash-latest"
MODEL_GEMINI_1_5_PRO = "gemini-1.5-pro-latest"
MODEL_GEMINI_1_5_FLASH = "gemini-1.5-flash-latest"

# Helper function to check ADK availability
def check_adk_availability() -> bool:
    """Check if ADK is available."""
    return ADK_AVAILABLE


# Helper to create appropriate model reference
def create_model_reference(model_name: str) -> Any:
    """Create appropriate model reference based on ADK availability."""
    if not ADK_AVAILABLE:
        return model_name
    
    # Gemini models can be used directly
    if model_name.startswith("gemini"):
        return model_name
    
    # Other models need LiteLlm wrapper
    return LiteLlm(model=model_name)


# Export all symbols
__all__ = [
    # Classes
    'Agent',
    'LlmAgent',
    'BaseAgent',
    'SequentialAgent',
    'ParallelAgent',
    'LoopAgent',
    'Tool',
    'AgentTool',
    'FunctionTool',
    'Runner',
    'InMemoryRunner',
    'InMemorySessionService',
    'Session',
    'LiteLlm',
    'Part',
    'Content',
    'Event',
    
    # Constants
    'ADK_AVAILABLE',
    'MODEL_GEMINI_2_FLASH',
    'MODEL_GEMINI_1_5_PRO',
    'MODEL_GEMINI_1_5_FLASH',
    
    # Helper functions
    'check_adk_availability',
    'create_model_reference',
]