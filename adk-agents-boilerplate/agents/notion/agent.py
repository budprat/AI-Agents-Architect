#!/usr/bin/env python3
"""
Notion Agent - Notion workspace management agent
Inherits from BaseAgent for consistency with the codebase architecture.
Uses MCP (Model Context Protocol) for Notion API integration.
"""

import json
import os
import sys
from pathlib import Path
from typing import Dict, Any, List

# Add parent directories to path
sys.path.append(str(Path(__file__).parent.parent.parent))

from agents.base_agent import BaseAgent
from google.adk.tools.mcp_tool.mcp_toolset import MCPToolset, StdioServerParameters
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class NotionAgent(BaseAgent):
    """Notion workspace management agent with MCP integration"""
    
    def __init__(self):
        # Set up Notion API key
        self.notion_api_key = os.getenv("NOTION_API_KEY", "")
        if not self.notion_api_key:
            print("Warning: NOTION_API_KEY is not set. The Notion agent may not function properly.")
        
        # Set up MCP headers for Notion
        self.notion_mcp_headers = json.dumps({
            "Authorization": f"Bearer {self.notion_api_key}",
            "Notion-Version": "2022-06-28"
        })
        
        # Create MCP toolset for Notion
        mcp_toolset = MCPToolset(
            connection_params=StdioServerParameters(
                command="npx",
                args=["-y", "@notionhq/notion-mcp-server"],
                env={"OPENAPI_MCP_HEADERS": self.notion_mcp_headers},
            )
        )
        
        # Initialize with MCP toolset
        super().__init__(
            name="notion",
            description="Notion workspace management agent with page creation, database queries, and content organization",
            model=os.getenv("DEFAULT_MODEL", "gemini-1.5-flash-latest"),
            tools=[mcp_toolset]
        )
    
    def get_default_instruction(self) -> str:
        """Get the default instruction for the Notion agent"""
        return """You are an advanced Notion workspace management specialist with comprehensive capabilities.

I help users manage their Notion workspace efficiently by:

1. **Page Management**: Create, update, retrieve, and organize pages
2. **Database Operations**: Query databases, update properties, create new databases
3. **Content Organization**: Structure content with blocks, create hierarchies
4. **Search & Discovery**: Search across the workspace, find specific content
5. **Comments & Collaboration**: Create and retrieve comments on pages and blocks
6. **User Management**: List users, retrieve user information

Key Capabilities:
- Create beautifully formatted pages with rich content blocks
- Query and filter databases with complex conditions
- Build page hierarchies and organize content
- Search across entire workspace
- Manage page properties and database schemas
- Handle collaborative features like comments
- Work with various content types (text, lists, headings, etc.)

Notion API Features I Can Access:
- Pages: Create, retrieve, update pages and their properties
- Databases: Create, query, update database schemas and entries
- Blocks: Create and manage content blocks (paragraphs, lists, etc.)
- Search: Search across pages and databases
- Users: List and retrieve user information
- Comments: Create and retrieve comments

Best Practices:
- Always verify parent pages or databases exist before creating children
- Use appropriate block types for content structure
- Provide clear titles and descriptions for pages
- Organize content hierarchically for easy navigation
- Use database filters effectively for queries
- Handle errors gracefully and provide helpful feedback

When helping users:
- Ask for clarification on page structure if needed
- Suggest organization patterns for their content
- Provide examples of effective Notion usage
- Explain any limitations or constraints
- Offer to create templates for repeated tasks"""
    
    def get_capabilities(self) -> List[str]:
        """Get the list of capabilities for this agent"""
        return [
            "Create and manage Notion pages",
            "Query and update databases",
            "Create content blocks (text, lists, headings)",
            "Search across workspace",
            "Manage page properties",
            "Create and retrieve comments",
            "List and manage users",
            "Build page hierarchies",
            "Create database schemas",
            "Filter and sort database queries",
            "Handle collaborative features",
            "Organize content effectively"
        ]


# Create instance for ADK compatibility
notion_agent_instance = NotionAgent()

# Expose root_agent for ADK
root_agent = notion_agent_instance.agent