"""Sub-Agent Registry for Master Architect V2.0"""

from typing import Dict, Optional, List, Any
import logging
from agents.master_architect.sub_agents.base_sub_agent import BaseSubAgent
from agents.master_architect.sub_agents.domain_analyzer_v2 import DomainAnalyzerV2Agent as DomainAnalyzerAgent
from agents.master_architect.sub_agents.ethics_guardian import EthicsGuardianAgent
from agents.master_architect.sub_agents.module_selector import ModuleSelectorAgent

logger = logging.getLogger(__name__)


class SubAgentRegistry:
    """
    Registry for managing specialized sub-agents in the Master Architect system.
    Provides centralized access and lifecycle management for all sub-agents.
    """
    
    def __init__(self):
        self._agents: Dict[str, BaseSubAgent] = {}
        self._initialized = False
        
    def initialize(self):
        """Initialize all sub-agents."""
        if self._initialized:
            return
            
        logger.info("Initializing Sub-Agent Registry...")
        
        # Register core sub-agents
        self.register_agent("domain_analyzer", DomainAnalyzerAgent())
        self.register_agent("ethics_guardian", EthicsGuardianAgent())
        self.register_agent("module_selector", ModuleSelectorAgent())
        
        # Register placeholder agents for now
        # These will be implemented next
        self.register_agent("knowledge_engineer", self._create_placeholder_agent(
            "knowledge_engineer",
            "Configures domain knowledge and expertise requirements"
        ))
        self.register_agent("system_architect", self._create_placeholder_agent(
            "system_architect", 
            "Designs overall agent system architecture"
        ))
        self.register_agent("pipeline_designer", self._create_placeholder_agent(
            "pipeline_designer",
            "Designs agent workflow and decision logic"
        ))
        self.register_agent("output_designer", self._create_placeholder_agent(
            "output_designer",
            "Designs output formats and user interfaces"
        ))
        self.register_agent("simulation_validator", self._create_placeholder_agent(
            "simulation_validator",
            "Validates agent design through simulation"
        ))
        self.register_agent("deployment_packager", self._create_placeholder_agent(
            "deployment_packager",
            "Generates complete deployment packages"
        ))
        
        self._initialized = True
        logger.info(f"Sub-Agent Registry initialized with {len(self._agents)} agents")
    
    def register_agent(self, name: str, agent: BaseSubAgent):
        """Register a sub-agent in the registry."""
        if name in self._agents:
            logger.warning(f"Overwriting existing agent: {name}")
        
        self._agents[name] = agent
        logger.debug(f"Registered sub-agent: {name}")
    
    def get_agent(self, name: str) -> Optional[BaseSubAgent]:
        """Get a sub-agent by name."""
        if not self._initialized:
            self.initialize()
            
        agent = self._agents.get(name)
        if not agent:
            logger.error(f"Sub-agent not found: {name}")
        return agent
    
    def list_agents(self) -> List[str]:
        """List all registered sub-agent names."""
        if not self._initialized:
            self.initialize()
        return list(self._agents.keys())
    
    def get_agent_info(self, name: str) -> Optional[Dict[str, Any]]:
        """Get information about a specific sub-agent."""
        agent = self.get_agent(name)
        if not agent:
            return None
            
        return {
            "name": agent.name,
            "description": agent.get_description(),
            "model": agent.model,
            "temperature": agent.temperature,
            "metrics": agent.get_metrics()
        }
    
    def get_all_agents_info(self) -> Dict[str, Dict[str, Any]]:
        """Get information about all registered sub-agents."""
        return {
            name: self.get_agent_info(name)
            for name in self.list_agents()
        }
    
    async def invoke_agent(self, 
                          name: str,
                          context: Dict[str, Any],
                          **kwargs) -> Dict[str, Any]:
        """
        Invoke a sub-agent by name.
        
        Args:
            name: Name of the sub-agent to invoke
            context: Current workflow context
            **kwargs: Additional arguments for the agent
            
        Returns:
            Agent response or error
        """
        agent = self.get_agent(name)
        if not agent:
            return {
                "error": f"Sub-agent '{name}' not found",
                "status": "failed",
                "available_agents": self.list_agents()
            }
        
        try:
            result = await agent.invoke(context, **kwargs)
            return result
        except Exception as e:
            logger.error(f"Error invoking sub-agent {name}: {str(e)}")
            return {
                "error": str(e),
                "status": "failed",
                "agent": name
            }
    
    def get_metrics(self) -> Dict[str, Dict[str, Any]]:
        """Get metrics for all sub-agents."""
        return {
            name: agent.get_metrics()
            for name, agent in self._agents.items()
        }
    
    def _create_placeholder_agent(self, name: str, description: str) -> BaseSubAgent:
        """Create a placeholder agent for unimplemented sub-agents."""
        
        class PlaceholderAgent(BaseSubAgent):
            def __init__(self, agent_name: str, agent_description: str):
                super().__init__(name=agent_name)
                self.agent_description = agent_description
            
            def get_description(self) -> str:
                return self.agent_description
            
            def get_instruction(self) -> str:
                return f"Placeholder agent for {self.name}"
            
            async def process(self, context: Dict[str, Any], user_input: str, **kwargs) -> Dict[str, Any]:
                return self.format_response(
                    content=f"{self.name} processing (placeholder implementation)",
                    metadata={
                        "placeholder": True,
                        "context_keys": list(context.keys()),
                        "kwargs": list(kwargs.keys())
                    }
                )
        
        return PlaceholderAgent(name, description)


# Global registry instance - created on first access
_sub_agent_registry = None

def get_sub_agent_registry():
    """Get or create the global sub-agent registry."""
    global _sub_agent_registry
    if _sub_agent_registry is None:
        _sub_agent_registry = SubAgentRegistry()
    return _sub_agent_registry

# For backward compatibility - lazy initialization
# sub_agent_registry = get_sub_agent_registry()
sub_agent_registry = None  # Will be initialized on first use