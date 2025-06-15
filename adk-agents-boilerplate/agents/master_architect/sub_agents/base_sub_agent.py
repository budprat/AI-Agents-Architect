"""Base class for all Master Architect sub-agents"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, List
import logging
from datetime import datetime
import dspy

logger = logging.getLogger(__name__)


class BaseSubAgent(ABC):
    """
    Base class for specialized sub-agents in the Master Architect system.
    Each sub-agent focuses on a specific phase of the design process.
    """
    
    def __init__(self, 
                 name: str, 
                 model: str = "gemini-2.0-flash",
                 temperature: float = 0.7,
                 max_tokens: int = 2000):
        self.name = name
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens
        
        # Initialize DSPy for prompt optimization
        self.dspy_model = dspy.LM(f'google/{model}', 
                                  max_tokens=max_tokens,
                                  temperature=temperature)
        
        # Metrics tracking
        self.metrics = {
            "invocations": 0,
            "successful_completions": 0,
            "errors": 0,
            "average_response_time": 0
        }
    
    @abstractmethod
    def get_description(self) -> str:
        """Get a description of what this sub-agent does."""
        pass
    
    @abstractmethod
    def get_instruction(self) -> str:
        """Get the core instruction/prompt for this sub-agent."""
        pass
    
    @abstractmethod
    async def process(self, 
                     context: Dict[str, Any], 
                     user_input: str,
                     **kwargs) -> Dict[str, Any]:
        """
        Process a request within the sub-agent's domain.
        
        Args:
            context: Current workflow context and state
            user_input: User's input/response
            **kwargs: Additional parameters specific to the sub-agent
            
        Returns:
            Dict containing the processed result
        """
        pass
    
    async def invoke(self, context: Dict[str, Any], **kwargs) -> Dict[str, Any]:
        """
        Main entry point for sub-agent invocation.
        Handles metrics, error handling, and logging.
        """
        start_time = datetime.utcnow()
        self.metrics["invocations"] += 1
        
        try:
            # Configure DSPy context
            with dspy.configure(lm=self.dspy_model):
                result = await self.process(context, **kwargs)
            
            self.metrics["successful_completions"] += 1
            
            # Update average response time
            elapsed = (datetime.utcnow() - start_time).total_seconds()
            self._update_avg_response_time(elapsed)
            
            logger.info(f"{self.name} completed successfully in {elapsed:.2f}s")
            return result
            
        except Exception as e:
            self.metrics["errors"] += 1
            logger.error(f"{self.name} error: {str(e)}")
            return {
                "error": str(e),
                "status": "failed",
                "agent": self.name
            }
    
    def _update_avg_response_time(self, elapsed: float):
        """Update rolling average response time."""
        current_avg = self.metrics["average_response_time"]
        count = self.metrics["successful_completions"]
        self.metrics["average_response_time"] = (
            (current_avg * (count - 1) + elapsed) / count
        )
    
    def get_metrics(self) -> Dict[str, Any]:
        """Get current metrics for this sub-agent."""
        return self.metrics.copy()
    
    def validate_context(self, context: Dict[str, Any], required_fields: List[str]) -> bool:
        """
        Validate that required fields exist in context.
        
        Args:
            context: Context dictionary to validate
            required_fields: List of required field names
            
        Returns:
            True if all required fields exist, False otherwise
        """
        for field in required_fields:
            if field not in context:
                logger.warning(f"{self.name}: Missing required field '{field}' in context")
                return False
        return True
    
    def extract_from_context(self, context: Dict[str, Any], 
                           field: str, 
                           default: Any = None) -> Any:
        """Safely extract a field from context with a default value."""
        return context.get(field, default)
    
    async def generate_prompt(self, template: str, **kwargs) -> str:
        """
        Generate a prompt from a template using DSPy optimization.
        
        Args:
            template: Prompt template with {placeholders}
            **kwargs: Values to fill in the template
            
        Returns:
            Optimized prompt string
        """
        # Simple template filling for now
        # In production, this would use DSPy's prompt optimization
        prompt = template
        for key, value in kwargs.items():
            prompt = prompt.replace(f"{{{key}}}", str(value))
        return prompt
    
    def format_response(self, 
                       content: str,
                       metadata: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Format a standard response from the sub-agent.
        
        Args:
            content: Main response content
            metadata: Optional metadata to include
            
        Returns:
            Formatted response dictionary
        """
        response = {
            "agent": self.name,
            "content": content,
            "timestamp": datetime.utcnow().isoformat(),
            "status": "success"
        }
        
        if metadata:
            response["metadata"] = metadata
            
        return response