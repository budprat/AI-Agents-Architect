#!/usr/bin/env python3
"""
ADK-compatible Enhanced Calculator Agent

This file exposes the enhanced calculator agent as 'root_agent' for Google ADK's api_server.
Usage: adk api_server agents/
"""

import os
import sys
from pathlib import Path

# Add parent directories to path
sys.path.append(str(Path(__file__).parent.parent.parent))

from agents.adk_adapter import ADKAdapter
from agents.calculator.enhanced_calculator_agent import EnhancedCalculatorAgent

# Create the ADK-compatible root_agent
root_agent = ADKAdapter.create_hybrid_agent(
    EnhancedCalculatorAgent,
    model=os.getenv("GOOGLE_MODEL", "gemini-1.5-flash"),
    api_key=os.getenv("GOOGLE_API_KEY"),
    enable_session=True,
    enable_artifacts=True
)

# Optional: Add metadata for better discovery
__agent_metadata__ = {
    "name": "enhanced_calculator",
    "description": "Enhanced mathematical calculation agent with advanced features",
    "version": "2.0.0",
    "capabilities": [
        "arithmetic",
        "algebra", 
        "calculus",
        "trigonometry",
        "statistics",
        "advanced_mathematics",
        "equation_solving",
        "graph_plotting",
        "mathematical_modeling"
    ],
    "examples": [
        "Solve complex equations: x^3 + 2x^2 - 5x + 2 = 0",
        "Calculate derivatives and integrals",
        "Perform matrix operations",
        "Statistical analysis and probability calculations"
    ],
    "features": [
        "Advanced mathematical operations",
        "Symbolic computation",
        "Graph generation",
        "Step-by-step solutions",
        "Mathematical proof assistance"
    ]
}