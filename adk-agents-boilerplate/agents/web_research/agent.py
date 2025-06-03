#!/usr/bin/env python3
"""
ADK-compatible Web Research Agent

This file exposes the web research agent as 'root_agent' for Google ADK's api_server.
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

def _create_web_search_tool(advanced_agent):
    """Create web search tool from advanced agent"""
    def search_web(query: str, search_type: str = "general") -> str:
        """Search the web for information"""
        try:
            # Import the synchronous search function from web_research_agent module
            from agents.web_research.web_research_agent import search_web_sync
            result = search_web_sync(query, search_type)
            return result
        except Exception as e:
            return f"Error during web search: {str(e)}"
    
    return search_web

def _create_scraping_tool(advanced_agent):
    """Create web scraping tool"""
    def scrape_website(url: str, content_type: str = "text") -> str:
        """Scrape content from websites"""
        try:
            # Import the synchronous scraping function from web_research_agent module
            from agents.web_research.web_research_agent import scrape_website_sync
            result = scrape_website_sync(url, content_type)
            return result
        except Exception as e:
            return f"Error during scraping: {str(e)}"
    
    return scrape_website

def _create_research_tool(advanced_agent):
    """Create comprehensive research tool"""
    def research_topic(topic: str, depth: str = "medium") -> str:
        """Conduct comprehensive research on topics"""
        try:
            # Import the synchronous research function from web_research_agent module
            from agents.web_research.web_research_agent import research_topic_sync
            result = research_topic_sync(topic, depth)
            return result
        except Exception as e:
            return f"Error during research: {str(e)}"
    
    return research_topic

def create_web_research_agent():
    """Create a web research agent compatible with ADK with full functionality"""
    
    # Import the full-featured web research agent
    try:
        try:
            from .web_research_agent import WebResearchAgent
        except ImportError:
            from agents.web_research.web_research_agent import WebResearchAgent
        
        # Create instance of our advanced agent
        advanced_agent = WebResearchAgent()
        
        # Define a LiteLlm instance for ADK compatibility
        llm = LiteLlm(model="gemini/gemini-2.5-flash-preview-05-20", api_key=os.environ.get("GOOGLE_API_KEY"))

        # Create ADK Agent but with tools from our advanced agent
        web_research_agent = Agent(
            name="web_research",
            description="Comprehensive web research agent with scraping and analysis capabilities",
            model=llm,
            instruction=advanced_agent.get_default_instruction(),
            tools=[
                _create_web_search_tool(advanced_agent),
                _create_scraping_tool(advanced_agent),
                _create_research_tool(advanced_agent)
            ]
        )
        
        # Store reference to advanced agent for tool access
        web_research_agent._advanced_agent = advanced_agent
        
        return web_research_agent
        
    except Exception as e:
        print(f"Error creating advanced web research agent, falling back to basic: {e}")
        
        # Fallback to basic agent if advanced fails
        llm = LiteLlm(model="gemini/gemini-2.5-flash-preview-05-20", api_key=os.environ.get("GOOGLE_API_KEY"))
        
        return Agent(
            name="web_research",
            description="Basic web research agent",
            model=llm,
            instruction="You are a web research specialist. Help users search for information, analyze websites, and conduct comprehensive research."
        )

# Expose root_agent for ADK
root_agent = create_web_research_agent()