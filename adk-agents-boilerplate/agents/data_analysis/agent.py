#!/usr/bin/env python3
"""
ADK-compatible Data Analysis Agent

This file exposes the data analysis agent as 'root_agent' for Google ADK's api_server.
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

def _create_analysis_tool(advanced_agent):
    """Create data analysis tool from advanced agent"""
    async def analyze_data(data: str, analysis_type: str = "descriptive") -> str:
        """Analyze data with specified type (descriptive, statistical, predictive, exploratory)"""
        try:
            result = await advanced_agent.analyze_data(data, analysis_type)
            if result.get("success"):
                return advanced_agent._format_analysis_response(result)
            else:
                return f"Analysis failed: {result.get('error', 'Unknown error')}"
        except Exception as e:
            return f"Error during analysis: {str(e)}"
    
    return analyze_data

def _create_statistical_tool(advanced_agent):
    """Create statistical analysis tool"""
    async def statistical_analysis(data: str) -> str:
        """Perform detailed statistical analysis including correlations and distributions"""
        try:
            result = await advanced_agent.analyze_data(data, "statistical")
            if result.get("success"):
                return advanced_agent._format_analysis_response(result)
            else:
                return f"Statistical analysis failed: {result.get('error', 'Unknown error')}"
        except Exception as e:
            return f"Error during statistical analysis: {str(e)}"
    
    return statistical_analysis

def _create_data_processing_tool(advanced_agent):
    """Create data processing tool"""
    async def process_data(data: str, operation: str = "clean") -> str:
        """Process and clean data (operations: clean, transform, enhance)"""
        try:
            parsed_data = advanced_agent._parse_data(data)
            if parsed_data:
                df = advanced_agent._to_dataframe(parsed_data)
                return f"Data processed successfully. Shape: {df.shape}, Columns: {list(df.columns)}"
            else:
                return "Failed to parse data. Please provide data in JSON or CSV format."
        except Exception as e:
            return f"Error processing data: {str(e)}"
    
    return process_data

def _create_visualization_tool(advanced_agent):
    """Create data visualization insights tool"""
    async def generate_insights(data: str) -> str:
        """Generate data insights and visualization recommendations"""
        try:
            result = await advanced_agent.analyze_data(data, "exploratory")
            if result.get("success"):
                insights = []
                results = result["results"]
                
                # Data quality insights
                if "data_quality" in results:
                    quality = results["data_quality"]
                    insights.append(f"Data Quality: {quality['completeness']:.1%} complete, {quality['duplicate_rows']} duplicates")
                
                # Correlation insights
                if "strong_correlations" in results and results["strong_correlations"]:
                    insights.append("Strong correlations found between variables")
                    for corr in results["strong_correlations"][:3]:
                        insights.append(f"  {corr['var1']} ↔ {corr['var2']}: {corr['correlation']:.2f}")
                
                return "Data Insights:\n" + "\n".join(insights) if insights else "Basic data structure analyzed"
            else:
                return f"Insight generation failed: {result.get('error', 'Unknown error')}"
        except Exception as e:
            return f"Error generating insights: {str(e)}"
    
    return generate_insights

def create_data_analysis_agent():
    """Create a data analysis agent compatible with ADK with full functionality"""
    
    # Import the full-featured data analysis agent
    try:
        from .data_analysis_agent import DataAnalysisAgent
    except ImportError:
        from agents.data_analysis.data_analysis_agent import DataAnalysisAgent
        
        # Create instance of our advanced agent
        advanced_agent = DataAnalysisAgent()
        
        # Define a LiteLlm instance for ADK compatibility
        #llm = LiteLlm(model=os.getenv("GOOGLE_MODEL", "gemini-1.5-flash"), api_key=os.getenv("GOOGLE_API_KEY"))
        llm = LiteLlm(model="gemini/gemini-1.5-flash-latest", api_key=os.environ.get("GOOGLE_API_KEY"))

        # Create ADK Agent but with tools from our advanced agent
        data_analysis_agent = Agent(
            name="data_analysis",
            description="Advanced data analysis agent with statistical insights, data processing, and visualization capabilities",
            model=llm,
            instruction=advanced_agent.get_default_instruction(),
            tools=[
                _create_analysis_tool(advanced_agent),
                _create_statistical_tool(advanced_agent),
                _create_data_processing_tool(advanced_agent),
                _create_visualization_tool(advanced_agent)
            ]
        )
        
        # Store reference to advanced agent for tool access
        data_analysis_agent._advanced_agent = advanced_agent
        
        return data_analysis_agent
        
    except Exception as e:
        print(f"Error creating advanced agent, falling back to basic: {e}")
        
        # Fallback to basic agent if advanced fails
        llm = LiteLlm(model="gemini/gemini-1.5-flash-latest", api_key=os.environ.get("GOOGLE_API_KEY"))
        
        return Agent(
            name="data_analysis",
            description="Basic data analysis agent",
            model=llm,
            instruction="You are a data analysis specialist. Help users analyze data, calculate statistics, and provide insights."
        )

# Expose root_agent for ADK
root_agent = create_data_analysis_agent()