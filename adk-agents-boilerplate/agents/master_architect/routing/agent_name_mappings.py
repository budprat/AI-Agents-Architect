"""Agent name mappings for backward compatibility.

This module provides mappings between simple names and the formal 24 Universal Agent names.
"""

from typing import Dict, Optional
from .agent_definitions_v2 import UNIVERSAL_24_AGENTS, AgentDefinition

# Simple name to formal name mappings
AGENT_NAME_ALIASES: Dict[str, str] = {
    # Original simple names -> Formal agent names (based on actual 24 agents)
    "calculator": "Goal Planner Agent",
    "weather": "Interaction Manager Agent",  # Changed from Natural Language Interface
    "translator": "Task Executor Agent",  # Changed from Multi-Tool Agent
    "data_analyst": "Data Retrieval Specialist Agent",  # Changed from Knowledge Discovery
    "research_assistant": "Reasoning Engine Agent",  # Changed from Information Discovery
    "code_tutor": "Abstraction & Simplification Agent",
    "router": "Multi-Agent Collaboration Router",  # Changed from Decision Router
    "coordinator": "Workflow Orchestration Agent",  # Changed from Team Coordination
    "vision_analyst": "Observability & Monitoring Agent",  # Changed from Multi-Modal
    "realtime_assistant": "Real-Time Responsiveness Agent",  # Changed from Stream Processing
    "market_analyst": "Performance Optimization Agent",  # Changed from Temporal Analysis
    "customer": "User Profiling & Personalization Agent",  # Changed from User Experience
    "mcp_orchestrator": "Workflow Orchestration Agent",  # Changed from API & Protocol
    "web_research": "Data Retrieval Specialist Agent",  # Changed from Information Discovery
    
    # Additional common aliases
    "planner": "Goal Planner Agent",
    "reasoner": "Reasoning Engine Agent",
    "memory": "Memory & Recall Agent",
    "evaluator": "Critical Evaluation Agent",
    "learner": "Adaptive Learning Agent",
    "debugger": "Debugging & Diagnostics Agent",
    "simplifier": "Abstraction & Simplification Agent",
    "executor": "Task Executor Agent",
    "monitor": "Observability & Monitoring Agent",
    "security": "Security & Compliance Agent",
    "interface": "Interaction Manager Agent",
    "reporter": "Report Generation Agent",
    "workflow": "Workflow Orchestration Agent",
    "data": "Data Retrieval Specialist Agent",
    "decision": "Decision Support Agent",
    "qa": "Quality Assurance Agent",
    "user": "User Profiling & Personalization Agent",
    "scheduler": "Scheduler & Habit Formation Agent",
    "safety": "AI Safety Enforcer Agent",
    "creative": "Ideation & Creative Thinking Agent",
    "performance": "Performance Optimization Agent",
    "realtime": "Real-Time Responsiveness Agent",
    "feedback": "Feedback Loop Manager Agent",
    "collaboration": "Multi-Agent Collaboration Router"
}

# Reverse mapping for formal to simple names
FORMAL_TO_SIMPLE: Dict[str, str] = {v: k for k, v in AGENT_NAME_ALIASES.items()}


def get_agent_by_name(name: str) -> Optional[AgentDefinition]:
    """Get agent definition by name (simple or formal).
    
    Args:
        name: Agent name (case insensitive, can be simple or formal)
        
    Returns:
        AgentDefinition or None if not found
    """
    name_lower = name.lower().strip()
    
    # First try direct match with formal names
    for agent_def in UNIVERSAL_24_AGENTS.values():
        if agent_def.name.lower() == name_lower:
            return agent_def
    
    # Then try alias lookup
    for alias, formal_name in AGENT_NAME_ALIASES.items():
        if alias.lower() == name_lower:
            # Find agent with formal name
            for agent_def in UNIVERSAL_24_AGENTS.values():
                if agent_def.name == formal_name:
                    return agent_def
    
    # Try partial matches on agent names
    for agent_def in UNIVERSAL_24_AGENTS.values():
        if name_lower in agent_def.name.lower():
            return agent_def
    
    # Try keyword search
    for agent_def in UNIVERSAL_24_AGENTS.values():
        if any(name_lower in keyword.lower() for keyword in agent_def.keywords):
            return agent_def
    
    return None


def get_simple_name(formal_name: str) -> str:
    """Get simple name for a formal agent name.
    
    Args:
        formal_name: Formal agent name
        
    Returns:
        Simple name or original if no mapping exists
    """
    return FORMAL_TO_SIMPLE.get(formal_name, formal_name.lower().replace(" agent", "").replace(" ", "_"))


def list_agent_aliases() -> Dict[str, str]:
    """List all agent name aliases."""
    return AGENT_NAME_ALIASES.copy()


# Export functions
__all__ = [
    'AGENT_NAME_ALIASES',
    'get_agent_by_name',
    'get_simple_name',
    'list_agent_aliases'
]