#!/usr/bin/env python3
"""
ADK-compatible Web Research Agent

This file exposes the web research agent as 'root_agent' for Google ADK's api_server.
Usage: adk api_server agents/
"""

import os
import sys
from pathlib import Path

# Add parent directories to path
sys.path.append(str(Path(__file__).parent.parent.parent))

from agents.adk_adapter import ADKAdapter
from agents.web_research.web_research_agent import WebResearchAgent

# Create the ADK-compatible root_agent
root_agent = ADKAdapter.create_hybrid_agent(
    WebResearchAgent,
    model=os.getenv("GOOGLE_MODEL", "gemini-1.5-flash"),
    api_key=os.getenv("GOOGLE_API_KEY"),
    enable_session=True,
    enable_artifacts=True
)

# Optional: Add metadata for better discovery
__agent_metadata__ = {
    "name": "web_research",
    "description": "Comprehensive web research agent with scraping and analysis capabilities",
    "version": "1.0.0",
    "capabilities": [
        "web_scraping",
        "content_extraction",
        "web_search",
        "url_analysis",
        "browser_automation",
        "content_summarization",
        "competitor_analysis",
        "market_research"
    ],
    "tools": [
        "web_scraper",
        "browser_tool", 
        "url_navigator",
        "content_analyzer"
    ],
    "examples": [
        "Research Python web frameworks and compare features",
        "Scrape product information from e-commerce sites",
        "Find the latest news about artificial intelligence",
        "Analyze competitor pricing strategies"
    ],
    "features": [
        "Dynamic content handling",
        "CSS selector support",
        "Multi-page crawling",
        "Content deduplication",
        "Structured data extraction"
    ],
    "note": "Respects robots.txt and implements rate limiting"
}