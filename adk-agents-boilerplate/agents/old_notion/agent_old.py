#!/usr/bin/env python3
"""
ADK-compatible Notion Agent (OLD VERSION)

This file exposes the notion agent as 'root_agent' for Google ADK's api_server.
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

def _create_search_tool(advanced_agent):
    """Create Notion search tool from advanced agent"""
    def search_notion(query: str, filter_type: str = None) -> str:
        """Search Notion workspace for pages and databases"""
        try:
            # Import the synchronous search function
            from agents.old_notion.notion_agent import search_notion_sync
            result = search_notion_sync(query, filter_type)
            return result
        except Exception as e:
            return f"Error searching Notion: {str(e)}"
    
    return search_notion

def _create_page_tool(advanced_agent):
    """Create page management tool"""
    def create_page(title: str, parent_id: str = None, content: str = None) -> str:
        """Create a new Notion page with specified title and content"""
        try:
            # Import the synchronous create function
            from agents.old_notion.notion_agent import create_page_sync
            result = create_page_sync(title, parent_id or "default", content)
            return result
        except Exception as e:
            return f"Error creating page: {str(e)}"
    
    return create_page

def _create_database_tool(advanced_agent):
    """Create database management tool"""
    def query_database(database_id: str, filter_criteria: str = None) -> str:
        """Query a Notion database with optional filters"""
        try:
            from agents.old_notion.notion_agent import query_database_sync
            result = query_database_sync(database_id, filter_criteria)
            return result
        except Exception as e:
            return f"Error querying database: {str(e)}"
    
    return query_database

def _create_content_tool(advanced_agent):
    """Create content management tool"""
    def manage_content(operation: str, page_id: str = None, content: str = None) -> str:
        """Manage Notion content (operations: update, comment, format)"""
        try:
            from agents.old_notion.notion_agent import manage_content_sync
            result = manage_content_sync(operation, page_id=page_id, content=content)
            return result
        except Exception as e:
            return f"Error managing content: {str(e)}"
    
    return manage_content

def create_notion_agent():
    """Create a notion agent compatible with ADK with full functionality"""
    
    # Import the full-featured notion agent
    try:
        try:
            from .notion_agent import NotionAgent
        except ImportError:
            from agents.old_notion.notion_agent import NotionAgent
        
        # Create instance of our advanced agent
        advanced_agent = NotionAgent()
        
        # Define a LiteLlm instance for ADK compatibility
        llm = LiteLlm(model="gemini/gemini-2.5-flash-preview-05-20", api_key=os.environ.get("GOOGLE_API_KEY"))

        # Create ADK Agent but with tools from our advanced agent
        notion_agent = Agent(
            name="notion",
            description="Advanced Notion workspace agent with page management, database operations, and content creation capabilities",
            model=llm,
            instruction=advanced_agent.get_default_instruction(),
            tools=[
                _create_search_tool(advanced_agent),
                _create_page_tool(advanced_agent),
                _create_database_tool(advanced_agent),
                _create_content_tool(advanced_agent)
            ]
        )
        
        # Store reference to advanced agent for tool access
        notion_agent._advanced_agent = advanced_agent
        
        return notion_agent
        
    except Exception as e:
        print(f"Error creating advanced agent, falling back to basic: {e}")
        
        # Fallback to basic agent if advanced fails
        llm = LiteLlm(model="gemini/gemini-2.5-flash-preview-05-20", api_key=os.environ.get("GOOGLE_API_KEY"))
        
        return Agent(
            name="notion",
            description="Basic Notion workspace agent",
            model=llm,
            instruction="You are a Notion workspace specialist. Help users search, create pages, manage databases, and organize content in their Notion workspace."
        )

# Expose root_agent for ADK
root_agent = create_notion_agent()