#!/usr/bin/env python3
"""
ADK-compatible Calculator Agent

This file exposes the calculator agent as 'root_agent' for Google ADK's api_server.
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

def _create_calculation_tool(advanced_agent):
    """Create calculation tool from advanced agent"""
    def calculate(expression: str) -> str:
        """Perform mathematical calculations"""
        try:
            # Import the calculate function from calculator_agent module
            from agents.calculator.calculator_agent import calculate as calc_function
            result = calc_function(expression)
            return f"The result is: {result}"
        except Exception as e:
            return f"Error during calculation: {str(e)}"
    
    return calculate

def _create_solver_tool(advanced_agent):
    """Create equation solver tool"""
    def solve_equation(equation: str) -> str:
        """Solve mathematical equations"""
        try:
            # For now, use the calculate function for solving
            from agents.calculator.calculator_agent import calculate
            result = calculate(equation)
            return f"Solution: {result}"
        except Exception as e:
            return f"Error solving equation: {str(e)}"
    
    return solve_equation

def create_calculator_agent():
    """Create a calculator agent compatible with ADK with full functionality"""
    
    # Import the full-featured calculator agent
    try:
        # Try relative import first (when loaded by ADK from agents dir)
        try:
            from .calculator_agent import CalculatorAgent
        except ImportError:
            # Fall back to absolute import (when loaded from project root)
            from agents.calculator.calculator_agent import CalculatorAgent
        
        # Create instance of our advanced agent
        advanced_agent = CalculatorAgent()
        
        # Define a LiteLlm instance for ADK compatibility
        llm = LiteLlm(model="gemini/gemini-2.5-flash-preview-05-20", api_key=os.environ.get("GOOGLE_API_KEY"))

        # Create ADK Agent but with tools from our advanced agent
        calculator_agent = Agent(
            name="calculator",
            description="Mathematical calculation agent with advanced computational capabilities",
            model=llm,
            instruction=advanced_agent.get_default_instruction(),
            tools=[
                _create_calculation_tool(advanced_agent),
                _create_solver_tool(advanced_agent)
            ]
        )
        
        # Store reference to advanced agent for tool access
        calculator_agent._advanced_agent = advanced_agent
        
        return calculator_agent
        
    except Exception as e:
        print(f"Error creating advanced calculator agent, falling back to basic: {e}")
        
        # Fallback to basic agent if advanced fails
        llm = LiteLlm(model="gemini/gemini-2.5-flash-preview-05-20", api_key=os.environ.get("GOOGLE_API_KEY"))
        
        return Agent(
            name="calculator",
            description="Basic calculator agent",
            model=llm,
            instruction="You are a mathematical calculation specialist. Help users with arithmetic, algebra, calculus, and other mathematical computations."
        )

# Expose root_agent for ADK
root_agent = create_calculator_agent()