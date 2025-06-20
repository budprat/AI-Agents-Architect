"""ADK Agent Factory V2 - Simplified and aligned with Google ADK patterns.

This module creates ADK agents directly using native constructors.
"""

import logging
from typing import List, Dict, Any, Optional, Union

from .adk_imports import (
    Agent, SequentialAgent, ParallelAgent, LoopAgent,
    ADK_AVAILABLE, check_adk_availability
)
from .model_constants import DEFAULT_MODEL, get_model_for_complexity
from .model_configuration import get_model_for_agent, optimize_model_selection
from .tool_functions import get_tool_function, TOOL_FUNCTIONS
from .tool_mappings import get_tool_by_name
from ..routing.agent_definitions_v2 import (
    AgentDefinition, UNIVERSAL_24_AGENTS, get_agent_by_id
)
from ..routing.agent_name_mappings import get_agent_by_name as get_agent_by_name_mapping

logger = logging.getLogger(__name__)


class ADKAgentFactory:
    """Factory for creating ADK agents from definitions."""
    
    def __init__(self):
        """Initialize the factory."""
        self.tool_registry = TOOL_FUNCTIONS
        self._agent_cache = {}
        logger.info(f"ADKAgentFactory initialized. ADK Available: {ADK_AVAILABLE}")
    
    async def create_agent(self, agent_def: Union[AgentDefinition, int]) -> Agent:
        """Create an ADK agent from definition.
        
        Args:
            agent_def: AgentDefinition object or agent ID
            
        Returns:
            ADK Agent instance
        """
        # Handle agent ID input
        if isinstance(agent_def, int):
            agent_def = get_agent_by_id(agent_def)
            if not agent_def:
                raise ValueError(f"Agent with ID {agent_def} not found")
        
        # Check cache
        cache_key = f"{agent_def.id}_{agent_def.name}"
        if cache_key in self._agent_cache:
            logger.debug(f"Returning cached agent: {agent_def.name}")
            return self._agent_cache[cache_key]
        
        # Get tool functions (supports aliases)
        tools = []
        for tool_name in agent_def.tools:
            # Try the enhanced tool lookup with alias support
            tool_func = get_tool_by_name(tool_name)
            if tool_func:
                tools.append(tool_func)
            else:
                logger.warning(f"Tool '{tool_name}' not found for agent {agent_def.name}")
        
        # Handle sub-agents for orchestration types
        sub_agents = []
        if agent_def.sub_agents:
            # Temporarily disable cache for sub-agents to avoid parent conflicts
            original_cache = self._agent_cache.copy()
            self._agent_cache.clear()
            
            for sub_id in agent_def.sub_agents:
                sub_agent_def = get_agent_by_id(sub_id)
                if sub_agent_def:
                    sub_agent = await self.create_agent(sub_agent_def)
                    sub_agents.append(sub_agent)
                else:
                    logger.warning(f"Sub-agent with ID {sub_id} not found")
            
            # Restore cache
            self._agent_cache = original_cache
        
        # Create appropriate agent type
        # ADK requires agent names to be valid identifiers (letters, digits, underscores only)
        agent_name = agent_def.name.lower().replace(" ", "_")
        # Replace any non-alphanumeric characters with underscores
        import re
        agent_name = re.sub(r'[^a-zA-Z0-9_]', '_', agent_name)
        # Ensure it starts with a letter or underscore
        if agent_name and agent_name[0].isdigit():
            agent_name = "_" + agent_name
        
        if agent_def.agent_type == "Agent":
            # Standard LLM agent
            # Select optimal model for this agent
            if agent_def.model:
                # Use explicitly specified model
                model = agent_def.model
            else:
                # Use intelligent model selection
                model = get_model_for_agent(
                    agent_name=agent_def.name,
                    agent_category=agent_def.category if isinstance(agent_def.category, str) else agent_def.category.value,
                    task_complexity=agent_def.complexity_weight
                )
            
            # Create agent with proper ADK constructor pattern
            agent = Agent(
                name=agent_name,
                model=model,
                instruction=agent_def.instruction,
                description=agent_def.description,
                tools=tools,
                sub_agents=sub_agents if sub_agents else [],  # ADK expects list, not None
            )
            
            # Note: output_key may not be a standard ADK parameter
            if agent_def.output_key and hasattr(agent, 'output_key'):
                agent.output_key = agent_def.output_key
            
        elif agent_def.agent_type == "SequentialAgent":
            # Sequential execution agent
            if not sub_agents:
                # If no sub-agents, create as regular agent with tools
                # Select optimal model
                model = agent_def.model or get_model_for_agent(
                    agent_name=agent_def.name,
                    agent_category=agent_def.category if isinstance(agent_def.category, str) else agent_def.category.value,
                    task_complexity=agent_def.complexity_weight
                )
                agent = Agent(
                    name=agent_name,
                    model=model,
                    instruction=agent_def.instruction,
                    description=agent_def.description,
                    tools=tools,
                    output_key=agent_def.output_key
                )
            else:
                agent = SequentialAgent(
                    name=agent_name,
                    sub_agents=sub_agents,
                    description=agent_def.description
                )
                
        elif agent_def.agent_type == "ParallelAgent":
            # Parallel execution agent
            if not sub_agents:
                logger.warning(f"ParallelAgent {agent_def.name} has no sub-agents, creating as regular Agent")
                # Select optimal model
                model = agent_def.model or get_model_for_agent(
                    agent_name=agent_def.name,
                    agent_category=agent_def.category if isinstance(agent_def.category, str) else agent_def.category.value,
                    task_complexity=agent_def.complexity_weight
                )
                agent = Agent(
                    name=agent_name,
                    model=model,
                    instruction=agent_def.instruction,
                    description=agent_def.description,
                    tools=tools,
                    output_key=agent_def.output_key
                )
            else:
                agent = ParallelAgent(
                    name=agent_name,
                    sub_agents=sub_agents,
                    description=agent_def.description
                )
                
        elif agent_def.agent_type == "LoopAgent":
            # Loop execution agent
            if not sub_agents:
                logger.warning(f"LoopAgent {agent_def.name} has no sub-agents, creating as regular Agent")
                # Select optimal model
                model = agent_def.model or get_model_for_agent(
                    agent_name=agent_def.name,
                    agent_category=agent_def.category if isinstance(agent_def.category, str) else agent_def.category.value,
                    task_complexity=agent_def.complexity_weight
                )
                agent = Agent(
                    name=agent_name,
                    model=model,
                    instruction=agent_def.instruction,
                    description=agent_def.description,
                    tools=tools,
                    output_key=agent_def.output_key
                )
            else:
                agent = LoopAgent(
                    name=agent_name,
                    sub_agents=sub_agents,
                    max_iterations=3,  # Default max iterations
                    description=agent_def.description
                )
        else:
            raise ValueError(f"Unknown agent type: {agent_def.agent_type}")
        
        # Cache the agent
        self._agent_cache[cache_key] = agent
        logger.info(f"Created {agent_def.agent_type}: {agent_def.name}")
        
        return agent
    
    async def create_agents_batch(self, agent_ids: List[int]) -> List[Agent]:
        """Create multiple agents in batch.
        
        Args:
            agent_ids: List of agent IDs to create
            
        Returns:
            List of ADK Agent instances
        """
        agents = []
        for agent_id in agent_ids:
            try:
                agent = await self.create_agent(agent_id)
                agents.append(agent)
            except Exception as e:
                logger.error(f"Failed to create agent {agent_id}: {e}")
        
        return agents
    
    def get_agent_for_task(self, task_description: str, 
                          complexity: Optional[float] = None) -> Optional[AgentDefinition]:
        """Select best agent for a task based on description and complexity.
        
        Args:
            task_description: Description of the task
            complexity: Optional complexity score (0-1)
            
        Returns:
            Best matching AgentDefinition or None
        """
        task_lower = task_description.lower()
        best_match = None
        best_score = 0
        
        for agent_def in UNIVERSAL_24_AGENTS.values():
            score = 0
            
            # Check keyword matches
            for keyword in agent_def.keywords:
                if keyword in task_lower:
                    score += 2
            
            # Check description relevance
            if any(word in agent_def.description.lower() for word in task_lower.split()):
                score += 1
            
            # Factor in complexity if provided
            if complexity is not None:
                complexity_diff = abs(agent_def.complexity_weight - complexity)
                score -= complexity_diff  # Penalize large differences
            
            if score > best_score:
                best_score = score
                best_match = agent_def
        
        if best_match:
            logger.info(f"Selected agent '{best_match.name}' for task with score {best_score}")
        
        return best_match
    
    def clear_cache(self):
        """Clear the agent cache."""
        self._agent_cache.clear()
        logger.info("Agent cache cleared")
    
    def get_cached_agents(self) -> List[str]:
        """Get list of cached agent names."""
        return list(self._agent_cache.keys())


# Convenience functions
async def create_agent_by_name(name: str) -> Optional[Agent]:
    """Create an agent by name (supports both simple and formal names).
    
    Args:
        name: Agent name (case insensitive, can be simple or formal)
        
    Returns:
        ADK Agent instance or None
    """
    # Use the mapping function to find agent by name
    agent_def = get_agent_by_name_mapping(name)
    
    if agent_def:
        factory = ADKAgentFactory()
        return await factory.create_agent(agent_def)
    
    logger.warning(f"No agent found with name: {name}")
    return None


async def create_agent_team(category: str) -> List[Agent]:
    """Create a team of agents from a specific category.
    
    Args:
        category: Agent category name
        
    Returns:
        List of ADK Agent instances
    """
    from ..routing.agent_definitions_v2 import get_agents_by_category, AgentCategory
    
    try:
        category_enum = AgentCategory(category.lower())
        agents_in_category = get_agents_by_category(category_enum)
        
        factory = ADKAgentFactory()
        agents = []
        
        for agent_def in agents_in_category:
            agent = await factory.create_agent(agent_def)
            agents.append(agent)
        
        logger.info(f"Created team of {len(agents)} agents in category '{category}'")
        return agents
        
    except ValueError:
        logger.error(f"Invalid category: {category}")
        return []


# Export main classes and functions
__all__ = [
    'ADKAgentFactory',
    'create_agent_by_name',
    'create_agent_team'
]