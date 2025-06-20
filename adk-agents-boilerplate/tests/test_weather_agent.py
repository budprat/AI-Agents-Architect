#!/usr/bin/env python3
"""
Tests for Weather Agent
"""

import pytest
from unittest.mock import Mock, patch
from datetime import datetime, timedelta

from agents.weather.agent import WeatherAgent


class TestWeatherAgent:
    """Test suite for WeatherAgent"""
    
    @pytest.fixture
    def weather_agent(self):
        """Create a weather agent instance for testing"""
        return WeatherAgent()
    
    def test_initialization(self, weather_agent):
        """Test agent initialization"""
        assert weather_agent.name == "weather"
        assert weather_agent.model is not None
        assert len(weather_agent.tools) == 6
        assert weather_agent.get_default_instruction() is not None
    
    def test_get_weather(self, weather_agent):
        """Test get_weather tool"""
        result = weather_agent.get_weather("London")
        
        assert isinstance(result, dict)
        assert "location" in result
        assert "temperature" in result
        assert "condition" in result
        assert "humidity" in result
        assert "wind_speed" in result
        assert result["location"] == "London"
        assert isinstance(result["temperature"], (int, float))
        assert 0 <= result["humidity"] <= 100
    
    def test_get_forecast(self, weather_agent):
        """Test get_forecast tool"""
        result = weather_agent.get_forecast("Paris", days=3)
        
        assert isinstance(result, dict)
        assert "location" in result
        assert "forecast" in result
        assert result["location"] == "Paris"
        assert len(result["forecast"]) == 3
        
        for day_forecast in result["forecast"]:
            assert "date" in day_forecast
            assert "high" in day_forecast
            assert "low" in day_forecast
            assert "condition" in day_forecast
            assert "precipitation_chance" in day_forecast
    
    def test_get_weather_alerts(self, weather_agent):
        """Test get_weather_alerts tool"""
        result = weather_agent.get_weather_alerts("Miami")
        
        assert isinstance(result, dict)
        assert "location" in result
        assert "alerts" in result
        assert result["location"] == "Miami"
        assert isinstance(result["alerts"], list)
        
        if result["alerts"]:
            alert = result["alerts"][0]
            assert "type" in alert
            assert "severity" in alert
            assert "description" in alert
            assert "start_time" in alert
            assert "end_time" in alert
    
    def test_get_air_quality(self, weather_agent):
        """Test get_air_quality tool"""
        result = weather_agent.get_air_quality("Beijing")
        
        assert isinstance(result, dict)
        assert "location" in result
        assert "aqi" in result
        assert "level" in result
        assert "main_pollutant" in result
        assert "health_recommendations" in result
        assert result["location"] == "Beijing"
        assert isinstance(result["aqi"], int)
        assert result["level"] in ["Good", "Moderate", "Unhealthy for Sensitive Groups", 
                                   "Unhealthy", "Very Unhealthy", "Hazardous"]
    
    def test_compare_weather(self, weather_agent):
        """Test compare_weather tool"""
        result = weather_agent.compare_weather(["London", "Paris", "Berlin"])
        
        assert isinstance(result, dict)
        assert "comparison" in result
        assert len(result["comparison"]) == 3
        
        for location_data in result["comparison"]:
            assert "location" in location_data
            assert "temperature" in location_data
            assert "condition" in location_data
            assert "humidity" in location_data
    
    def test_recommend_activities(self, weather_agent):
        """Test recommend_activities tool"""
        weather_conditions = {
            "temperature": 25,
            "condition": "Sunny",
            "humidity": 60,
            "wind_speed": 10
        }
        
        result = weather_agent.recommend_activities("Park", weather_conditions)
        
        assert isinstance(result, dict)
        assert "location" in result
        assert "weather_summary" in result
        assert "recommended_activities" in result
        assert "safety_tips" in result
        assert result["location"] == "Park"
        assert isinstance(result["recommended_activities"], list)
        assert len(result["recommended_activities"]) > 0
    
    def test_get_weather_with_invalid_location(self, weather_agent):
        """Test get_weather with empty location"""
        result = weather_agent.get_weather("")
        
        assert isinstance(result, dict)
        assert "location" in result
        assert result["location"] == "Unknown"
    
    def test_get_forecast_with_invalid_days(self, weather_agent):
        """Test get_forecast with invalid days parameter"""
        result = weather_agent.get_forecast("London", days=0)
        
        assert isinstance(result, dict)
        assert "forecast" in result
        assert len(result["forecast"]) == 1  # Should default to at least 1 day
    
    def test_extreme_weather_conditions(self, weather_agent):
        """Test various extreme weather scenarios"""
        # Test very cold weather
        result = weather_agent.get_weather("Antarctica")
        assert isinstance(result["temperature"], (int, float))
        
        # Test very hot weather  
        result = weather_agent.get_weather("Death Valley")
        assert isinstance(result["temperature"], (int, float))
    
    def test_air_quality_edge_cases(self, weather_agent):
        """Test air quality with various AQI values"""
        result = weather_agent.get_air_quality("Clean City")
        assert result["aqi"] >= 0
        
        result = weather_agent.get_air_quality("Polluted City") 
        assert result["aqi"] >= 0
        assert result["health_recommendations"] is not None
    
    def test_activity_recommendations_various_conditions(self, weather_agent):
        """Test activity recommendations for various weather conditions"""
        conditions = [
            {"temperature": -10, "condition": "Snowy", "humidity": 80, "wind_speed": 30},
            {"temperature": 40, "condition": "Sunny", "humidity": 20, "wind_speed": 5},
            {"temperature": 20, "condition": "Rainy", "humidity": 90, "wind_speed": 15},
            {"temperature": 15, "condition": "Foggy", "humidity": 95, "wind_speed": 5}
        ]
        
        for condition in conditions:
            result = weather_agent.recommend_activities("Test Location", condition)
            assert isinstance(result["recommended_activities"], list)
            assert len(result["recommended_activities"]) > 0
            assert isinstance(result["safety_tips"], list)