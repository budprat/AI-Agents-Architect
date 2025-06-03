from typing import Dict, Type, Optional, List
from .base_tool import BaseTool
import logging

logger = logging.getLogger(__name__)


class ToolRegistry:
    """Registry for managing tools across agents."""
    
    _tools: Dict[str, Type[BaseTool]] = {}
    _instances: Dict[str, BaseTool] = {}
    
    @classmethod
    def register(cls, name: str, tool_class: Type[BaseTool]):
        """Register a tool class."""
        cls._tools[name] = tool_class
        logger.info(f"Registered tool: {name}")
    
    @classmethod
    def get(cls, name: str) -> Optional[BaseTool]:
        """Get a tool instance by name."""
        if name in cls._instances:
            return cls._instances[name]
        
        if name in cls._tools:
            instance = cls._tools[name]()
            cls._instances[name] = instance
            return instance
        
        logger.warning(f"Tool not found: {name}")
        return None
    
    @classmethod
    def list_tools(cls) -> List[str]:
        """List all registered tools."""
        return list(cls._tools.keys())
    
    @classmethod
    def get_tools_by_capability(cls, capability: str) -> List[BaseTool]:
        """Get tools that have a specific capability."""
        tools = []
        for name in cls._tools:
            tool = cls.get(name)
            if tool and capability in tool.capabilities:
                tools.append(tool)
        return tools
    
    @classmethod
    def clear(cls):
        """Clear all registered tools."""
        cls._tools.clear()
        cls._instances.clear()