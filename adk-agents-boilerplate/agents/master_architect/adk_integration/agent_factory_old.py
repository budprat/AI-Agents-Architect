"""ADK Agent Factory for Master Architect V2.0 Enhanced.

Creates Google ADK agents from universal agent definitions.
"""

from typing import Dict, List, Any, Optional
import logging
from datetime import datetime

# ADK imports (will be actual ADK imports in production)
try:
    from google.generativeai import genai
    from common.adk_compatibility import (
        LlmAgent, SequentialAgent, Tool, AgentConfig,
        create_llm_agent, create_sequential_agent
    )
    ADK_AVAILABLE = True
except ImportError:
    ADK_AVAILABLE = False
    logger = logging.getLogger(__name__)
    logger.warning("ADK not available, using mock implementations")
    
    # Mock classes for development
    class LlmAgent:
        def __init__(self, name, model, system_instruction, tools=None):
            self.name = name
            self.model = model
            self.system_instruction = system_instruction
            self.tools = tools or []
    
    class SequentialAgent:
        def __init__(self, name, sub_agents):
            self.name = name
            self.sub_agents = sub_agents

from ..routing.agent_definitions import AgentDefinition, UNIVERSAL_24_AGENTS
from .tool_mappings import ToolRegistry

logger = logging.getLogger(__name__)


class ADKAgentFactory:
    """Factory for creating Google ADK agents from definitions."""
    
    def __init__(self, project_id: str = "master-architect-v2", 
                 region: str = "us-central1"):
        self.project_id = project_id
        self.region = region
        self.tool_registry = ToolRegistry()
        self.created_agents = {}
        self.creation_history = []
        
        # Default model configuration
        self.default_model = "gemini-2.0-flash-latest"
        self.default_temperature = 0.7
        
        # DSPy optimization placeholder
        self.dspy_enabled = False
        self.dspy_optimizer = None
        
        logger.info(f"ADKAgentFactory initialized for project: {project_id}")
    
    async def create_agent(self, agent_def: AgentDefinition, 
                          config: Optional[Dict[str, Any]] = None) -> Any:
        """
        Create ADK agent from definition.
        
        Args:
            agent_def: Agent definition
            config: Optional configuration overrides
            
        Returns:
            Created ADK agent instance
        """
        logger.info(f"Creating agent: {agent_def.name} (ID: {agent_def.id})")
        
        # Merge configurations
        agent_config = self._merge_config(agent_def, config)
        
        # Create based on type
        if agent_def.adk_type == "LlmAgent":
            agent = await self._create_llm_agent(agent_def, agent_config)
        elif agent_def.adk_type == "SequentialAgent":
            agent = await self._create_sequential_agent(agent_def, agent_config)
        else:
            raise ValueError(f"Unknown agent type: {agent_def.adk_type}")
        
        # Apply optimizations if enabled
        if self.dspy_enabled and self.dspy_optimizer:
            agent = await self._optimize_agent(agent, agent_def)
        
        # Register agent
        self._register_agent(agent_def.id, agent)
        
        return agent
    
    async def create_agents_batch(self, agent_ids: List[int]) -> Dict[int, Any]:
        """Create multiple agents in batch."""
        agents = {}
        
        for agent_id in agent_ids:
            if agent_id in UNIVERSAL_24_AGENTS:
                agent_def = UNIVERSAL_24_AGENTS[agent_id]
                try:
                    agent = await self.create_agent(agent_def)
                    agents[agent_id] = agent
                except Exception as e:
                    logger.error(f"Failed to create agent {agent_id}: {e}")
        
        return agents
    
    async def _create_llm_agent(self, agent_def: AgentDefinition, 
                               config: Dict[str, Any]) -> Any:
        """Create LLM-based agent."""
        # Create tools
        tools = self._create_tools(agent_def.tools)
        
        # Format system instruction
        system_instruction = self._format_system_instruction(agent_def)
        
        if ADK_AVAILABLE:
            # Use actual ADK
            agent = create_llm_agent(
                name=agent_def.name.lower().replace(" ", "_"),
                model=config.get('model', self.default_model),
                system_instruction=system_instruction,
                tools=tools,
                temperature=config.get('temperature', self.default_temperature),
                max_tokens=config.get('max_tokens', None)
            )
        else:
            # Use mock for development
            agent = LlmAgent(
                name=agent_def.name.lower().replace(" ", "_"),
                model=config.get('model', self.default_model),
                system_instruction=system_instruction,
                tools=tools
            )
        
        logger.debug(f"Created LLM agent: {agent_def.name} with {len(tools)} tools")
        
        return agent
    
    async def _create_sequential_agent(self, agent_def: AgentDefinition,
                                     config: Dict[str, Any]) -> Any:
        """Create sequential agent with sub-agents."""
        # Create sub-agents based on dependencies
        sub_agents = []
        
        for dep_id in agent_def.dependencies:
            if dep_id in UNIVERSAL_24_AGENTS:
                dep_agent_def = UNIVERSAL_24_AGENTS[dep_id]
                sub_agent = await self.create_agent(dep_agent_def)
                sub_agents.append(sub_agent)
        
        # If no dependencies, create default sub-agents
        if not sub_agents:
            # Create basic planning and execution agents
            planner = await self.create_agent(UNIVERSAL_24_AGENTS[1])  # Goal Planner
            executor = await self.create_agent(UNIVERSAL_24_AGENTS[8])  # Task Executor
            sub_agents = [planner, executor]
        
        if ADK_AVAILABLE:
            # Use actual ADK
            agent = create_sequential_agent(
                name=agent_def.name.lower().replace(" ", "_"),
                sub_agents=sub_agents
            )
        else:
            # Use mock for development
            agent = SequentialAgent(
                name=agent_def.name.lower().replace(" ", "_"),
                sub_agents=sub_agents
            )
        
        logger.debug(f"Created Sequential agent: {agent_def.name} with {len(sub_agents)} sub-agents")
        
        return agent
    
    def _create_tools(self, tool_names: List[str]) -> List[Any]:
        """Create tools for an agent."""
        tools = []
        
        for tool_name in tool_names:
            tool = self.tool_registry.get_tool(tool_name)
            if tool:
                tools.append(tool)
            else:
                logger.warning(f"Tool not found: {tool_name}")
        
        return tools
    
    def _format_system_instruction(self, agent_def: AgentDefinition) -> str:
        """Format system instruction with additional context."""
        base_instruction = agent_def.system_prompt
        
        # Add category context
        category_context = f"\nYou are a {agent_def.category.value} agent."
        
        # Add collaboration context if needed
        if agent_def.dependencies:
            collab_context = f"\nYou collaborate with other agents to complete complex tasks."
        else:
            collab_context = ""
        
        # Add framework context
        if agent_def.frameworks:
            framework_context = f"\nYou are compatible with: {', '.join(agent_def.frameworks)}"
        else:
            framework_context = ""
        
        return f"{base_instruction}{category_context}{collab_context}{framework_context}"
    
    def _merge_config(self, agent_def: AgentDefinition, 
                     config: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        """Merge agent definition with configuration overrides."""
        base_config = {
            'model': self.default_model,
            'temperature': self.default_temperature,
            'name': agent_def.name,
            'id': agent_def.id
        }
        
        if config:
            base_config.update(config)
        
        return base_config
    
    async def _optimize_agent(self, agent: Any, agent_def: AgentDefinition) -> Any:
        """Apply DSPy optimization to agent."""
        # Placeholder for DSPy optimization
        # This will be implemented when DSPy integration is added
        logger.debug(f"DSPy optimization would be applied to: {agent_def.name}")
        return agent
    
    def _register_agent(self, agent_id: int, agent: Any):
        """Register created agent."""
        self.created_agents[agent_id] = agent
        
        self.creation_history.append({
            'agent_id': agent_id,
            'timestamp': datetime.now(),
            'agent_type': type(agent).__name__
        })
        
        # Keep history limited
        if len(self.creation_history) > 100:
            self.creation_history = self.creation_history[-100:]
    
    def get_agent(self, agent_id: int) -> Optional[Any]:
        """Get created agent by ID."""
        return self.created_agents.get(agent_id)
    
    def get_all_agents(self) -> Dict[int, Any]:
        """Get all created agents."""
        return self.created_agents.copy()
    
    def enable_dspy_optimization(self, optimizer: Any):
        """Enable DSPy optimization."""
        self.dspy_enabled = True
        self.dspy_optimizer = optimizer
        logger.info("DSPy optimization enabled")
    
    def get_creation_stats(self) -> Dict[str, Any]:
        """Get agent creation statistics."""
        total_created = len(self.created_agents)
        
        agent_types = {}
        for agent_id, agent in self.created_agents.items():
            agent_type = type(agent).__name__
            agent_types[agent_type] = agent_types.get(agent_type, 0) + 1
        
        return {
            'total_agents': total_created,
            'agent_types': agent_types,
            'creation_history_length': len(self.creation_history)
        }