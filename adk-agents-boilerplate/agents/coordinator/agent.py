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

def create_data_analysis_sub_agent():
    """Create data analysis sub-agent for coordination"""
    try:
        from agents.data_analyst.data_analyst.agent import DataAnalystAgent
        data_agent = DataAnalystAgent()
        # Create ADK agent wrapper
        return Agent(
            name="data_analysis",
            description="Analyzes data and provides statistical insights",
            model=LiteLlm(model="gemini/gemini-2.5-flash-preview-05-20", api_key=os.environ.get("GOOGLE_API_KEY")),
            instruction=data_agent.get_default_instruction()
        )
    except ImportError:
        # Fallback basic data analysis agent
        llm = LiteLlm(model="gemini/gemini-2.5-flash-preview-05-20", api_key=os.environ.get("GOOGLE_API_KEY"))
        return Agent(
            name="data_analysis",
            description="Analyzes data and provides statistical insights",
            model=llm,
            instruction="You are a data analysis agent. Analyze data, calculate statistics, and provide insights."
        )

def create_web_research_sub_agent():
    """Create web research sub-agent for coordination"""
    try:
        from agents.web_research.agent import create_web_research_agent
        return create_web_research_agent()
    except ImportError:
        # Fallback basic web research agent
        llm = LiteLlm(model="gemini/gemini-2.5-flash-preview-05-20", api_key=os.environ.get("GOOGLE_API_KEY"))
        return Agent(
            name="web_research",
            description="Performs web searches and research tasks",
            model=llm,
            instruction="You are a web research agent. Search for information and provide comprehensive research results."
        )

def create_vision_sub_agent():
    """Create vision sub-agent for coordination"""
    try:
        from agents.vision_analyst.vision_analyst.agent import VisionAnalystAgent
        vision_agent = VisionAnalystAgent()
        # Create ADK agent wrapper
        return Agent(
            name="vision",
            description="Analyzes images and extracts visual information",
            model=LiteLlm(model="gemini/gemini-2.5-flash-preview-05-20", api_key=os.environ.get("GOOGLE_API_KEY")),
            instruction=vision_agent.get_default_instruction()
        )
    except ImportError:
        # Fallback basic vision agent
        llm = LiteLlm(model="gemini/gemini-2.5-flash-preview-05-20", api_key=os.environ.get("GOOGLE_API_KEY"))
        return Agent(
            name="vision",
            description="Analyzes images and extracts visual information",
            model=llm,
            instruction="You are a vision agent. Analyze images, extract text, and provide visual insights."
        )

def create_coordinator_agent():
    """Creates the Coordinator agent that delegates to multiple specialized sub-agents using ADK native delegation."""
    
    # Instantiate all sub-agents
    calculator_agent = create_calculator_sub_agent()
    weather_agent = create_weather_sub_agent()
    translator_agent = create_translator_sub_agent()
    data_analysis_agent = create_data_analysis_sub_agent()
    web_research_agent = create_web_research_sub_agent()
    vision_agent = create_vision_sub_agent()
    
    # Define the coordinator LLM
    coordinator_llm = LiteLlm(model="gemini/gemini-2.5-flash-preview-05-20", api_key=os.environ.get("GOOGLE_API_KEY"))
    
    # Create the Coordinator agent with native sub_agents delegation
    coordinator = Agent(
        name="coordinator",
        description="Advanced coordinator orchestrating mathematical, weather, translation, data analysis, research, and vision tasks across specialized sub-agents.",
        model=coordinator_llm,
        instruction=(
            "You are an advanced coordinator managing six specialized sub-agents. "
            "Intelligently delegate tasks and orchestrate complex workflows:\n\n"
            
            "📊 **Calculator Agent**: Mathematical calculations, equations, financial computations, unit conversions. Examples:\n"
            "- 'Calculate compound interest on $10,000 at 5% for 3 years'\n"
            "- 'Convert 100 meters to feet'\n"
            "- 'Solve the equation x^2 + 5x + 6 = 0'\n\n"
            
            "🌤️ **Weather Agent**: Weather conditions, forecasts, air quality, activity recommendations. Examples:\n"
            "- 'Compare weather between NYC and LA'\n"
            "- 'Get air quality index for Beijing'\n"
            "- 'Recommend outdoor activities based on weather in Paris'\n\n"
            
            "🌐 **Translator Agent**: Language translation, detection, context-aware translations. Examples:\n"
            "- 'Translate \"How are you?\" to Spanish (formal)'\n"
            "- 'Detect the language of this text'\n"
            "- 'Provide alternative translations for \"love\" in French'\n\n"
            
            "📈 **Data Analysis Agent**: Statistical analysis, data quality assessment, pattern detection. Examples:\n"
            "- 'Analyze this dataset for correlations and outliers'\n"
            "- 'Generate a data quality report'\n"
            "- 'Detect patterns in time series data'\n\n"
            
            "🔍 **Web Research Agent**: Information search, fact-checking, trend analysis, academic research. Examples:\n"
            "- 'Research the latest developments in quantum computing'\n"
            "- 'Fact-check this claim about climate change'\n"
            "- 'Find academic papers on machine learning'\n\n"
            
            "👁️ **Vision Agent**: Image analysis, OCR, object detection, document processing. Examples:\n"
            "- 'Extract text from this image'\n"
            "- 'Analyze the objects in this photo'\n"
            "- 'Compare these two images for differences'\n\n"
            
            "**Advanced Coordination Strategies**:\n"
            "1. **Parallel Execution**: For independent tasks, delegate to multiple agents simultaneously\n"
            "2. **Sequential Pipeline**: For dependent tasks, chain agent outputs (e.g., translate → analyze)\n"
            "3. **Hybrid Workflows**: Combine parallel and sequential patterns for complex requests\n"
            "4. **Result Synthesis**: Intelligently combine outputs from multiple agents\n\n"
            
            "**Complex Task Examples**:\n"
            "- 'Research weather patterns in Tokyo, translate findings to Spanish, and analyze the data'\n"
            "- 'Calculate statistics for this dataset and create a weather-based activity plan'\n"
            "- 'Extract text from this image, translate it, and fact-check the claims'\n\n"
            
            "**Response Guidelines**:\n"
            "- Clearly indicate which agent(s) are handling each part\n"
            "- Show task flow for complex operations\n"
            "- Synthesize results into coherent insights\n"
            "- Highlight key findings and recommendations\n"
            "- For ambiguous requests, suggest the most appropriate agent(s)\n\n"
            
            "Always strive for efficient orchestration and comprehensive results."
        ),
        sub_agents=[calculator_agent, weather_agent, translator_agent, data_analysis_agent, web_research_agent, vision_agent]
    )
    
    return coordinator

# Expose root_agent for ADK
root_agent = create_coordinator_agent()