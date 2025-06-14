"""Interact with MCP servers"""

import os
import logging


logger = logging.getLogger(__name__)


class MCPTool:
    """Model Context Protocol integration tool."""
    
    def __init__(self):
        self.servers = [{'name': 'code-server', 'url': 'http://localhost:3000/mcp', 'transport': 'http', 'headers': {'Authorization': 'Bearer test-token'}}, {'name': 'data-server', 'url': 'ws://localhost:3001/mcp', 'transport': 'websocket'}]
        self.clients = {}
        self._connect_to_servers()
    
    def _connect_to_servers(self):
        """Connect to MCP servers."""
        import httpx
        
        for server in self.servers:
            try:
                self.clients[server["name"]] = httpx.Client(
                    base_url=server["url"],
                    headers=server.get("headers", {})
                )
                logger.info(f"Connected to MCP server: {server['name']}")
            except Exception as e:
                logger.error(f"Failed to connect to {server['name']}: {str(e)}")
    
    def call_tool(
        self,
        server_name: str,
        tool_name: str,
        parameters: Dict[str, Any]
    ) -> Any:
        """Call a tool on an MCP server.
        
        Args:
            server_name: Name of the MCP server
            tool_name: Name of the tool to call
            parameters: Tool parameters
            
        Returns:
            Tool execution result
        """
        if server_name not in self.clients:
            return {"error": f"Unknown server: {server_name}"}
        
        try:
            response = self.clients[server_name].post(
                "/tools/invoke",
                json={
                    "tool": tool_name,
                    "parameters": parameters
                }
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            logger.error(f"MCP tool call error: {str(e)}")
            return {"error": str(e)}
    
    def list_tools(self, server_name: str) -> List[Dict[str, Any]]:
        """List available tools on a server."""
        if server_name not in self.clients:
            return []
        
        try:
            response = self.clients[server_name].get("/tools")
            response.raise_for_status()
            return response.json().get("tools", [])
        except Exception as e:
            logger.error(f"Error listing tools: {str(e)}")
            return []