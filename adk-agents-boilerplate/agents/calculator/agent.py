#!/usr/bin/env python3
"""
ADK-compatible Calculator Agent

This file exposes the calculator agent as 'root_agent' for Google ADK's api_server.
Also provides ADK API server endpoints (/run, /run_sse) for direct compatibility.
Usage: adk api_server agents/
"""

import os
import sys
from pathlib import Path

# Add parent directories to path
sys.path.append(str(Path(__file__).parent.parent.parent))

from agents.adk_adapter import ADKAdapter
from agents.calculator.calculator_agent import CalculatorAgent
from common.adk_compatibility import add_adk_endpoints
from fastapi import FastAPI

# Create calculator agent instance
calculator_agent = CalculatorAgent()

# Create the ADK-compatible root_agent
root_agent = ADKAdapter.create_hybrid_agent(
    CalculatorAgent,
    model=os.getenv("GOOGLE_MODEL", "gemini-1.5-flash"),
    api_key=os.getenv("GOOGLE_API_KEY"),
    enable_session=True,
    enable_artifacts=True
)

# Create FastAPI app with ADK endpoints for standalone usage
app = FastAPI(
    title="Calculator Agent - ADK Compatible",
    description="Mathematical calculation agent with ADK API server compatibility",
    version="1.0.0"
)

# Add ADK endpoints (/run, /run_sse, session management)
add_adk_endpoints(app, "calculator", calculator_agent)

# Add health check
@app.get("/health")
async def health():
    return {"status": "healthy", "agent": "calculator", "mode": "adk_compatible"}

# Optional: Add metadata for better discovery
__agent_metadata__ = {
    "name": "calculator",
    "description": "Mathematical calculation agent with advanced computational capabilities",
    "version": "1.0.0",
    "capabilities": [
        "arithmetic",
        "algebra", 
        "calculus",
        "trigonometry",
        "statistics"
    ],
    "examples": [
        "Calculate 25% of 180",
        "What is the square root of 144?",
        "Solve x^2 + 5x + 6 = 0"
    ]
}