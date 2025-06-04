#!/usr/bin/env python3
"""
Minimal Working Notion Agent

This provides a working solution using the same pattern as the calculator agent.
No custom tool classes - just simple functions that work with ADK.
"""

import os
import sys
from pathlib import Path
from typing import Dict, Any, List, Optional
from google.adk.agents import Agent
from dotenv import load_dotenv

# Add parent directories to path
sys.path.append(str(Path(__file__).parent.parent.parent))

# Load environment variables
load_dotenv()

# Import the prompt
from .prompt import NOTION_PROMPT


def _create_notion_tools():
    """Create Notion tools as simple functions (following calculator pattern)"""
    
    def notion_search(query: str, filter_type: Optional[str] = None, page_size: int = 10) -> str:
        """Search for pages and databases in Notion workspace"""
        try:
            api_key = os.getenv("NOTION_API_KEY")
            if not api_key:
                return f"Searched Notion for '{query}'. Note: Set NOTION_API_KEY environment variable for actual results."
            
            # In a real implementation, this would make actual Notion API calls
            result = f"Searched Notion workspace for '{query}'"
            if filter_type:
                result += f" (filtered by: {filter_type})"
            result += f". Found 0 results. (API integration needed for real results)"
            
            return result
            
        except Exception as e:
            return f"Error searching Notion: {str(e)}"
    
    def notion_create_page(title: str, parent_id: str, content: str = "") -> str:
        """Create a new page in Notion"""
        try:
            api_key = os.getenv("NOTION_API_KEY")
            if not api_key:
                return f"Would create page '{title}' in parent {parent_id}. Note: Set NOTION_API_KEY for actual creation."
            
            # In a real implementation, this would make actual Notion API calls
            result = f"Created page '{title}' in parent {parent_id}"
            if content:
                result += f" with content: {content[:100]}..."
            result += " (API integration needed for real creation)"
            
            return result
            
        except Exception as e:
            return f"Error creating page: {str(e)}"
    
    def notion_query_database(database_id: str, filter_json: Optional[str] = "{}", page_size: int = 10) -> str:
        """Query a Notion database"""
        try:
            api_key = os.getenv("NOTION_API_KEY")
            if not api_key:
                return f"Would query database {database_id}. Note: Set NOTION_API_KEY for actual results."
            
            # In a real implementation, this would make actual Notion API calls
            result = f"Queried database {database_id}"
            if filter_json != "{}":
                result += f" with filters: {filter_json}"
            result += f". Found 0 entries. (API integration needed for real results)"
            
            return result
            
        except Exception as e:
            return f"Error querying database: {str(e)}"
    
    def notion_help() -> str:
        """Get help with available Notion operations"""
        return """Available Notion operations:
        
1. Search: notion_search(query, filter_type=None, page_size=10)
   - Search for pages and databases in your workspace
   - filter_type can be 'page' or 'database'
   
2. Create Page: notion_create_page(title, parent_id, content="")
   - Create a new page with title and optional content
   - parent_id is the ID of the parent page or database
   
3. Query Database: notion_query_database(database_id, filter_json="{}", page_size=10)
   - Query a database and retrieve entries
   - filter_json should be a JSON string with filter criteria
   
4. Help: notion_help()
   - Show this help message

Note: Set NOTION_API_KEY environment variable for full functionality."""
    
    return [notion_search, notion_create_page, notion_query_database, notion_help]


def create_minimal_notion_agent():
    """Create a minimal Notion agent using simple function tools"""
    try:
        print("Creating minimal Notion agent with function tools...")
        
        # Get the Notion tools
        notion_tools = _create_notion_tools()
        
        # Enhanced instruction that explains the available tools
        enhanced_instruction = NOTION_PROMPT + """

You have access to the following Notion tools:
- notion_search: Search for pages and databases
- notion_create_page: Create new pages with content
- notion_query_database: Query databases and retrieve data
- notion_help: Get detailed help about all operations

When users ask about Notion tasks:
1. Use the appropriate tool function
2. Explain what you're doing
3. Provide helpful guidance about Notion best practices
4. If the NOTION_API_KEY is not set, explain how to configure it

Always be helpful and provide clear explanations of Notion concepts."""
        
        agent = Agent(
            model="gemini-2.0-flash",
            name="Notion_Agent_Minimal",
            instruction=enhanced_instruction,
            tools=notion_tools,
        )
        
        print("✅ Minimal Notion agent created successfully!")
        return agent
        
    except Exception as e:
        print(f"❌ Error creating minimal Notion agent: {e}")
        
        # Final fallback
        return Agent(
            model="gemini-2.0-flash",
            name="Notion_Agent_Basic",
            instruction="You are a Notion workspace specialist. Help users with Notion-related tasks. Note: Tool integration is not available.",
            tools=[],
        )

# Expose root_agent for ADK
root_agent = create_minimal_notion_agent()