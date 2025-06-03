#!/usr/bin/env python3
"""
ADK-compatible Enhanced Data Analysis Agent

This file exposes the enhanced data analysis agent as 'root_agent' for Google ADK's api_server.
The enhanced version includes DSPy optimization capabilities.
Usage: adk api_server agents/
"""

import os
import sys
from pathlib import Path

# Add parent directories to path
sys.path.append(str(Path(__file__).parent.parent.parent))

from agents.adk_adapter import ADKAdapter
from agents.data_analysis.enhanced_data_analysis_agent import EnhancedDataAnalysisAgent

# Create the ADK-compatible root_agent with DSPy optimization
root_agent = ADKAdapter.create_hybrid_agent(
    EnhancedDataAnalysisAgent,
    model=os.getenv("GOOGLE_MODEL", "gemini-1.5-flash"),
    api_key=os.getenv("GOOGLE_API_KEY"),
    enable_session=True,
    enable_artifacts=True,
    enable_optimization=True,  # Enable DSPy optimization
    optimization_config={
        "auto_optimize": True,
        "optimization_metric": "accuracy",
        "max_iterations": 50
    }
)

# Optional: Add metadata for better discovery
__agent_metadata__ = {
    "name": "enhanced_data_analysis",
    "description": "Enhanced data analysis agent with DSPy optimization and advanced analytics",
    "version": "2.0.0",
    "capabilities": [
        "statistical_analysis",
        "data_visualization", 
        "trend_analysis",
        "correlation_analysis",
        "outlier_detection",
        "predictive_modeling",
        "data_enhancement",
        "csv_processing",
        "dspy_optimization",
        "prompt_optimization",
        "automated_reasoning"
    ],
    "supported_formats": [
        "CSV", "JSON", "Excel", "Pandas DataFrame", "Lists", "Dictionaries"
    ],
    "examples": [
        "Analyze this complex dataset and optimize insights",
        "Generate predictive model for sales forecasting",
        "Perform advanced statistical analysis with optimization",
        "Create optimized data processing pipeline"
    ],
    "features": [
        "DSPy-powered reasoning optimization",
        "Automated prompt tuning",
        "Advanced statistical modeling",
        "Self-improving analysis quality",
        "Optimized insight generation"
    ],
    "optimization": {
        "framework": "DSPy",
        "metrics": ["accuracy", "relevance", "completeness"],
        "auto_tuning": True
    }
}