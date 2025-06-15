"""Registry for capability modules."""

import logging
from typing import Dict, List, Optional, Any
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
        
        # Load specialized modules
        self._load_specialized_modules()
    
    def _load_specialized_modules(self):
        """Load specialized advanced modules."""
        try:
            from .specialized import (
                MCPIntegrationModule,
                RAGModule,
                StreamingModule,
                MultiModalModule,
                CodeExecutionModule,
                EthicalScaffoldingModule,
                EmotionalIntelligenceModule,
                ContinuousLearningModule,
                SacredSpaceController,
                MultiAgentOrchestration,
                MetaIntelligenceLayer
            )
            
            from .specialized.domain import (
                MedicalTriageModule,
                LegalAnalyzerModule,
                FinancialRiskModule,
                CreativeContinuityModule
            )
            
            # Create instances and convert to CapabilityModule format
            specialized_modules = [
                MCPIntegrationModule(),
                RAGModule(),
                StreamingModule(),
                MultiModalModule(),
                CodeExecutionModule(),
                EthicalScaffoldingModule(),
                EmotionalIntelligenceModule(),
                ContinuousLearningModule(),
                SacredSpaceController(),
                MultiAgentOrchestration(),
                MetaIntelligenceLayer(),
                MedicalTriageModule(),
                LegalAnalyzerModule(),
                FinancialRiskModule(),
                CreativeContinuityModule()
            ]
            
            for module in specialized_modules:
                # Determine category based on module type
                if hasattr(module, 'name') and any(domain in module.name for domain in ['medical', 'legal', 'financial', 'creative']):
                    category = "domain_expert"
                elif hasattr(module, 'name') and any(feature in module.name for feature in ['ethical', 'emotional']):
                    category = "safety"
                elif hasattr(module, 'name') and 'continuous_learning' in module.name:
                    category = "advanced"
                else:
                    category = "advanced"
                
                # Convert specialized module to CapabilityModule
                capability_module = CapabilityModule(
                    id=module.name,
                    name=module.name.replace('_', ' ').title(),
                    category=category,
                    description=module.description,
                    implementation=module.generate_code({}),
                    configuration={
                        "imports": module.generate_imports(),
                        "dependencies": module.get_dependencies(),
                        "init_code": module.get_initialization_code({})
                    },
                    compatible_domains=self._get_compatible_domains(module.name)
                )
                self.register_module(capability_module)
                
        except Exception as e:
            logger.error(f"Failed to load specialized modules: {str(e)}")
    
    def _get_compatible_domains(self, module_name: str) -> List[str]:
        """Determine compatible domains for a module based on its name."""
        # Domain-specific modules
        if "medical" in module_name:
            return ["healthcare", "medical", "health"]
        elif "legal" in module_name:
            return ["legal", "compliance", "regulatory"]
        elif "financial" in module_name:
            return ["finance", "banking", "investment", "trading"]
        elif "creative" in module_name:
            return ["creative", "entertainment", "media", "gaming"]
        # All other modules are compatible with all domains
        return []
    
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
    
    def compose_modules(self, module_ids: List[str], config: Optional[Dict[str, Any]] = None) -> Dict[str, str]:
        """Compose multiple modules into implementation code."""
        implementations = {}
        imports = set()
        methods = []
        init_code = []
        all_dependencies = []
        
        for module_id in module_ids:
            module = self.get_module(module_id)
            if not module:
                logger.warning(f"Module {module_id} not found")
                continue
            
            # Get module-specific config
            module_config = {}
            if config and module_id in config:
                module_config = config[module_id]
            
            # Handle specialized modules differently
            if module.category == "advanced":
                # Re-generate code with specific config
                try:
                    from .specialized import SPECIALIZED_MODULES
                    if module_id in SPECIALIZED_MODULES:
                        specialized_instance = SPECIALIZED_MODULES[module_id]()
                        module.implementation = specialized_instance.generate_code(module_config)
                        module.configuration["imports"] = specialized_instance.generate_imports()
                        module.configuration["init_code"] = specialized_instance.get_initialization_code(module_config)
                        module.configuration["dependencies"] = specialized_instance.get_dependencies()
                except Exception as e:
                    logger.error(f"Failed to regenerate specialized module {module_id}: {str(e)}")
            
            # Collect imports
            if "imports" in module.configuration:
                if isinstance(module.configuration["imports"], list):
                    imports.update(module.configuration["imports"])
                else:
                    imports.add(module.configuration["imports"])
            
            # Collect initialization code
            if "init_code" in module.configuration:
                init_code.append(module.configuration["init_code"])
            
            # Collect dependencies
            if "dependencies" in module.configuration:
                all_dependencies.extend(module.configuration["dependencies"])
            
            # Collect methods
            methods.append(module.implementation)
        
        # Build composed implementation
        implementations["imports"] = "\n".join(sorted(imports))
        implementations["methods"] = "\n\n".join(methods)
        implementations["init_code"] = "\n".join(init_code)
        implementations["dependencies"] = list(set(all_dependencies))
        
        return implementations