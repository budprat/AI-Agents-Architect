#!/usr/bin/env python3
"""
ADK-compatible Router Agent

This file exposes the router agent as 'root_agent' for Google ADK's api_server.
Uses hybrid approach to preserve advanced functionality while maintaining ADK compatibility.
Usage: adk api_server agents/
"""

import os
import sys
from pathlib import Path
from typing import Dict, Any, List
from google.adk.agents import Agent
from google.adk.models.lite_llm import LiteLlm
from dotenv import load_dotenv

# Add parent directories to path
sys.path.append(str(Path(__file__).parent.parent.parent))

# Load environment variables
load_dotenv()

def _create_routing_tool(advanced_agent):
    """Create intelligent routing tool"""
    async def route_task(task: str, complexity: str = "auto") -> str:
        """Route tasks to appropriate agents based on complexity analysis"""
        try:
            result = await advanced_agent._run_agent(f"Route task: {task} (complexity: {complexity})", {}, "route_session")
            return result.get("message", "Task routing completed")
        except Exception as e:
            return f"Error during routing: {str(e)}"
    
    return route_task

def _create_analysis_tool(advanced_agent):
    """Create complexity analysis tool"""
    async def analyze_complexity(task: str) -> str:
        """Analyze task complexity and suggest optimal execution strategy"""
        try:
            result = await advanced_agent._run_agent(f"Analyze complexity of: {task}", {}, "analyze_session")
            return result.get("message", "Complexity analysis completed")
        except Exception as e:
            return f"Error during analysis: {str(e)}"
    
    return analyze_complexity

def create_router_agent():
    """Create a router agent compatible with ADK with full functionality"""
    
    # Import the full-featured router agent
    try:
        from .router_agent import RouterAgent
    except ImportError:
        from agents.router.router_agent import RouterAgent
        
        # Create instance of our advanced agent
        advanced_agent = RouterAgent()
        
        # Define a LiteLlm instance for ADK compatibility
        llm = LiteLlm(model="gemini/gemini-2.5-flash-preview-05-20", api_key=os.environ.get("GOOGLE_API_KEY"))

        # Create ADK Agent but with tools from our advanced agent
        router_agent = Agent(
            name="router",
            description="Intelligent routing agent with complexity analysis and parallel execution",
            model=llm,
            instruction=advanced_agent.get_default_instruction(),
            tools=[
                _create_routing_tool(advanced_agent),
                _create_analysis_tool(advanced_agent)
            ]
        )
        
        # Store reference to advanced agent for tool access
        router_agent._advanced_agent = advanced_agent
        
        return router_agent
        
    except Exception as e:
        print(f"Error creating advanced router agent, falling back to basic: {e}")
        
        # Fallback to basic agent if advanced fails
        llm = LiteLlm(model="gemini/gemini-2.5-flash-preview-05-20", api_key=os.environ.get("GOOGLE_API_KEY"))
        
        return Agent(
            name="router",
            description="Basic router agent",
            model=llm,
            instruction="You are an intelligent router. Help analyze task complexity and route requests to appropriate agents."
        )

# Expose root_agent for ADK
root_agent = create_router_agent()