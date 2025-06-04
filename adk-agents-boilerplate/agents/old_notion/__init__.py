"""
Old Notion Agent Module (Preserved Version)

This module contains the original Notion workspace integration implementation
that was replaced with the MCP-based version. This is kept for reference
and potential fallback use.

Original capabilities included:
- Page management (create, read, update)
- Database operations (query, create, manage)
- Content creation and formatting
- User and workspace management
- Search and navigation

The agent followed the same architecture pattern as the data analysis agent.
"""

from .notion_agent import NotionAgent
from .agent_old import create_notion_agent

__all__ = [
    "NotionAgent",
    "create_notion_agent"
]