#!/usr/bin/env python3
"""
ADK-compatible Coordinator Agent

This file exposes the coordinator agent as 'root_agent' for Google ADK's api_server.
Usage: adk api_server agents/
"""

import os
import sys
from pathlib import Path

# Add parent directories to path
sys.path.append(str(Path(__file__).parent.parent.parent))

from agents.adk_adapter import ADKAdapter
from agents.coordinator.coordinator_agent import CoordinatorAgent

# Create the ADK-compatible root_agent
root_agent = ADKAdapter.create_hybrid_agent(
    CoordinatorAgent,
    model=os.getenv("GOOGLE_MODEL", "gemini-1.5-flash"),
    api_key=os.getenv("GOOGLE_API_KEY"),
    enable_session=True,
    enable_artifacts=True
)

# Optional: Add metadata for better discovery
__agent_metadata__ = {
    "name": "coordinator",
    "description": "Multi-agent coordinator for complex task orchestration",
    "version": "1.0.0",
    "capabilities": [
        "multi_agent_coordination",
        "task_decomposition",
        "parallel_execution",
        "result_aggregation",
        "workflow_management"
    ],
    "coordinated_agents": [
        "calculator",
        "weather",
        "translator"
    ],
    "examples": [
        "What's 25% of 180 and the weather in Paris?",
        "Translate 'Hello' to Spanish and calculate 2+2",
        "Get weather for London and translate the result to French"
    ],
    "note": "Consider using Router agent for more advanced routing capabilities"
}