#!/usr/bin/env python3
"""
Weather Agent - ADK-compatible weather information agent
Inherits from BaseAgent for consistency with the codebase architecture.
"""

import os
import sys
from pathlib import Path
from typing import Dict, Any, List, Callable
import random
from datetime import datetime, timedelta

# Add parent directories to path
sys.path.append(str(Path(__file__).parent.parent.parent))

from agents.base_agent import BaseAgent
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class WeatherAgent(BaseAgent):
    """Weather information agent with comprehensive weather capabilities"""
    
    def __init__(self):
        # Define tools
        tools = [
            self.get_weather,
            self.get_forecast,
            self.get_weather_alerts,
            self.get_air_quality,
            self.compare_weather,
            self.recommend_activities
        ]
        
        super().__init__(
            name="weather",
            description="Advanced weather agent with forecasts, alerts, air quality, comparisons, and activity recommendations",
            model=os.getenv("DEFAULT_MODEL", "gemini-1.5-flash-latest"),
            tools=tools
        )
    
    def get_default_instruction(self) -> str:
        """Get the default instruction for the weather agent"""
        return """You are a comprehensive weather information specialist with advanced capabilities.

I provide accurate weather information including:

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
    
    def get_capabilities(self) -> List[str]:
        """Get the list of capabilities for this agent"""
        return [
            "Current weather conditions",
            "Multi-day weather forecasts",
            "Severe weather alerts and warnings",
            "Air quality index monitoring",
            "Weather comparison between locations",
            "Activity recommendations based on weather",
            "Temperature and humidity analysis",
            "Wind speed and direction information",
            "Weather safety tips and advisories"
        ]
    
    def get_weather(self, location: str, query_type: str = "current") -> str:
        """Get weather information for a location"""
        try:
            # Simulated weather data (in production, would call weather API)
            import random
            
            temp = random.randint(15, 30)
            conditions = ["Clear", "Partly Cloudy", "Cloudy", "Light Rain", "Overcast"]
            condition = random.choice(conditions)
            humidity = random.randint(40, 80)
            wind_speed = random.randint(5, 20)
            
            return (f"Weather in {location}: {temp}°C, {condition}, "
                   f"Humidity: {humidity}%, Wind: {wind_speed} m/s")
        except Exception as e:
            return f"Error getting weather: {str(e)}"
    
    def get_forecast(self, location: str, days: int = 5) -> str:
        """Get weather forecast for specified days"""
        try:
            forecast_str = f"{days}-day forecast for {location}:\n"
            
            # Generate forecast data
            base_temp = random.randint(15, 25)
            conditions = ["Sunny", "Partly Cloudy", "Cloudy", "Light Rain", "Thunderstorms"]
            
            for i in range(days):
                date = (datetime.now() + timedelta(days=i)).strftime("%Y-%m-%d")
                temp = base_temp + random.randint(-5, 5)
                condition = random.choice(conditions)
                forecast_str += f"- {date}: {temp}°C, {condition}\n"
            
            return forecast_str
        except Exception as e:
            return f"Error getting forecast: {str(e)}"
    
    def get_weather_alerts(self, location: str) -> str:
        """Get weather alerts and severe weather warnings for a location"""
        try:
            alerts = [
                "No active weather alerts",
                "Heat Advisory: High temperatures expected, stay hydrated",
                "Thunderstorm Watch: Conditions favorable for severe thunderstorms",
                "Winter Weather Advisory: Snow and ice possible",
                "Wind Advisory: Strong winds expected, secure loose objects"
            ]
            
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
    
    def get_air_quality(self, location: str) -> str:
        """Get air quality index and health recommendations"""
        try:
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
    
    def compare_weather(self, locations: str) -> str:
        """Compare weather between multiple locations (comma-separated)"""
        try:
            location_list = [loc.strip() for loc in locations.split(',')]
            
            if len(location_list) < 2:
                return "Please provide at least 2 locations separated by commas"
            
            result = "Weather Comparison:\n"
            result += "=" * 50 + "\n"
            
            weather_data = []
            
            for location in location_list[:5]:  # Limit to 5 locations
                temp = random.randint(10, 35)
                humidity = random.randint(30, 90)
                wind = random.randint(5, 25)
                conditions = ["Clear", "Cloudy", "Rainy", "Partly Cloudy"]
                
                weather_data.append({
                    'city': location,
                    'temperature': temp,
                    'humidity': humidity,
                    'wind_speed': wind,
                    'description': random.choice(conditions)
                })
            
            # Sort by temperature
            weather_data.sort(key=lambda x: x['temperature'], reverse=True)
            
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
    
    def recommend_activities(self, location: str) -> str:
        """Recommend activities based on current weather conditions"""
        try:
            # Get simulated weather
            temp = random.randint(10, 35)
            conditions = ["Clear", "Cloudy", "Rainy", "Partly Cloudy"]
            condition = random.choice(conditions)
            humidity = random.randint(30, 90)
            wind_speed = random.randint(5, 25)
            
            result = f"Activity Recommendations for {location}:\n"
            result += f"Current: {temp}°C, {condition}\n\n"
            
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
            if "rain" in condition.lower():
                result += "\n☔ Rainy Day Activities:\n"
                result += "- Indoor entertainment venues\n"
                result += "- Board games or reading at home\n"
                result += "- Cooking or baking\n"
            elif "clear" in condition.lower():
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
            
            if wind_speed > 15:
                result += "\n💨 Windy Conditions:\n"
                result += "- Great for kite flying\n"
                result += "- Avoid cycling against wind\n"
                result += "- Secure loose items outdoors\n"
            
            return result
        except Exception as e:
            return f"Error getting activity recommendations: {str(e)}"


# Create instance for ADK compatibility
weather_agent_instance = WeatherAgent()

# Expose root_agent for ADK
root_agent = weather_agent_instance.agent