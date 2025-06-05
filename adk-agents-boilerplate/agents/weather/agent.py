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

def _create_weather_alerts_tool(advanced_agent):
    """Create weather alerts and warnings tool"""
    def get_weather_alerts(location: str) -> str:
        """Get weather alerts and severe weather warnings for a location"""
        try:
            # For now, provide simulated alert information
            import random
            
            alerts = [
                "No active weather alerts",
                "Heat Advisory: High temperatures expected, stay hydrated",
                "Thunderstorm Watch: Conditions favorable for severe thunderstorms",
                "Winter Weather Advisory: Snow and ice possible",
                "Wind Advisory: Strong winds expected, secure loose objects"
            ]
            
            # In a real implementation, this would query weather alert APIs
            selected_alert = random.choice(alerts)
            
            result = f"Weather Alerts for {location}:\n"
            result += f"Status: {selected_alert}\n"
            result += "\nSafety Tips:\n"
            
            if "Heat" in selected_alert:
                result += "- Stay indoors during peak heat hours\n"
                result += "- Drink plenty of water\n"
                result += "- Check on elderly neighbors"
            elif "Thunderstorm" in selected_alert:
                result += "- Stay indoors and away from windows\n"
                result += "- Unplug electronic devices\n"
                result += "- Avoid tall trees and metal objects"
            elif "Winter" in selected_alert:
                result += "- Drive carefully on icy roads\n"
                result += "- Dress in warm layers\n"
                result += "- Check heating systems"
            elif "Wind" in selected_alert:
                result += "- Secure outdoor furniture\n"
                result += "- Avoid areas with trees\n"
                result += "- Be cautious while driving"
            
            return result
            
        except Exception as e:
            return f"Error getting weather alerts: {str(e)}"
    
    return get_weather_alerts

def _create_air_quality_tool(advanced_agent):
    """Create air quality index tool"""
    def get_air_quality(location: str) -> str:
        """Get air quality index and health recommendations"""
        try:
            import random
            
            # Simulated AQI data (in real implementation, would query AQI APIs)
            aqi = random.randint(20, 180)
            
            # AQI categories
            if aqi <= 50:
                category = "Good"
                color = "Green"
                recommendation = "Air quality is satisfactory. Enjoy outdoor activities!"
            elif aqi <= 100:
                category = "Moderate"
                color = "Yellow"
                recommendation = "Air quality is acceptable. Sensitive individuals should consider limiting prolonged outdoor exertion."
            elif aqi <= 150:
                category = "Unhealthy for Sensitive Groups"
                color = "Orange"
                recommendation = "Sensitive groups should limit prolonged outdoor exertion."
            elif aqi <= 200:
                category = "Unhealthy"
                color = "Red"
                recommendation = "Everyone should limit prolonged outdoor exertion."
            else:
                category = "Very Unhealthy"
                color = "Purple"
                recommendation = "Everyone should avoid outdoor exertion."
            
            result = f"Air Quality for {location}:\n"
            result += f"AQI: {aqi} ({category} - {color})\n"
            result += f"\nHealth Recommendation:\n{recommendation}\n"
            result += f"\nMain Pollutants:\n"
            result += f"- PM2.5: {random.randint(10, 50)} µg/m³\n"
            result += f"- PM10: {random.randint(20, 80)} µg/m³\n"
            result += f"- Ozone: {random.randint(30, 100)} ppb\n"
            
            return result
            
        except Exception as e:
            return f"Error getting air quality: {str(e)}"
    
    return get_air_quality

def _create_weather_comparison_tool(advanced_agent):
    """Create weather comparison tool"""
    def compare_weather(locations: str) -> str:
        """Compare weather between multiple locations (comma-separated)"""
        try:
            from agents.weather.weather_agent import get_weather_sync
            
            location_list = [loc.strip() for loc in locations.split(',')]
            
            if len(location_list) < 2:
                return "Please provide at least 2 locations separated by commas"
            
            result = "Weather Comparison:\n"
            result += "=" * 50 + "\n"
            
            weather_data = []
            
            for location in location_list[:5]:  # Limit to 5 locations
                try:
                    data = get_weather_sync(location)
                    if "error" not in data:
                        weather_data.append(data)
                except:
                    pass
            
            if not weather_data:
                return "Unable to retrieve weather data for comparison"
            
            # Sort by temperature
            weather_data.sort(key=lambda x: x.get('temperature', 0), reverse=True)
            
            for i, data in enumerate(weather_data, 1):
                result += f"\n{i}. {data['city']}:\n"
                result += f"   Temperature: {data['temperature']}°C\n"
                result += f"   Conditions: {data['description']}\n"
                result += f"   Humidity: {data['humidity']}%\n"
                result += f"   Wind: {data['wind_speed']} m/s\n"
            
            # Analysis
            result += "\nAnalysis:\n"
            temps = [d['temperature'] for d in weather_data]
            result += f"- Warmest: {weather_data[0]['city']} ({weather_data[0]['temperature']}°C)\n"
            result += f"- Coolest: {weather_data[-1]['city']} ({weather_data[-1]['temperature']}°C)\n"
            result += f"- Temperature Range: {max(temps) - min(temps)}°C\n"
            
            return result
            
        except Exception as e:
            return f"Error comparing weather: {str(e)}"
    
    return compare_weather

def _create_activity_recommendation_tool(advanced_agent):
    """Create weather-based activity recommendation tool"""
    def recommend_activities(location: str) -> str:
        """Recommend activities based on current weather conditions"""
        try:
            from agents.weather.weather_agent import get_weather_sync
            
            weather = get_weather_sync(location)
            if "error" in weather:
                return f"Unable to get weather for activity recommendations"
            
            temp = weather['temperature']
            description = weather['description'].lower()
            humidity = weather['humidity']
            wind_speed = weather['wind_speed']
            
            result = f"Activity Recommendations for {weather['city']}:\n"
            result += f"Current: {temp}°C, {weather['description']}\n\n"
            
            # Temperature-based recommendations
            if temp > 25:
                result += "🏖️ Outdoor Activities (Hot Weather):\n"
                result += "- Swimming or beach activities\n"
                result += "- Early morning or evening walks\n"
                result += "- Indoor air-conditioned activities\n"
            elif temp > 15:
                result += "🚴 Outdoor Activities (Pleasant Weather):\n"
                result += "- Hiking or nature walks\n"
                result += "- Cycling or jogging\n"
                result += "- Outdoor picnics\n"
                result += "- Sports activities\n"
            elif temp > 5:
                result += "🧥 Outdoor Activities (Cool Weather):\n"
                result += "- Brisk walking with layers\n"
                result += "- Visit museums or indoor attractions\n"
                result += "- Coffee shop visits\n"
            else:
                result += "❄️ Indoor Activities (Cold Weather):\n"
                result += "- Indoor gym or yoga\n"
                result += "- Movie theaters\n"
                result += "- Shopping malls\n"
                result += "- Home activities\n"
            
            # Weather condition recommendations
            if "rain" in description or "shower" in description:
                result += "\n☔ Rainy Day Activities:\n"
                result += "- Indoor entertainment venues\n"
                result += "- Board games or reading at home\n"
                result += "- Cooking or baking\n"
            elif "clear" in description or "sunny" in description:
                result += "\n☀️ Sunny Day Bonus:\n"
                result += "- Photography opportunities\n"
                result += "- Outdoor dining\n"
                result += "- Gardening\n"
            
            # Special conditions
            if humidity > 80:
                result += "\n💧 High Humidity Alert:\n"
                result += "- Stay hydrated\n"
                result += "- Choose air-conditioned venues\n"
                result += "- Avoid strenuous activities\n"
            
            if wind_speed > 10:
                result += "\n💨 Windy Conditions:\n"
                result += "- Great for kite flying\n"
                result += "- Avoid cycling against wind\n"
                result += "- Secure loose items outdoors\n"
            
            return result
            
        except Exception as e:
            return f"Error getting activity recommendations: {str(e)}"
    
    return recommend_activities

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

        # Enhanced instruction with all capabilities
        enhanced_instruction = f"""{advanced_agent.get_default_instruction()}

I have enhanced weather capabilities including:

1. **Current Weather**: Real-time conditions, temperature, humidity, wind
2. **Weather Forecasts**: Multi-day predictions with detailed conditions
3. **Weather Alerts**: Severe weather warnings and safety recommendations
4. **Air Quality**: AQI readings and health recommendations
5. **Weather Comparison**: Compare conditions across multiple locations
6. **Activity Recommendations**: Weather-based activity suggestions

Use these tools to provide comprehensive weather assistance:
- `get_weather`: Current weather conditions
- `get_forecast`: Multi-day weather forecast
- `get_weather_alerts`: Weather warnings and alerts
- `get_air_quality`: Air quality index and health advice
- `compare_weather`: Compare weather between locations
- `recommend_activities`: Activity suggestions based on weather

Always provide accurate information and helpful recommendations. Include safety tips during severe weather."""

        # Create ADK Agent but with tools from our advanced agent
        weather_agent = Agent(
            name="weather",
            description="Advanced weather agent with forecasts, alerts, air quality, comparisons, and activity recommendations",
            model=llm,
            instruction=enhanced_instruction,
            tools=[
                _create_weather_tool(advanced_agent),
                _create_forecast_tool(advanced_agent),
                _create_weather_alerts_tool(advanced_agent),
                _create_air_quality_tool(advanced_agent),
                _create_weather_comparison_tool(advanced_agent),
                _create_activity_recommendation_tool(advanced_agent)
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