from abc import ABC, abstractmethod
from typing import Any, Dict, Optional, List
from pydantic import BaseModel
import logging

logger = logging.getLogger(__name__)


class ToolResponse(BaseModel):
    """Response from a tool execution."""
    success: bool
    data: Any
    error: Optional[str] = None
    metadata: Dict[str, Any] = {}
    artifacts: List[Dict[str, Any]] = []


class BaseTool(ABC):
    """Base class for all tools following Google ADK patterns."""
    
    def __init__(self, name: str, description: str, parameters: Dict[str, Any] = None):
        self.name = name
        self.description = description
        self.parameters = parameters or {}
        self.capabilities = []
        
    @abstractmethod
    async def execute(self, **kwargs) -> ToolResponse:
        """Execute the tool with given parameters."""
        pass
    
    @abstractmethod
    def validate_parameters(self, **kwargs) -> bool:
        """Validate input parameters."""
        pass
    
    def get_schema(self) -> Dict[str, Any]:
        """Get JSON schema for the tool."""
        return {
            "name": self.name,
            "description": self.description,
            "parameters": self.parameters,
            "capabilities": self.capabilities
        }
    
    async def __call__(self, **kwargs) -> ToolResponse:
        """Make tool callable."""
        try:
            if not self.validate_parameters(**kwargs):
                return ToolResponse(
                    success=False,
                    data=None,
                    error="Invalid parameters"
                )
            
            logger.info(f"Executing tool: {self.name}")
            result = await self.execute(**kwargs)
            logger.info(f"Tool {self.name} executed successfully")
            return result
            
        except Exception as e:
            logger.error(f"Tool {self.name} failed: {str(e)}")
            return ToolResponse(
                success=False,
                data=None,
                error=str(e)
            )