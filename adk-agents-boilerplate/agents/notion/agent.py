#!/usr/bin/env python3
"""
ADK-compatible Notion Agent with MCP Integration

This file exposes the notion agent as 'root_agent' for Google ADK's api_server.
Uses MCP (Model Context Protocol) for direct Notion API integration.
Usage: adk api_server agents/
"""

import json
import os
import sys
from pathlib import Path
from google.adk.agents.llm_agent import Agent
from google.adk.tools.mcp_tool.mcp_toolset import MCPToolset, StdioServerParameters
from dotenv import load_dotenv

# Add parent directories to path
sys.path.append(str(Path(__file__).parent.parent.parent))

# Load environment variables
load_dotenv()

# Import the prompt
from .prompt import NOTION_PROMPT

# ---- MCP Library ----
# https://github.com/modelcontextprotocol/servers
# https://smithery.ai/

# ---- Notion -----
# https://developers.notion.com/docs/mcp
# https://github.com/makenotion/notion-mcp-server
# https://github.com/makenotion/notion-mcp-server/blob/main/scripts/notion-openapi.json

NOTION_API_KEY = os.getenv("NOTION_API_KEY")
if NOTION_API_KEY is None:
    print("Warning: NOTION_API_KEY is not set. The Notion agent may not function properly.")
    NOTION_API_KEY = "dummy_key"  # Fallback to prevent errors

NOTION_MCP_HEADERS = json.dumps(
    {"Authorization": f"Bearer {NOTION_API_KEY}", "Notion-Version": "2022-06-28"}
)

def create_notion_agent():
    """Create a Notion agent with MCP integration"""
    try:
        return Agent(
            model="gemini-2.0-flash",
            name="Notion_Agent",
            instruction=NOTION_PROMPT,
            tools=[
                MCPToolset(
                    connection_params=StdioServerParameters(
                        command="npx",
                        args=["-y", "@notionhq/notion-mcp-server"],
                        env={"OPENAPI_MCP_HEADERS": NOTION_MCP_HEADERS},
                    )
                ),
            ],
        )
    except Exception as e:
        print(f"Error creating MCP Notion agent: {e}")
        # Fallback to basic agent without MCP
        return Agent(
            model="gemini-2.0-flash",
            name="Notion_Agent_Basic",
            instruction="You are a Notion workspace specialist. Help users with Notion-related tasks. Note: MCP integration is not available.",
            tools=[],
        )

# Import alternative implementations
try:
    from .agent_minimal import create_minimal_notion_agent
    print("✅ Using minimal Notion agent (function-based tools)")
    root_agent = create_minimal_notion_agent()
except Exception as e:
    print(f"❌ Minimal agent failed: {e}")
    try:
        from .agent_simple import create_simple_notion_agent
        print("✅ Using simple Notion agent (bypasses MCP schema issues)")
        root_agent = create_simple_notion_agent()
    except Exception as e2:
        print(f"❌ Simple agent also failed: {e2}")
        # Fallback to original (will have MCP issues but at least loads)
        root_agent = create_notion_agent()