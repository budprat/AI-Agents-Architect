#!/usr/bin/env python3
"""
Minimal Working Notion Agent

This provides a working solution using the same pattern as the calculator agent.
No custom tool classes - just simple functions that work with ADK.
"""

import os
import sys
import json
import requests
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
            
            # Make actual Notion API call
            headers = {
                "Authorization": f"Bearer {api_key}",
                "Notion-Version": "2022-06-28",
                "Content-Type": "application/json"
            }
            
            search_data = {
                "query": query,
                "page_size": min(page_size, 100)
            }
            
            if filter_type:
                search_data["filter"] = {
                    "value": filter_type,
                    "property": "object"
                }
            
            response = requests.post(
                "https://api.notion.com/v1/search",
                headers=headers,
                json=search_data,
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                results = data.get("results", [])
                
                if not results:
                    return f"Searched Notion workspace for '{query}'. Found 0 results."
                
                result_text = f"Found {len(results)} result(s) for '{query}':\n\n"
                
                for i, item in enumerate(results[:5], 1):  # Show up to 5 results
                    title = "Untitled"
                    item_type = item.get("object", "unknown")
                    
                    if item_type == "page":
                        props = item.get("properties", {})
                        title_prop = props.get("title") or props.get("Name") or props.get("name")
                        if title_prop and isinstance(title_prop, dict):
                            title_array = title_prop.get("title", [])
                            if title_array and len(title_array) > 0:
                                title = title_array[0].get("plain_text", "Untitled")
                    elif item_type == "database":
                        title_array = item.get("title", [])
                        if title_array and len(title_array) > 0:
                            title = title_array[0].get("plain_text", "Untitled Database")
                    
                    result_text += f"{i}. {title} (ID: {item.get('id', 'unknown')}) - {item_type}\n"
                
                if len(results) > 5:
                    result_text += f"\n... and {len(results) - 5} more results."
                
                return result_text
            else:
                return f"Error searching Notion: HTTP {response.status_code} - {response.text[:200]}"
            
        except Exception as e:
            return f"Error searching Notion: {str(e)}"
    
    def notion_create_page(title: str, parent_id: str, content: str = "") -> str:
        """Create a new page in Notion"""
        try:
            api_key = os.getenv("NOTION_API_KEY")
            if not api_key:
                return f"Would create page '{title}' in parent {parent_id}. Note: Set NOTION_API_KEY for actual creation."
            
            # Make actual Notion API call
            headers = {
                "Authorization": f"Bearer {api_key}",
                "Notion-Version": "2022-06-28",
                "Content-Type": "application/json"
            }
            
            # Create page data
            page_data = {
                "parent": {"page_id": parent_id},
                "properties": {
                    "title": {
                        "title": [
                            {
                                "text": {
                                    "content": title
                                }
                            }
                        ]
                    }
                }
            }
            
            # Add content if provided
            if content:
                page_data["children"] = [
                    {
                        "object": "block",
                        "type": "paragraph",
                        "paragraph": {
                            "rich_text": [
                                {
                                    "type": "text",
                                    "text": {
                                        "content": content
                                    }
                                }
                            ]
                        }
                    }
                ]
            
            response = requests.post(
                "https://api.notion.com/v1/pages",
                headers=headers,
                json=page_data,
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                page_id = data.get("id", "unknown")
                return f"✅ Successfully created page '{title}' with ID: {page_id}"
            else:
                return f"Error creating page: HTTP {response.status_code} - {response.text[:200]}"
            
        except Exception as e:
            return f"Error creating page: {str(e)}"
    
    def notion_query_database(database_id: str, filter_json: Optional[str] = "{}", page_size: int = 10) -> str:
        """Query a Notion database"""
        try:
            api_key = os.getenv("NOTION_API_KEY")
            if not api_key:
                return f"Would query database {database_id}. Note: Set NOTION_API_KEY for actual results."
            
            # Make actual Notion API call
            headers = {
                "Authorization": f"Bearer {api_key}",
                "Notion-Version": "2022-06-28",
                "Content-Type": "application/json"
            }
            
            # Parse filter JSON
            try:
                filter_data = json.loads(filter_json) if filter_json != "{}" else {}
            except json.JSONDecodeError:
                return f"Error: Invalid filter JSON format: {filter_json}"
            
            query_data = {
                "page_size": min(page_size, 100)
            }
            
            if filter_data:
                query_data["filter"] = filter_data
            
            response = requests.post(
                f"https://api.notion.com/v1/databases/{database_id}/query",
                headers=headers,
                json=query_data,
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                results = data.get("results", [])
                
                if not results:
                    return f"Queried database {database_id}. Found 0 entries."
                
                result_text = f"Found {len(results)} entries in database {database_id}:\n\n"
                
                for i, entry in enumerate(results[:5], 1):  # Show up to 5 entries
                    props = entry.get("properties", {})
                    entry_info = f"{i}. "
                    
                    # Try to find a title or name property
                    title = "Untitled"
                    for prop_name, prop_value in props.items():
                        if prop_value.get("type") == "title" and prop_value.get("title"):
                            title_array = prop_value.get("title", [])
                            if title_array and len(title_array) > 0:
                                title = title_array[0].get("plain_text", "Untitled")
                                break
                    
                    entry_info += f"{title} (ID: {entry.get('id', 'unknown')[:8]}...)\n"
                    
                    # Show a few key properties
                    prop_count = 0
                    for prop_name, prop_value in props.items():
                        if prop_count >= 3:  # Limit to 3 properties per entry
                            break
                        prop_type = prop_value.get("type", "unknown")
                        
                        if prop_type == "rich_text" and prop_value.get("rich_text"):
                            text_content = prop_value["rich_text"][0].get("plain_text", "") if prop_value["rich_text"] else ""
                            if text_content:
                                entry_info += f"   {prop_name}: {text_content[:50]}...\n"
                                prop_count += 1
                        elif prop_type == "select" and prop_value.get("select"):
                            select_value = prop_value["select"].get("name", "")
                            if select_value:
                                entry_info += f"   {prop_name}: {select_value}\n"
                                prop_count += 1
                    
                    result_text += entry_info + "\n"
                
                if len(results) > 5:
                    result_text += f"... and {len(results) - 5} more entries."
                
                return result_text
            else:
                return f"Error querying database: HTTP {response.status_code} - {response.text[:200]}"
            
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