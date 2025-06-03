#!/usr/bin/env python3
"""
ADK Adapter for making agents compatible with Google ADK's api_server command.

This adapter converts our custom BaseAgent implementations to be compatible
with Google ADK's expected agent structure and root_agent pattern.
"""

import os
import sys
from typing import Optional, Dict, Any, List, Callable
from pathlib import Path

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

try:
    from google.adk.agents import Agent as ADKAgent
    from google.adk.services import ArtifactService, SessionService
except ImportError:
    # Fallback for when google.adk is not installed
    print("Warning: google.adk not installed. Using mock implementation.")
    from unittest.mock import Mock
    ADKAgent = Mock
    ArtifactService = Mock
    SessionService = Mock


class ADKAdapter:
    """
    Adapter to convert custom BaseAgent instances to ADK-compatible agents.
    
    This adapter creates a bridge between our custom agent architecture
    and Google ADK's expected agent structure.
    """
    
    @staticmethod
    def create_root_agent(
        agent_class,
        model: str = None,
        api_key: str = None,
        **kwargs
    ) -> ADKAgent:
        """
        Creates an ADK-compatible root_agent from a custom agent class.
        
        Args:
            agent_class: The custom agent class (e.g., CalculatorAgent)
            model: The model to use (defaults to environment variable or gemini-1.5-flash)
            api_key: The API key (defaults to environment variable)
            **kwargs: Additional arguments to pass to the agent
            
        Returns:
            An ADK Agent instance that can be used as root_agent
        """
        # Get configuration from environment
        model = model or os.getenv("GOOGLE_MODEL", "gemini-1.5-flash")
        api_key = api_key or os.getenv("GOOGLE_API_KEY")
        
        # Create instance of our custom agent
        custom_agent = agent_class(**kwargs)
        
        # Extract tools from the custom agent
        tools = []
        if hasattr(custom_agent, 'tools'):
            tools = custom_agent.tools
        
        # Create ADK-compatible agent
        adk_agent = ADKAgent(
            name=custom_agent.name,
            description=custom_agent.description,
            model=model,
            instruction=custom_agent.get_default_instruction(),
            tools=tools,
            api_key=api_key
        )
        
        # Store reference to custom agent for advanced features
        adk_agent._custom_agent = custom_agent
        
        return adk_agent
    
    @staticmethod
    def create_tool_wrapper(func: Callable) -> Callable:
        """
        Wraps a custom tool function to be ADK-compatible.
        
        Args:
            func: The tool function to wrap
            
        Returns:
            An ADK-compatible tool function
        """
        def wrapper(*args, **kwargs):
            try:
                return func(*args, **kwargs)
            except Exception as e:
                return f"Error executing tool: {str(e)}"
        
        # Copy metadata
        wrapper.__name__ = func.__name__
        wrapper.__doc__ = func.__doc__
        
        return wrapper
    
    @staticmethod
    def convert_tools(tools: List[Callable]) -> List[Callable]:
        """
        Converts a list of custom tools to ADK-compatible tools.
        
        Args:
            tools: List of tool functions
            
        Returns:
            List of ADK-compatible tool functions
        """
        return [ADKAdapter.create_tool_wrapper(tool) for tool in tools]
    
    @staticmethod
    def create_hybrid_agent(
        agent_class,
        model: str = None,
        api_key: str = None,
        enable_session: bool = True,
        enable_artifacts: bool = True,
        **kwargs
    ) -> ADKAgent:
        """
        Creates a hybrid agent that supports both ADK and custom features.
        
        This creates an agent that can work with ADK's api_server while
        maintaining access to custom features like session management.
        
        Args:
            agent_class: The custom agent class
            model: The model to use
            api_key: The API key
            enable_session: Enable session management
            enable_artifacts: Enable artifact support
            **kwargs: Additional arguments
            
        Returns:
            A hybrid ADK Agent instance
        """
        # Create base ADK agent
        adk_agent = ADKAdapter.create_root_agent(
            agent_class, model, api_key, **kwargs
        )
        
        # Add session and artifact services if enabled
        if enable_session:
            adk_agent._session_service = SessionService()
        
        if enable_artifacts:
            adk_agent._artifact_service = ArtifactService()
        
        return adk_agent


def create_adk_compatible_agent(
    agent_name: str,
    agents_dir: str = "agents"
) -> Optional[ADKAgent]:
    """
    Dynamically creates an ADK-compatible agent by name.
    
    Args:
        agent_name: Name of the agent (e.g., "calculator", "weather")
        agents_dir: Directory containing agents
        
    Returns:
        ADK-compatible agent or None if not found
    """
    try:
        # Import the agent module dynamically
        agent_module = __import__(
            f"{agents_dir}.{agent_name}.{agent_name}_agent",
            fromlist=[f"{agent_name.title()}Agent"]
        )
        
        # Get the agent class
        agent_class_name = f"{agent_name.title().replace('_', '')}Agent"
        agent_class = getattr(agent_module, agent_class_name)
        
        # Create ADK-compatible agent
        return ADKAdapter.create_root_agent(agent_class)
        
    except Exception as e:
        print(f"Error creating ADK-compatible agent '{agent_name}': {e}")
        return None


# Example usage for testing
if __name__ == "__main__":
    # Example: Create ADK-compatible calculator agent
    from agents.calculator.calculator_agent import CalculatorAgent
    
    # Create root_agent
    root_agent = ADKAdapter.create_root_agent(CalculatorAgent)
    print(f"Created ADK-compatible agent: {root_agent.name}")
    print(f"Description: {root_agent.description}")
    print(f"Model: {root_agent.model}")