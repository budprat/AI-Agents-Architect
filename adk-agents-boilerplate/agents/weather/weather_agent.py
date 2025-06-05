import sys
from pathlib import Path

# Add project root to path for imports
project_root = Path(__file__).parent.parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from typing import List, Dict, Any, Optional
import os
import httpx
import json
from datetime import datetime
from agents.base_agent import BaseAgent
from agents.agent_factory import AgentFactory


async def get_weather(city: str, country_code: Optional[str] = None) -> Dict[str, Any]:
    """
    Get current weather for a city.
    
    Args:
        city: Name of the city
        country_code: Optional 2-letter country code (e.g., 'US', 'UK')
        
    Returns:
        Dictionary containing weather information
    """
    api_key = os.getenv("OPENWEATHERMAP_API_KEY")
    
    # If no API key, return error message
    if not api_key:
        import logging
        logger = logging.getLogger(__name__)
        logger.error("Weather API: Functionality Not Supported - OPENWEATHERMAP_API_KEY environment variable not set")
        
        return {
            "error": "Weather functionality not supported - API key required",
            "message": "Weather data retrieval requires a valid OpenWeatherMap API key. Please set the OPENWEATHERMAP_API_KEY environment variable.",
            "city": city,
            "country": country_code or "Unknown",
            "timestamp": datetime.utcnow().isoformat(),
            "status": "functionality_not_supported"
        }
    
    # Build location query
    location = city
    if country_code:
        location = f"{city},{country_code}"
    
    url = "https://api.openweathermap.org/data/2.5/weather"
    params = {
        "q": location,
        "appid": api_key,
        "units": "metric"
    }
    
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(url, params=params)
            response.raise_for_status()
            data = response.json()
            
            return {
                "city": data["name"],
                "country": data["sys"]["country"],
                "temperature": data["main"]["temp"],
                "feels_like": data["main"]["feels_like"],
                "description": data["weather"][0]["description"],
                "humidity": data["main"]["humidity"],
                "wind_speed": data["wind"]["speed"],
                "timestamp": datetime.utcnow().isoformat()
            }
        except Exception as e:
            return {
                "error": f"Failed to fetch weather: {str(e)}",
                "city": city,
                "timestamp": datetime.utcnow().isoformat()
            }


async def get_forecast(city: str, days: int = 5) -> List[Dict[str, Any]]:
    """
    Get weather forecast for a city.
    
    Args:
        city: Name of the city
        days: Number of days to forecast (1-5)
        
    Returns:
        List of forecast data
    """
    api_key = os.getenv("OPENWEATHERMAP_API_KEY")
    
    # If no API key, return error message
    if not api_key:
        import logging
        logger = logging.getLogger(__name__)
        logger.error("Weather Forecast API: Functionality Not Supported - OPENWEATHERMAP_API_KEY environment variable not set")
        
        return [{
            "error": "Weather forecast functionality not supported - API key required",
            "message": "Weather forecast requires a valid OpenWeatherMap API key. Please set the OPENWEATHERMAP_API_KEY environment variable.",
            "city": city,
            "requested_days": days,
            "timestamp": datetime.utcnow().isoformat(),
            "status": "functionality_not_supported"
        }]
    
    # Real implementation would call forecast API
    logger = logging.getLogger(__name__)
    logger.error("Weather Forecast API: Functionality Not Supported - Forecast API implementation not available")
    return [{
        "error": "Weather forecast functionality not implemented",
        "message": "The forecast API endpoint is not yet implemented. Only current weather is available.",
        "city": city,
        "status": "not_implemented"
    }]


# Synchronous wrapper functions for ADK compatibility
def get_weather_sync(city: str, country_code: Optional[str] = None) -> Dict[str, Any]:
    """
    Synchronous wrapper for get_weather function.
    """
    import asyncio
    
    # Get or create event loop
    try:
        loop = asyncio.get_event_loop()
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
    
    # Run the async function
    if loop.is_running():
        # If loop is already running, return error
        import logging
        logger = logging.getLogger(__name__)
        logger.error("Weather API Sync: Functionality Not Supported - Cannot run async function in already running event loop")
        
        return {
            "error": "Weather functionality not supported in sync mode with running event loop",
            "message": "Unable to fetch weather data when event loop is already running. Use async version or ensure no event loop is running.",
            "city": city,
            "country": country_code or "Unknown",
            "timestamp": datetime.utcnow().isoformat(),
            "status": "functionality_not_supported"
        }
    else:
        return loop.run_until_complete(get_weather(city, country_code))


def get_forecast_sync(city: str, days: int = 5) -> List[Dict[str, Any]]:
    """
    Synchronous wrapper for get_forecast function.
    """
    import asyncio
    
    # Get or create event loop
    try:
        loop = asyncio.get_event_loop()
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
    
    # Run the async function
    if loop.is_running():
        # If loop is already running, return error
        import logging
        logger = logging.getLogger(__name__)
        logger.error("Weather Forecast API Sync: Functionality Not Supported - Cannot run async function in already running event loop")
        
        return [{
            "error": "Weather forecast functionality not supported in sync mode with running event loop",
            "message": "Unable to fetch forecast data when event loop is already running. Use async version or ensure no event loop is running.",
            "city": city,
            "requested_days": days,
            "timestamp": datetime.utcnow().isoformat(),
            "status": "functionality_not_supported"
        }]
    else:
        return loop.run_until_complete(get_forecast(city, days))


class WeatherAgent(BaseAgent):
    def __init__(self, **kwargs):
        super().__init__(
            name="weather",
            description="A weather information agent that provides current weather and forecasts",
            tools=[get_weather, get_forecast],
            **kwargs
        )

    def get_default_instruction(self) -> str:
        return """You are a helpful weather assistant. You can:
1. Get current weather for any city
2. Provide weather forecasts
3. Give weather-related advice

When answering weather queries:
- Use the get_weather tool for current conditions
- Use the get_forecast tool for future weather
- Provide temperature in both Celsius and Fahrenheit
- Include relevant details like humidity, wind speed
- Give helpful context (e.g., "dress warmly", "bring an umbrella")
- Handle errors gracefully with helpful suggestions"""

    def get_capabilities(self) -> List[str]:
        return [
            "current_weather",
            "weather_forecast",
            "temperature_conversion",
            "weather_advice",
            "location_search"
        ]

    async def _run_agent(self, message: str, context: Dict[str, Any], session_id: str) -> Dict[str, Any]:
        # Get user's preferred units from context
        preferred_units = context.get("preferred_units", "metric")
        
        # Get location history
        location_history = context.get("location_history", [])
        
        # Run the base agent
        result = await super()._run_agent(message, context, session_id)
        
        # Update context if a location was queried
        if "data" in result and "city" in result.get("data", {}):
            city = result["data"]["city"]
            if city not in location_history:
                location_history.append(city)
                location_history = location_history[-5:]  # Keep last 5 locations
                
                result["context_update"] = {
                    "location_history": location_history,
                    "last_location": city
                }
        
        return result


# Register the agent
AgentFactory.register("weather", WeatherAgent)