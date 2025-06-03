#!/usr/bin/env python3
"""
ADK-compatible Router Agent

This file exposes the router agent as 'root_agent' for Google ADK's api_server.
Usage: adk api_server agents/
"""

import os
import sys
from pathlib import Path

# Add parent directories to path
sys.path.append(str(Path(__file__).parent.parent.parent))

from agents.adk_adapter import ADKAdapter
from agents.router.router_agent import RouterAgent

# Create the ADK-compatible root_agent
root_agent = ADKAdapter.create_hybrid_agent(
    RouterAgent,
    model=os.getenv("GOOGLE_MODEL", "gemini-1.5-flash"),
    api_key=os.getenv("GOOGLE_API_KEY"),
    enable_session=True,
    enable_artifacts=True
)

# Optional: Add metadata for better discovery
__agent_metadata__ = {
    "name": "router",
    "description": "Intelligent routing agent with complexity analysis and parallel execution",
    "version": "1.0.0",
    "capabilities": [
        "intelligent_routing",
        "complexity_analysis",
        "parallel_execution",
        "task_decomposition",
        "multi_agent_orchestration",
        "performance_optimization"
    ],
    "routed_agents": [
        "calculator",
        "weather", 
        "translator",
        "data_analysis",
        "web_research",
        "vision"
    ],
    "examples": [
        "Calculate 25% of 180 and get weather for both NYC and London",
        "Analyze sales data [100,120,150] and translate results to Spanish",
        "Search for Python tutorials and summarize the findings"
    ],
    "features": [
        "Task complexity scoring",
        "Parallel agent execution",
        "Result aggregation",
        "Error handling and fallbacks"
    ]
}