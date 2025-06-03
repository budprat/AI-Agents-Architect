#!/usr/bin/env python3
"""
ADK-compatible Coordinator Agent using native sub_agents delegation

This implementation uses ADK's built-in sub_agents feature for automatic delegation
based on instructions, similar to the Reddit Scout coordinator pattern.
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

def create_calculator_sub_agent():
    """Create calculator sub-agent for coordination"""
    try:
        from agents.calculator.agent import create_calculator_agent
        return create_calculator_agent()
    except ImportError:
        # Fallback basic calculator agent
        llm = LiteLlm(model="gemini/gemini-2.5-flash-preview-05-20", api_key=os.environ.get("GOOGLE_API_KEY"))
        return Agent(
            name="calculator",
            description="Performs mathematical calculations and computations",
            model=llm,
            instruction="You are a calculator agent. Perform mathematical calculations accurately and return numerical results."
        )

def create_weather_sub_agent():
    """Create weather sub-agent for coordination"""
    try:
        from agents.weather.agent import create_weather_agent
        return create_weather_agent()
    except ImportError:
        # Fallback basic weather agent
        llm = LiteLlm(model="gemini/gemini-2.5-flash-preview-05-20", api_key=os.environ.get("GOOGLE_API_KEY"))
        return Agent(
            name="weather",
            description="Provides weather information for locations",
            model=llm,
            instruction="You are a weather agent. Provide current weather conditions for requested locations."
        )

def create_translator_sub_agent():
    """Create translator sub-agent for coordination"""
    try:
        from agents.translator.agent import create_translator_agent
        return create_translator_agent()
    except ImportError:
        # Fallback basic translator agent
        llm = LiteLlm(model="gemini/gemini-2.5-flash-preview-05-20", api_key=os.environ.get("GOOGLE_API_KEY"))
        return Agent(
            name="translator",
            description="Translates text between different languages",
            model=llm,
            instruction="You are a translation agent. Translate text accurately between languages as requested."
        )

def create_coordinator_agent():
    """Creates the Coordinator agent that delegates to Calculator, Weather, and Translator sub-agents using ADK native delegation."""
    
    # Instantiate sub-agents
    calculator_agent = create_calculator_sub_agent()
    weather_agent = create_weather_sub_agent()
    translator_agent = create_translator_sub_agent()
    
    # Define the coordinator LLM
    coordinator_llm = LiteLlm(model="gemini/gemini-2.5-flash-preview-05-20", api_key=os.environ.get("GOOGLE_API_KEY"))
    
    # Create the Coordinator agent with native sub_agents delegation
    coordinator = Agent(
        name="coordinator",
        description="Coordinates mathematical calculations, weather information, and translations across specialized sub-agents.",
        model=coordinator_llm,
        instruction=(
            "You manage three specialized sub-agents: Calculator, Weather, and Translator. "
            "Delegate tasks to the appropriate sub-agents based on user requests:\n\n"
            
            "📊 **Calculator Agent**: Delegate any mathematical calculations, computations, percentages, "
            "arithmetic operations, or numerical analysis tasks. Examples:\n"
            "- 'Calculate 25% of 180'\n"
            "- 'What is 15 × 23?'\n"
            "- 'Find the area of a circle with radius 5'\n\n"
            
            "🌤️ **Weather Agent**: Delegate requests for weather information, conditions, forecasts, "
            "or climate data for any location. Examples:\n"
            "- 'Get weather in NYC'\n"
            "- 'What's the weather like in London?'\n"
            "- 'Current conditions in Tokyo'\n\n"
            
            "🌐 **Translator Agent**: Delegate text translation tasks between any languages. Examples:\n"
            "- 'Translate \"hello\" to Spanish'\n"
            "- 'Convert this text to French'\n"
            "- 'What is \"good morning\" in Japanese?'\n\n"
            
            "**Multi-task coordination**: When users request multiple operations (e.g., 'Calculate 25% of 180 and get weather in NYC'), "
            "delegate each task to the appropriate sub-agent sequentially, then synthesize their results into a comprehensive response.\n\n"
            
            "**Response formatting**: Present results clearly with:\n"
            "- 📊 Calculation results with the numerical answer\n"
            "- 🌤️ Weather information with conditions and temperature\n"
            "- 🌐 Translation results with the translated text\n"
            "- Provide a brief summary when multiple tasks are completed\n\n"
            
            "For requests that don't clearly fit these categories, respond directly with helpful information."
        ),
        sub_agents=[calculator_agent, weather_agent, translator_agent]
    )
    
    return coordinator

# Expose root_agent for ADK
root_agent = create_coordinator_agent()