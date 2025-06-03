#!/usr/bin/env python3
"""
ADK-compatible Coordinator Agent

This file exposes the coordinator agent as 'root_agent' for Google ADK's api_server.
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

def _create_coordination_tool(advanced_agent):
    """Create multi-agent coordination tool"""
    async def coordinate_agents(task: str, agents_needed: str = "auto") -> str:
        """Coordinate multiple agents to complete complex tasks"""
        try:
            result = await advanced_agent._run_agent(f"Coordinate task: {task} with agents: {agents_needed}", {}, "coord_session")
            return result.get("message", "Task coordination completed")
        except Exception as e:
            return f"Error during coordination: {str(e)}"
    
    return coordinate_agents

def _create_orchestration_tool(advanced_agent):
    """Create task orchestration tool"""
    async def orchestrate_workflow(workflow: str, parallel: bool = True) -> str:
        """Orchestrate complex workflows across multiple agents"""
        try:
            result = await advanced_agent._run_agent(f"Orchestrate workflow: {workflow} (parallel: {parallel})", {}, "orchestrate_session")
            return result.get("message", "Workflow orchestration completed")
        except Exception as e:
            return f"Error during orchestration: {str(e)}"
    
    return orchestrate_workflow

def create_coordinator_agent():
    """Create a coordinator agent compatible with ADK with full functionality"""
    
    # Import the full-featured coordinator agent
    try:
        from .coordinator_agent import CoordinatorAgent
    except ImportError:
        from agents.coordinator.coordinator_agent import CoordinatorAgent
        
        # Create instance of our advanced agent
        advanced_agent = CoordinatorAgent()
        
        # Define a LiteLlm instance for ADK compatibility
        llm = LiteLlm(model="gemini/gemini-1.5-flash-latest", api_key=os.environ.get("GOOGLE_API_KEY"))

        # Create ADK Agent but with tools from our advanced agent
        coordinator_agent = Agent(
            name="coordinator",
            description="Multi-agent coordinator for complex task orchestration",
            model=llm,
            instruction=advanced_agent.get_default_instruction(),
            tools=[
                _create_coordination_tool(advanced_agent),
                _create_orchestration_tool(advanced_agent)
            ]
        )
        
        # Store reference to advanced agent for tool access
        coordinator_agent._advanced_agent = advanced_agent
        
        return coordinator_agent
        
    except Exception as e:
        print(f"Error creating advanced coordinator agent, falling back to basic: {e}")
        
        # Fallback to basic agent if advanced fails
        llm = LiteLlm(model="gemini/gemini-1.5-flash-latest", api_key=os.environ.get("GOOGLE_API_KEY"))
        
        return Agent(
            name="coordinator",
            description="Basic coordinator agent",
            model=llm,
            instruction="You are a multi-agent coordinator. Help orchestrate complex tasks across multiple specialized agents."
        )

# Expose root_agent for ADK
root_agent = create_coordinator_agent()