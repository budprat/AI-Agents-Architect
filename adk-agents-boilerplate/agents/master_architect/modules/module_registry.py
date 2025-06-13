"""Registry for capability modules."""

import logging
from typing import Dict, List, Optional
from agents.master_architect.models import CapabilityModule

logger = logging.getLogger(__name__)


class ModuleRegistry:
    """Manages available capability modules."""
    
    def __init__(self):
        self.modules: Dict[str, CapabilityModule] = {}
        self._load_builtin_modules()
    
    def _load_builtin_modules(self):
        """Load built-in capability modules."""
        from .capability_modules import get_builtin_modules
        
        for module in get_builtin_modules():
            self.register_module(module)
    
    def register_module(self, module: CapabilityModule):
        """Register a new capability module."""
        if module.id in self.modules:
            logger.warning(f"Module {module.id} already registered, overwriting")
        
        self.modules[module.id] = module
        logger.info(f"Registered module: {module.name}")
    
    def get_module(self, module_id: str) -> Optional[CapabilityModule]:
        """Get a specific module by ID."""
        return self.modules.get(module_id)
    
    def get_modules_by_category(self, category: str) -> List[CapabilityModule]:
        """Get all modules in a category."""
        return [m for m in self.modules.values() if m.category == category]
    
    def get_modules_by_domain(self, domain: str) -> List[CapabilityModule]:
        """Get modules compatible with a domain."""
        return [
            m for m in self.modules.values()
            if not m.compatible_domains or domain in m.compatible_domains
        ]
    
    def list_all_modules(self) -> List[CapabilityModule]:
        """Get all registered modules."""
        return list(self.modules.values())
    
    def compose_modules(self, module_ids: List[str]) -> Dict[str, str]:
        """Compose multiple modules into implementation code."""
        implementations = {}
        imports = set()
        methods = []
        
        for module_id in module_ids:
            module = self.get_module(module_id)
            if not module:
                logger.warning(f"Module {module_id} not found")
                continue
            
            # Collect imports
            if "imports" in module.configuration:
                imports.update(module.configuration["imports"])
            
            # Collect methods
            methods.append(module.implementation)
        
        # Build composed implementation
        implementations["imports"] = "\n".join(sorted(imports))
        implementations["methods"] = "\n\n".join(methods)
        
        return implementations