"""Tool Mappings for ADK V2 - Simple wrapper for backward compatibility.

This module provides a simple wrapper around the new tool functions
for backward compatibility with existing code, including domain-specific
tool name mappings.
"""

from typing import Dict, List, Any, Optional, Callable
import logging

from .tool_functions import (
    TOOL_FUNCTIONS,
    get_tool_function,
    list_available_tools
)

logger = logging.getLogger(__name__)

# Domain-specific tool mappings to generic tool functions
TOOL_NAME_ALIASES: Dict[str, str] = {
    # Calculator tool mappings
    "calculator_add": "execute_task",
    "calculator_subtract": "execute_task",
    "calculator_multiply": "execute_task",
    "calculator_divide": "execute_task",
    "calculator_compute": "execute_task",
    
    # Weather tool mappings
    "get_weather": "retrieve_memory",  # Weather data can be stored/retrieved from memory
    "weather_forecast": "retrieve_memory",
    "check_weather": "retrieve_memory",
    
    # Translation tool mappings
    "translate_text": "reframe_narrative",  # Translation is reframing in another language
    "translate": "reframe_narrative",
    "language_translate": "reframe_narrative",
    
    # Data analysis tool mappings
    "analyze_data": "analyze_sentiment",  # Closest available analysis tool
    "data_query": "execute_queries",  # Query execution
    "visualize_data": "create_dashboards",  # Dashboard creation for visualization
    
    # Research tool mappings
    "web_search": "synthesize_sources",  # Synthesize from various sources
    "search_web": "synthesize_sources",
    "research_topic": "synthesize_sources",
    
    # Code tool mappings
    "generate_code": "create_summary",  # Creating code is like creating a summary
    "explain_code": "explain_reasoning",  # Explanation tools
    "debug_code": "debug_errors",  # Debug tools
    
    # File operation mappings
    "read_file": "retrieve_memory",  # File content can be retrieved from memory
    "write_file": "store_memory",  # File content can be stored to memory
    "list_files": "retrieve_memory",
    
    # API tool mappings
    "call_api": "execute_task",
    "api_request": "execute_task"
}


def create_domain_specific_tool(tool_name: str, base_function: Callable) -> Callable:
    """Create a domain-specific wrapper around a generic tool function."""
    async def wrapped_tool(*args, **kwargs):
        # Add domain-specific context based on tool name
        if "calculator" in tool_name:
            kwargs["context"] = "mathematical_computation"
            kwargs["operation"] = tool_name.replace("calculator_", "")
        elif "weather" in tool_name:
            kwargs["context"] = "weather_data"
            kwargs["data_type"] = "weather"
        elif "translate" in tool_name:
            kwargs["context"] = "language_translation"
        
        # Call the base function with enhanced context
        return await base_function(*args, **kwargs)
    
    # Preserve function metadata
    wrapped_tool.__name__ = tool_name
    wrapped_tool.__doc__ = f"Domain-specific wrapper for {base_function.__name__}"
    
    return wrapped_tool


def get_tool_by_name(name: str) -> Optional[Callable]:
    """Get tool function by name (supports aliases)."""
    # First check if it's a direct tool name
    tool = get_tool_function(name)
    if tool:
        return tool
    
    # Check if it's an alias
    if name in TOOL_NAME_ALIASES:
        base_name = TOOL_NAME_ALIASES[name]
        base_tool = get_tool_function(base_name)
        if base_tool:
            # Create domain-specific wrapper
            return create_domain_specific_tool(name, base_tool)
    
    return None


class Tool:
    """Minimal Tool wrapper for backward compatibility."""
    
    def __init__(self, name: str, func: Callable):
        self.name = name
        self.func = func
    
    async def __call__(self, *args, **kwargs):
        """Execute the tool."""
        return await self.func(*args, **kwargs)


class ToolRegistry:
    """Registry wrapper for backward compatibility."""
    
    def __init__(self):
        self.tools = TOOL_FUNCTIONS
    
    def get_tool(self, name: str) -> Optional[Tool]:
        """Get tool by name (supports aliases)."""
        func = get_tool_by_name(name)
        if func:
            return Tool(name, func)
        return None
    
    def get_tools_for_agent(self, tool_names: List[str]) -> List[Callable]:
        """Get multiple tools for an agent - returns functions directly."""
        tools = []
        for name in tool_names:
            func = get_tool_by_name(name)
            if func:
                tools.append(func)
            else:
                logger.warning(f"Tool '{name}' not found")
        return tools


# Helper function for backward compatibility
def create_tools_for_agent(tool_names: List[str]) -> List[Callable]:
    """Create tools for an agent based on tool names (supports aliases)."""
    tools = []
    for name in tool_names:
        func = get_tool_by_name(name)
        if func:
            tools.append(func)
    return tools


# Export for backward compatibility
__all__ = [
    'Tool',
    'ToolRegistry',
    'create_tools_for_agent',
    'TOOL_FUNCTIONS',
    'get_tool_function',
    'get_tool_by_name',
    'list_available_tools',
    'TOOL_NAME_ALIASES',
    'create_domain_specific_tool'
]