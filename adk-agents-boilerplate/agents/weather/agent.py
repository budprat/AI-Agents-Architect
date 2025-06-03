#!/usr/bin/env python3
"""
ADK-compatible Weather Agent

This file exposes the weather agent as 'root_agent' for Google ADK's api_server.
Usage: adk api_server agents/
"""

import os
import sys
from pathlib import Path

# Add parent directories to path
sys.path.append(str(Path(__file__).parent.parent.parent))

from agents.adk_adapter import ADKAdapter
from agents.weather.weather_agent import WeatherAgent

# Create the ADK-compatible root_agent
root_agent = ADKAdapter.create_hybrid_agent(
    WeatherAgent,
    model=os.getenv("GOOGLE_MODEL", "gemini-1.5-flash"),
    api_key=os.getenv("GOOGLE_API_KEY"),
    enable_session=True,
    enable_artifacts=True
)

# Optional: Add metadata for better discovery
__agent_metadata__ = {
    "name": "weather",
    "description": "Weather information agent providing current conditions and forecasts",
    "version": "1.0.0",
    "capabilities": [
        "current_weather",
        "weather_forecast",
        "temperature_info",
        "weather_alerts",
        "location_weather"
    ],
    "examples": [
        "What's the weather in New York?",
        "Will it rain tomorrow in London?",
        "Current temperature in Tokyo"
    ],
    "requires_api_key": True,
    "api_key_env": "OPENWEATHERMAP_API_KEY"
}