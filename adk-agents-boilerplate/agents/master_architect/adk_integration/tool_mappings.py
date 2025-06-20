"""Tool Mappings for ADK V2 - Simple wrapper for backward compatibility.

This module provides a simple wrapper around the new tool functions
for backward compatibility with existing code.
"""

from typing import Dict, List, Any, Optional, Callable
import logging

from .tool_functions import (
    TOOL_FUNCTIONS,
    get_tool_function,
    list_available_tools
)

logger = logging.getLogger(__name__)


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
        """Get tool by name."""
        func = get_tool_function(name)
        if func:
            return Tool(name, func)
        return None
    
    def get_tools_for_agent(self, tool_names: List[str]) -> List[Callable]:
        """Get multiple tools for an agent - returns functions directly."""
        tools = []
        for name in tool_names:
            func = get_tool_function(name)
            if func:
                tools.append(func)
            else:
                logger.warning(f"Tool '{name}' not found")
        return tools


# Helper function for backward compatibility
def create_tools_for_agent(tool_names: List[str]) -> List[Callable]:
    """Create tools for an agent based on tool names."""
    tools = []
    for name in tool_names:
        func = get_tool_function(name)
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
    'list_available_tools'
]