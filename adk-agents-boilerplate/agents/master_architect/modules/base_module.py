"""Base class for all capability modules."""

from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional
from pathlib import Path
from jinja2 import Environment, FileSystemLoader, Template
import logging

logger = logging.getLogger(__name__)


class BaseModule(ABC):
    """Abstract base class for capability modules."""
    
    def __init__(self):
        self.name: str = ""
        self.description: str = ""
        self.dependencies: List[str] = []
        self.imports: List[str] = []
        self._setup_templates()
    
    def _setup_templates(self):
        """Set up Jinja2 template environment."""
        template_dir = Path(__file__).parent / "templates"
        if template_dir.exists():
            self.env = Environment(loader=FileSystemLoader(str(template_dir)))
        else:
            self.env = None
    
    def _render_template(self, template_name: str, context: Dict[str, Any]) -> str:
        """Render a template with given context."""
        if self.env:
            try:
                template = self.env.get_template(template_name)
                return template.render(**context)
            except Exception as e:
                logger.error(f"Error rendering template {template_name}: {e}")
                # Fall back to inline template
        
        # Use inline template from generate_code
        return self.generate_code(context)
    
    @abstractmethod
    def generate_code(self, config: Dict[str, Any]) -> str:
        """Generate the module implementation code.
        
        Args:
            config: Module-specific configuration
            
        Returns:
            Generated Python code for the module
        """
        pass
    
    @abstractmethod
    def generate_imports(self) -> List[str]:
        """Generate import statements required by this module.
        
        Returns:
            List of import statements
        """
        pass
    
    def get_dependencies(self) -> List[str]:
        """Get package dependencies required by this module.
        
        Returns:
            List of pip package names with versions
        """
        return self.dependencies.copy()
    
    def validate_config(self, config: Dict[str, Any]) -> bool:
        """Validate module configuration.
        
        Args:
            config: Module configuration to validate
            
        Returns:
            True if valid, False otherwise
        """
        # Default implementation - override in subclasses
        return True
    
    def get_initialization_code(self, config: Dict[str, Any]) -> str:
        """Generate initialization code for the module.
        
        Args:
            config: Module configuration
            
        Returns:
            Code to initialize the module in agent __init__
        """
        # Default implementation - override if needed
        return ""
    
    def get_method_definitions(self, config: Dict[str, Any]) -> str:
        """Generate method definitions for the agent class.
        
        Args:
            config: Module configuration
            
        Returns:
            Method definitions to add to agent class
        """
        # Default implementation returns the full module code
        return self.generate_code(config)