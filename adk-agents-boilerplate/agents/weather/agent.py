#!/usr/bin/env python3
"""
ADK-compatible Weather Agent

This file exposes the weather agent as 'root_agent' for Google ADK's api_server.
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

def _create_weather_tool(advanced_agent):
    """Create weather query tool from advanced agent"""
    def get_weather(location: str, query_type: str = "current") -> str:
        """Get weather information for a location"""
        try:
            # Import the synchronous get_weather function from weather_agent module
            from agents.weather.weather_agent import get_weather_sync
            result = get_weather_sync(location)
            if "error" in result:
                return f"Error: {result['error']}"
            return f"Weather in {result['city']}: {result['temperature']}°C, {result['description']}, Humidity: {result['humidity']}%, Wind: {result['wind_speed']} m/s"
        except Exception as e:
            return f"Error getting weather: {str(e)}"
    
    return get_weather

def _create_forecast_tool(advanced_agent):
    """Create weather forecast tool"""
    def get_forecast(location: str, days: int = 5) -> str:
        """Get weather forecast for specified days"""
        try:
            # Import the synchronous get_forecast function from weather_agent module
            from agents.weather.weather_agent import get_forecast_sync
            result = get_forecast_sync(location, days)
            if isinstance(result, list) and result:
                forecast_str = f"{days}-day forecast for {location}:\n"
                for day_data in result:
                    forecast_str += f"- {day_data.get('date', 'Day')}: {day_data.get('temperature', 'N/A')}°C, {day_data.get('description', 'N/A')}\n"
                return forecast_str
            return "Forecast data not available"
        except Exception as e:
            return f"Error getting forecast: {str(e)}"
    
    return get_forecast

def create_weather_agent():
    """Create a weather agent compatible with ADK with full functionality"""
    
    # Import the full-featured weather agent
    try:
        # Try relative import first (when loaded by ADK from agents dir)
        try:
            from .weather_agent import WeatherAgent
        except ImportError:
            # Fall back to absolute import (when loaded from project root)
            from agents.weather.weather_agent import WeatherAgent
        
        # Create instance of our advanced agent
        advanced_agent = WeatherAgent()
        
        # Define a LiteLlm instance for ADK compatibility
        llm = LiteLlm(model="gemini/gemini-2.5-flash-preview-05-20", api_key=os.environ.get("GOOGLE_API_KEY"))

        # Create ADK Agent but with tools from our advanced agent
        weather_agent = Agent(
            name="weather",
            description="Weather information agent providing current conditions and forecasts",
            model=llm,
            instruction=advanced_agent.get_default_instruction(),
            tools=[
                _create_weather_tool(advanced_agent),
                _create_forecast_tool(advanced_agent)
            ]
        )
        
        # Store reference to advanced agent for tool access
        weather_agent._advanced_agent = advanced_agent
        
        return weather_agent
        
    except Exception as e:
        print(f"Error creating advanced weather agent, falling back to basic: {e}")
        
        # Fallback to basic agent if advanced fails
        llm = LiteLlm(model="gemini/gemini-2.5-flash-preview-05-20", api_key=os.environ.get("GOOGLE_API_KEY"))
        
        return Agent(
            name="weather",
            description="Basic weather agent",
            model=llm,
            instruction="You are a weather information specialist. Help users get weather conditions, forecasts, and weather-related information."
        )

# Expose root_agent for ADK
root_agent = create_weather_agent()