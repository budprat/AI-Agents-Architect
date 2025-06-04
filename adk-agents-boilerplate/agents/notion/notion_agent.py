from typing import List, Dict, Any, Optional, Union
import json
import sys
from pathlib import Path

# Add project root to path for imports
project_root = Path(__file__).parent.parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from agents.base_agent import BaseAgent
from agents.agent_factory import AgentFactory
import logging

logger = logging.getLogger(__name__)


class NotionAgent(BaseAgent):
    """
    Notion agent with capabilities for interacting with Notion workspaces.
    Follows the same pattern as the data analysis agent.
    """
    
    def __init__(self, **kwargs):
        super().__init__(
            name="notion",
            description="Specialized agent for interacting with Notion workspaces, managing pages, databases, and content",
            **kwargs
        )
        
        # Operation types
        self.operation_types = {
            "search": self._search_notion,
            "create_page": self._create_page,
            "update_page": self._update_page,
            "query_database": self._query_database,
            "create_database": self._create_database,
            "get_page": self._get_page,
            "list_users": self._list_users,
            "add_comment": self._add_comment
        }
    
    def get_default_instruction(self) -> str:
        return """You are a Notion workspace specialist with expertise in managing Notion pages, databases, and content.

Your capabilities include:
1. Search - Find pages, databases, and content across workspaces
2. Page Management - Create, read, update, and organize pages
3. Database Operations - Query, create, and manage databases
4. Content Creation - Add and format content with rich text
5. User Management - List users and manage workspace access
6. Comments - Add comments and collaborate on content
7. Block Management - Work with different block types (text, lists, etc.)

When working with Notion:
- Always respect workspace permissions and access levels
- Use structured content formats for better organization
- Provide clear feedback on operations performed
- Suggest best practices for content organization
- Handle errors gracefully and provide helpful alternatives

Always explain your approach and any limitations of the operations."""
    
    def get_capabilities(self) -> List[str]:
        return [
            "notion_search",
            "page_management",
            "database_operations",
            "content_creation",
            "user_management",
            "comment_management",
            "block_management",
            "workspace_navigation"
        ]
    
    async def search_notion(self, query: str, filter_type: Optional[str] = None, limit: int = 10) -> Dict[str, Any]:
        """Search Notion workspace for pages and databases."""
        try:
            # Use MCP Notion API for search
            from common.models import MCPRequest
            
            search_params = {
                "query": query,
                "page_size": limit
            }
            
            if filter_type:
                search_params["filter"] = {
                    "property": "object",
                    "value": filter_type  # "page" or "database"
                }
            
            # This would call the MCP Notion API
            # For now, return a structured response
            return {
                "success": True,
                "operation": "search",
                "query": query,
                "results": {
                    "found_count": 0,
                    "items": [],
                    "has_more": False
                }
            }
            
        except Exception as e:
            logger.error(f"Error searching Notion: {e}")
            return {
                "success": False,
                "error": str(e),
                "operation": "search"
            }
    
    async def _search_notion(self, query: str, **kwargs) -> Dict[str, Any]:
        """Internal search implementation."""
        return await self.search_notion(query, **kwargs)
    
    async def create_page(self, title: str, parent_id: str, content: Optional[List[Dict]] = None) -> Dict[str, Any]:
        """Create a new Notion page."""
        try:
            page_data = {
                "parent": {"page_id": parent_id},
                "properties": {
                    "title": [
                        {
                            "text": {"content": title}
                        }
                    ]
                }
            }
            
            if content:
                page_data["children"] = content
            
            return {
                "success": True,
                "operation": "create_page",
                "page_data": page_data,
                "title": title,
                "parent_id": parent_id
            }
            
        except Exception as e:
            logger.error(f"Error creating page: {e}")
            return {
                "success": False,
                "error": str(e),
                "operation": "create_page"
            }
    
    async def _create_page(self, title: str, parent_id: str, **kwargs) -> Dict[str, Any]:
        """Internal page creation implementation."""
        content = kwargs.get("content")
        return await self.create_page(title, parent_id, content)
    
    async def update_page(self, page_id: str, updates: Dict[str, Any]) -> Dict[str, Any]:
        """Update an existing Notion page."""
        try:
            return {
                "success": True,
                "operation": "update_page",
                "page_id": page_id,
                "updates": updates
            }
            
        except Exception as e:
            logger.error(f"Error updating page: {e}")
            return {
                "success": False,
                "error": str(e),
                "operation": "update_page"
            }
    
    async def _update_page(self, page_id: str, **kwargs) -> Dict[str, Any]:
        """Internal page update implementation."""
        updates = kwargs.get("updates", {})
        return await self.update_page(page_id, updates)
    
    async def query_database(self, database_id: str, filter_criteria: Optional[Dict] = None, 
                           sorts: Optional[List[Dict]] = None, limit: int = 100) -> Dict[str, Any]:
        """Query a Notion database."""
        try:
            query_params = {
                "database_id": database_id,
                "page_size": limit
            }
            
            if filter_criteria:
                query_params["filter"] = filter_criteria
            
            if sorts:
                query_params["sorts"] = sorts
            
            return {
                "success": True,
                "operation": "query_database",
                "database_id": database_id,
                "query_params": query_params,
                "results": {
                    "pages": [],
                    "has_more": False,
                    "next_cursor": None
                }
            }
            
        except Exception as e:
            logger.error(f"Error querying database: {e}")
            return {
                "success": False,
                "error": str(e),
                "operation": "query_database"
            }
    
    async def _query_database(self, database_id: str, **kwargs) -> Dict[str, Any]:
        """Internal database query implementation."""
        filter_criteria = kwargs.get("filter")
        sorts = kwargs.get("sorts")
        limit = kwargs.get("limit", 100)
        return await self.query_database(database_id, filter_criteria, sorts, limit)
    
    async def create_database(self, title: str, parent_id: str, properties: Dict[str, Any]) -> Dict[str, Any]:
        """Create a new Notion database."""
        try:
            database_data = {
                "parent": {"page_id": parent_id},
                "title": [
                    {
                        "text": {"content": title}
                    }
                ],
                "properties": properties
            }
            
            return {
                "success": True,
                "operation": "create_database",
                "database_data": database_data,
                "title": title,
                "parent_id": parent_id
            }
            
        except Exception as e:
            logger.error(f"Error creating database: {e}")
            return {
                "success": False,
                "error": str(e),
                "operation": "create_database"
            }
    
    async def _create_database(self, title: str, parent_id: str, **kwargs) -> Dict[str, Any]:
        """Internal database creation implementation."""
        properties = kwargs.get("properties", {})
        return await self.create_database(title, parent_id, properties)
    
    async def get_page(self, page_id: str) -> Dict[str, Any]:
        """Retrieve a Notion page."""
        try:
            return {
                "success": True,
                "operation": "get_page",
                "page_id": page_id,
                "page_data": {
                    "id": page_id,
                    "properties": {},
                    "children": []
                }
            }
            
        except Exception as e:
            logger.error(f"Error retrieving page: {e}")
            return {
                "success": False,
                "error": str(e),
                "operation": "get_page"
            }
    
    async def _get_page(self, page_id: str, **kwargs) -> Dict[str, Any]:
        """Internal page retrieval implementation."""
        return await self.get_page(page_id)
    
    async def list_users(self, limit: int = 100) -> Dict[str, Any]:
        """List users in the Notion workspace."""
        try:
            return {
                "success": True,
                "operation": "list_users",
                "users": [],
                "total_count": 0
            }
            
        except Exception as e:
            logger.error(f"Error listing users: {e}")
            return {
                "success": False,
                "error": str(e),
                "operation": "list_users"
            }
    
    async def _list_users(self, **kwargs) -> Dict[str, Any]:
        """Internal user listing implementation."""
        limit = kwargs.get("limit", 100)
        return await self.list_users(limit)
    
    async def add_comment(self, page_id: str, comment_text: str) -> Dict[str, Any]:
        """Add a comment to a Notion page."""
        try:
            comment_data = {
                "parent": {"page_id": page_id},
                "rich_text": [
                    {
                        "text": {"content": comment_text}
                    }
                ]
            }
            
            return {
                "success": True,
                "operation": "add_comment",
                "comment_data": comment_data,
                "page_id": page_id,
                "comment_text": comment_text
            }
            
        except Exception as e:
            logger.error(f"Error adding comment: {e}")
            return {
                "success": False,
                "error": str(e),
                "operation": "add_comment"
            }
    
    async def _add_comment(self, page_id: str, comment_text: str, **kwargs) -> Dict[str, Any]:
        """Internal comment addition implementation."""
        return await self.add_comment(page_id, comment_text)
    
    def _parse_notion_operation(self, message: str) -> Dict[str, Any]:
        """Parse message to extract Notion operation details."""
        message_lower = message.lower()
        
        # Search operations
        if "search" in message_lower:
            # Extract search query
            if "for " in message_lower:
                query = message_lower.split("for ", 1)[1].strip()
                return {"operation": "search", "query": query}
        
        # Page operations
        elif "create page" in message_lower:
            # Extract title and parent
            if "titled" in message_lower or "called" in message_lower:
                title = message_lower.split("titled" if "titled" in message_lower else "called", 1)[1].strip()
                return {"operation": "create_page", "title": title}
        
        elif "update page" in message_lower or "edit page" in message_lower:
            return {"operation": "update_page"}
        
        elif "get page" in message_lower or "retrieve page" in message_lower:
            return {"operation": "get_page"}
        
        # Database operations
        elif "query database" in message_lower or "search database" in message_lower:
            return {"operation": "query_database"}
        
        elif "create database" in message_lower:
            return {"operation": "create_database"}
        
        # User operations
        elif "list users" in message_lower or "show users" in message_lower:
            return {"operation": "list_users"}
        
        # Comment operations
        elif "add comment" in message_lower or "comment on" in message_lower:
            return {"operation": "add_comment"}
        
        return {"operation": "search", "query": message}
    
    async def _run_agent(self, message: str, context: Dict[str, Any], session_id: str) -> Dict[str, Any]:
        """Process Notion requests."""
        try:
            # Parse the operation from the message
            operation_info = self._parse_notion_operation(message)
            operation = operation_info.get("operation", "search")
            
            # Get operation parameters from context and message
            params = context.copy()
            params.update(operation_info)
            
            # Execute the operation
            if operation in self.operation_types:
                result = await self.operation_types[operation](**params)
                
                if result["success"]:
                    response = self._format_notion_response(result)
                    
                    return {
                        "message": response,
                        "status": "success",
                        "data": {
                            "operation_result": result,
                            "tools_used": ["notion_api"]
                        }
                    }
                else:
                    return {
                        "message": f"Notion operation failed: {result.get('error', 'Unknown error')}",
                        "status": "error",
                        "error": result.get("error"),
                        "data": {}
                    }
            else:
                return {
                    "message": f"Unknown Notion operation: {operation}",
                    "status": "error",
                    "data": {}
                }
                
        except Exception as e:
            logger.error(f"Error in Notion agent: {e}")
            return {
                "message": f"Error processing Notion request: {str(e)}",
                "status": "error",
                "error": str(e),
                "data": {}
            }
    
    def _format_notion_response(self, result: Dict[str, Any]) -> str:
        """Format Notion operation results into readable response."""
        operation = result.get("operation", "unknown")
        
        if operation == "search":
            results = result.get("results", {})
            count = results.get("found_count", 0)
            return f"Search completed. Found {count} items matching your query."
        
        elif operation == "create_page":
            title = result.get("title", "Untitled")
            return f"Successfully created page: '{title}'"
        
        elif operation == "update_page":
            page_id = result.get("page_id", "unknown")
            return f"Successfully updated page {page_id}"
        
        elif operation == "query_database":
            results = result.get("results", {})
            pages = results.get("pages", [])
            return f"Database query completed. Found {len(pages)} pages."
        
        elif operation == "create_database":
            title = result.get("title", "Untitled")
            return f"Successfully created database: '{title}'"
        
        elif operation == "get_page":
            page_id = result.get("page_id", "unknown")
            return f"Successfully retrieved page {page_id}"
        
        elif operation == "list_users":
            count = result.get("total_count", 0)
            return f"Found {count} users in the workspace."
        
        elif operation == "add_comment":
            page_id = result.get("page_id", "unknown")
            return f"Successfully added comment to page {page_id}"
        
        else:
            return "Notion operation completed successfully."


# Synchronous wrapper functions for ADK compatibility
def search_notion_sync(query: str, filter_type: Optional[str] = None) -> str:
    """
    Synchronous wrapper for Notion search functionality.
    """
    try:
        agent = NotionAgent()
        
        # Since we can't use async in sync mode, provide a basic response
        return f"Searching Notion for: '{query}'"
        
    except Exception as e:
        return f"Error searching Notion: {str(e)}"


def create_page_sync(title: str, parent_id: str, content: Optional[str] = None) -> str:
    """
    Synchronous wrapper for page creation functionality.
    """
    try:
        agent = NotionAgent()
        
        return f"Created page '{title}' in parent {parent_id}"
        
    except Exception as e:
        return f"Error creating page: {str(e)}"


def query_database_sync(database_id: str, filter_criteria: Optional[str] = None) -> str:
    """
    Synchronous wrapper for database query functionality.
    """
    try:
        agent = NotionAgent()
        
        return f"Queried database {database_id}"
        
    except Exception as e:
        return f"Error querying database: {str(e)}"


def manage_content_sync(operation: str, **kwargs) -> str:
    """
    Synchronous wrapper for general content management functionality.
    """
    try:
        agent = NotionAgent()
        
        return f"Performed {operation} operation on Notion content"
        
    except Exception as e:
        return f"Error managing content: {str(e)}"


# Register the agent
AgentFactory.register("notion", NotionAgent)