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
from .tool_functions import get_tool_function, TOOL_FUNCTIONS
from ..routing.agent_definitions_v2 import (
    AgentDefinition, UNIVERSAL_24_AGENTS, get_agent_by_id
)

logger = logging.getLogger(__name__)


class ADKAgentFactory:
    """Factory for creating ADK agents from definitions."""
    
    def __init__(self):
        """Initialize the factory."""
        self.tool_registry = TOOL_FUNCTIONS
        self._agent_cache = {}
        logger.info(f"ADKAgentFactory initialized. ADK Available: {ADK_AVAILABLE}")
    
    async def _create_agent_instance(self, agent_def: AgentDefinition) -> Agent:
        """Create an ADK agent instance without caching.
        
        Internal method used for creating sub-agents to avoid parent conflicts.
        
        Args:
            agent_def: Agent definition
            
        Returns:
            ADK Agent instance
        """
        # Get tool functions
        tools = []
        for tool_name in agent_def.tools:
            tool_func = get_tool_function(tool_name)
            if tool_func:
                tools.append(tool_func)
            else:
                logger.warning(f"Tool '{tool_name}' not found for agent {agent_def.name}")
        
        # Clean agent name to be a valid identifier
        agent_name = agent_def.name.lower()
        agent_name = agent_name.replace(" ", "_").replace("&", "and").replace("-", "_")
        agent_name = ''.join(c if c.isalnum() or c == '_' else '' for c in agent_name)
        
        # Create appropriate agent type based on agent_type
        if agent_def.agent_type == "Agent":
            # Standard LLM agent
            return Agent(
                name=agent_name,
                model=agent_def.model or DEFAULT_MODEL,
                instruction=agent_def.instruction,
                description=agent_def.description,
                tools=tools,
                sub_agents=[],  # No sub-agents for basic agents
                output_key=agent_def.output_key
            )
        else:
            # For other types, create as basic agent for now
            return Agent(
                name=agent_name,
                model=agent_def.model or DEFAULT_MODEL,
                instruction=agent_def.instruction,
                description=agent_def.description,
                tools=tools,
                sub_agents=[],
                output_key=agent_def.output_key
            )
    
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
        
        # Get tool functions
        tools = []
        for tool_name in agent_def.tools:
            tool_func = get_tool_function(tool_name)
            if tool_func:
                tools.append(tool_func)
            else:
                logger.warning(f"Tool '{tool_name}' not found for agent {agent_def.name}")
        
        # Handle sub-agents for orchestration types
        sub_agents = []
        if agent_def.sub_agents:
            for sub_id in agent_def.sub_agents:
                sub_agent_def = get_agent_by_id(sub_id)
                if sub_agent_def:
                    # Don't use cache for sub-agents to avoid parent conflicts
                    sub_agent = await self._create_agent_instance(sub_agent_def)
                    sub_agents.append(sub_agent)
                else:
                    logger.warning(f"Sub-agent with ID {sub_id} not found")
        
        # Create appropriate agent type
        # Clean agent name to be a valid identifier
        agent_name = agent_def.name.lower()
        agent_name = agent_name.replace(" ", "_").replace("&", "and").replace("-", "_")
        agent_name = ''.join(c if c.isalnum() or c == '_' else '' for c in agent_name)
        
        if agent_def.agent_type == "Agent":
            # Standard LLM agent
            agent = Agent(
                name=agent_name,
                model=agent_def.model or DEFAULT_MODEL,
                instruction=agent_def.instruction,
                description=agent_def.description,
                tools=tools,
                sub_agents=sub_agents if sub_agents else [],  # Always pass list, not None
                output_key=agent_def.output_key
            )
            
        elif agent_def.agent_type == "SequentialAgent":
            # Sequential execution agent
            if not sub_agents:
                # If no sub-agents, create as regular agent with tools
                agent = Agent(
                    name=agent_name,
                    model=agent_def.model or DEFAULT_MODEL,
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
                agent = Agent(
                    name=agent_name,
                    model=agent_def.model or DEFAULT_MODEL,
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
                agent = Agent(
                    name=agent_name,
                    model=agent_def.model or DEFAULT_MODEL,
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


# Name mapping for common variations
AGENT_NAME_MAPPING = {
    # Short forms without "Agent"
    "goal planner": "Goal Planner Agent",
    "reasoning engine": "Reasoning Engine Agent",
    "memory manager": "Memory & Recall Agent",
    "memory & recall": "Memory & Recall Agent",
    "critical evaluation": "Critical Evaluation Agent",
    "adaptive learning": "Adaptive Learning Agent",
    "debugging": "Debugging & Diagnostics Agent",
    "diagnostics": "Debugging & Diagnostics Agent",
    "abstraction": "Abstraction & Simplification Agent",
    "simplification": "Abstraction & Simplification Agent",
    "task executor": "Task Executor Agent",
    "observability": "Observability & Monitoring Agent",
    "monitoring": "Observability & Monitoring Agent",
    "security": "Security & Compliance Agent",
    "security manager": "Security & Compliance Agent",
    "compliance": "Security & Compliance Agent",
    "interaction manager": "Interaction Manager Agent",
    "report generation": "Report Generation Agent",
    "workflow orchestration": "Workflow Orchestration Agent",
    "data retrieval": "Data Retrieval Specialist Agent",
    "decision support": "Decision Support Agent",
    "quality assurance": "Quality Assurance Agent",
    "user profiling": "User Profiling & Personalization Agent",
    "personalization": "User Profiling & Personalization Agent",
    "scheduler": "Scheduler & Habit Formation Agent",
    "habit formation": "Scheduler & Habit Formation Agent",
    "ai safety": "AI Safety Enforcer Agent",
    "safety enforcer": "AI Safety Enforcer Agent",
    "ideation": "Ideation & Creative Thinking Agent",
    "creative thinking": "Ideation & Creative Thinking Agent",
    "performance optimization": "Performance Optimization Agent",
    "real-time": "Real-Time Responsiveness Agent",
    "responsiveness": "Real-Time Responsiveness Agent",
    "feedback": "Feedback Loop Manager Agent",
    "feedback loop": "Feedback Loop Manager Agent",
    "multi-agent": "Multi-Agent Collaboration Router",
    "collaboration router": "Multi-Agent Collaboration Router",
    # Interface variations
    "natural language interface": "Interaction Manager Agent",
    "nli": "Interaction Manager Agent",
    "knowledge manager": "Data Retrieval Specialist Agent",
    "api manager": "Workflow Orchestration Agent",
}


# Convenience functions
async def create_agent_by_name(name: str) -> Optional[Agent]:
    """Create an agent by name.
    
    Args:
        name: Agent name (case insensitive) - can be full name or common variation
        
    Returns:
        ADK Agent instance or None
    """
    name_lower = name.lower().strip()
    
    # First check if it's a known variation
    if name_lower in AGENT_NAME_MAPPING:
        name_lower = AGENT_NAME_MAPPING[name_lower].lower()
    
    # Then look for exact match
    for agent_def in UNIVERSAL_24_AGENTS.values():
        if agent_def.name.lower() == name_lower:
            factory = ADKAgentFactory()
            return await factory.create_agent(agent_def)
    
    # Try partial match as fallback
    for agent_def in UNIVERSAL_24_AGENTS.values():
        if name_lower in agent_def.name.lower() or agent_def.name.lower() in name_lower:
            factory = ADKAgentFactory()
            logger.info(f"Partial match: '{name}' -> '{agent_def.name}'")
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
    'create_agent_team',
    'AGENT_NAME_MAPPING'
]