#!/usr/bin/env python3
"""
ADK-compatible Data Analysis Agent

This file exposes the data analysis agent as 'root_agent' for Google ADK's api_server.
Also provides ADK API server endpoints (/run, /run_sse) for direct compatibility.
Usage: adk api_server agents/
"""

import os
import sys
from pathlib import Path

# Add parent directories to path
sys.path.append(str(Path(__file__).parent.parent.parent))

from agents.adk_adapter import ADKAdapter
from agents.data_analysis.data_analysis_agent import DataAnalysisAgent
from common.adk_compatibility import add_adk_endpoints
from fastapi import FastAPI

# Create data analysis agent instance
data_analysis_agent = DataAnalysisAgent()

# Create the ADK-compatible root_agent
root_agent = ADKAdapter.create_hybrid_agent(
    DataAnalysisAgent,
    model=os.getenv("GOOGLE_MODEL", "gemini-1.5-flash"),
    api_key=os.getenv("GOOGLE_API_KEY"),
    enable_session=True,
    enable_artifacts=True
)

# Create FastAPI app with ADK endpoints for standalone usage
app = FastAPI(
    title="Data Analysis Agent - ADK Compatible",
    description="Advanced data analysis agent with ADK API server compatibility",
    version="1.0.0"
)

# Add ADK endpoints (/run, /run_sse, session management)
add_adk_endpoints(app, "data_analysis", data_analysis_agent)

# Add health check
@app.get("/health")
async def health():
    return {"status": "healthy", "agent": "data_analysis", "mode": "adk_compatible"}

# Optional: Add metadata for better discovery
__agent_metadata__ = {
    "name": "data_analysis",
    "description": "Advanced data analysis agent with statistical insights and visualization",
    "version": "1.0.0",
    "capabilities": [
        "statistical_analysis",
        "data_visualization", 
        "trend_analysis",
        "correlation_analysis",
        "outlier_detection",
        "predictive_modeling",
        "data_enhancement",
        "csv_processing"
    ],
    "supported_formats": [
        "CSV", "JSON", "Excel", "Pandas DataFrame", "Lists", "Dictionaries"
    ],
    "examples": [
        "Analyze this sales data: [100, 120, 150, 130, 160]",
        "Calculate correlation between marketing spend and revenue",
        "Identify outliers in customer purchase data",
        "Generate insights from quarterly financial data"
    ],
    "features": [
        "Descriptive statistics",
        "Data visualization generation", 
        "Predictive insights",
        "Automated reporting"
    ]
}