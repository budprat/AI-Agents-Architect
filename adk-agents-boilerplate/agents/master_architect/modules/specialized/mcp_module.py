"""MCP (Model Context Protocol) Integration Module."""

import logging
from typing import Dict, Any, List
from agents.master_architect.modules.base_module import BaseModule

logger = logging.getLogger(__name__)


class MCPIntegrationModule(BaseModule):
    """Enable agents to connect to Model Context Protocol servers."""
    
    def __init__(self):
        super().__init__()
        self.name = "mcp_integration"
        self.description = "Connect to Model Context Protocol servers for extended capabilities"
        self.dependencies = ["httpx>=0.25.0", "websockets>=12.0", "pydantic>=2.0"]
        self.imports = ["httpx", "websockets", "asyncio", "json", "logging"]
    
    def generate_code(self, config: Dict[str, Any]) -> str:
        """Generate MCP integration code."""
        servers = config.get('servers', [])
        auto_connect = config.get('auto_connect', True)
        retry_policy = config.get('retry_policy', 'exponential')
        
        return f'''
    # MCP Integration Module
    
    async def _connect_mcp_servers(self):
        """Connect to configured MCP servers."""
        self.mcp_clients = {{}}
        servers = {servers}
        
        for server in servers:
            try:
                if server.get("transport") == "websocket":
                    await self._connect_mcp_websocket(server)
                else:
                    await self._connect_mcp_http(server)
                logger.info(f"Connected to MCP server: {{server['name']}}")
            except Exception as e:
                logger.error(f"Failed to connect to {{server['name']}}: {{str(e)}}")
                if not {auto_connect}:
                    raise
    
    async def _connect_mcp_http(self, server: Dict[str, Any]):
        """Connect to HTTP-based MCP server."""
        import httpx
        
        client = httpx.AsyncClient(
            base_url=server["url"],
            headers=server.get("headers", {{}}),
            timeout=server.get("timeout", 30.0)
        )
        
        # Test connection
        response = await client.get("/health")
        response.raise_for_status()
        
        self.mcp_clients[server["name"]] = {{
            "type": "http",
            "client": client,
            "server": server
        }}
    
    async def _connect_mcp_websocket(self, server: Dict[str, Any]):
        """Connect to WebSocket-based MCP server."""
        import websockets
        
        ws = await websockets.connect(
            server["url"],
            additional_headers=server.get("headers", {{}}),
            ping_interval=20,
            ping_timeout=10
        )
        
        # Send initial handshake
        await ws.send(json.dumps({{
            "jsonrpc": "2.0",
            "method": "initialize",
            "params": {{
                "protocolVersion": "1.0",
                "clientInfo": {{
                    "name": self.name,
                    "version": "1.0"
                }}
            }},
            "id": 1
        }}))
        
        # Wait for response
        response = json.loads(await ws.recv())
        if "error" in response:
            raise Exception(f"MCP handshake failed: {{response['error']}}")
        
        self.mcp_clients[server["name"]] = {{
            "type": "websocket",
            "client": ws,
            "server": server,
            "capabilities": response.get("result", {{}}).get("capabilities", {{}})
        }}
    
    async def call_mcp_tool(self, server_name: str, tool_name: str, arguments: Dict[str, Any]) -> Any:
        """Call a tool on an MCP server.
        
        Args:
            server_name: Name of the MCP server
            tool_name: Name of the tool to call
            arguments: Tool arguments
            
        Returns:
            Tool execution result
        """
        if server_name not in self.mcp_clients:
            raise ValueError(f"Unknown MCP server: {{server_name}}")
        
        client_info = self.mcp_clients[server_name]
        
        if client_info["type"] == "http":
            return await self._call_mcp_http_tool(client_info, tool_name, arguments)
        else:
            return await self._call_mcp_websocket_tool(client_info, tool_name, arguments)
    
    async def _call_mcp_http_tool(self, client_info: Dict, tool_name: str, arguments: Dict[str, Any]) -> Any:
        """Call tool via HTTP."""
        client = client_info["client"]
        
        response = await client.post(
            "/tools/call",
            json={{
                "name": tool_name,
                "arguments": arguments
            }}
        )
        response.raise_for_status()
        
        result = response.json()
        if "error" in result:
            raise Exception(f"MCP tool error: {{result['error']}}")
        
        return result.get("content", [])
    
    async def _call_mcp_websocket_tool(self, client_info: Dict, tool_name: str, arguments: Dict[str, Any]) -> Any:
        """Call tool via WebSocket."""
        ws = client_info["client"]
        
        # Send tool call request
        request_id = id(arguments)  # Simple ID generation
        await ws.send(json.dumps({{
            "jsonrpc": "2.0",
            "method": "tools/call",
            "params": {{
                "name": tool_name,
                "arguments": arguments
            }},
            "id": request_id
        }}))
        
        # Wait for response
        response = json.loads(await ws.recv())
        
        if response.get("id") != request_id:
            # Handle out-of-order responses
            # In production, implement proper request tracking
            logger.warning("Received out-of-order MCP response")
        
        if "error" in response:
            raise Exception(f"MCP tool error: {{response['error']}}")
        
        return response.get("result", {{}}).get("content", [])
    
    async def list_mcp_tools(self, server_name: str) -> List[Dict[str, Any]]:
        """List available tools on an MCP server.
        
        Args:
            server_name: Name of the MCP server
            
        Returns:
            List of available tools with their schemas
        """
        if server_name not in self.mcp_clients:
            return []
        
        client_info = self.mcp_clients[server_name]
        
        if client_info["type"] == "http":
            client = client_info["client"]
            response = await client.get("/tools")
            response.raise_for_status()
            return response.json().get("tools", [])
        else:
            ws = client_info["client"]
            request_id = "list_tools"
            
            await ws.send(json.dumps({{
                "jsonrpc": "2.0",
                "method": "tools/list",
                "params": {{}},
                "id": request_id
            }}))
            
            response = json.loads(await ws.recv())
            return response.get("result", {{}}).get("tools", [])
    
    async def close_mcp_connections(self):
        """Close all MCP connections."""
        for name, client_info in self.mcp_clients.items():
            try:
                if client_info["type"] == "http":
                    await client_info["client"].aclose()
                else:
                    await client_info["client"].close()
                logger.info(f"Closed MCP connection: {{name}}")
            except Exception as e:
                logger.error(f"Error closing MCP connection {{name}}: {{str(e)}}")
        
        self.mcp_clients.clear()
'''
    
    def generate_imports(self) -> List[str]:
        """Generate import statements."""
        return [
            "import httpx",
            "import websockets",
            "import asyncio",
            "import json",
            "from typing import Dict, Any, List"
        ]
    
    def get_initialization_code(self, config: Dict[str, Any]) -> str:
        """Generate initialization code."""
        if config.get('auto_connect', True):
            return """
        # Initialize MCP connections
        self.mcp_clients = {}
        asyncio.create_task(self._connect_mcp_servers())"""
        else:
            return """
        # Initialize MCP connections (manual connection required)
        self.mcp_clients = {}"""
    
    def validate_config(self, config: Dict[str, Any]) -> bool:
        """Validate MCP configuration."""
        servers = config.get('servers', [])
        
        if not isinstance(servers, list):
            logger.error("MCP servers must be a list")
            return False
        
        for server in servers:
            if not isinstance(server, dict):
                logger.error("Each MCP server must be a dictionary")
                return False
            
            if 'name' not in server or 'url' not in server:
                logger.error("MCP server must have 'name' and 'url' fields")
                return False
            
            # Validate URL format
            url = server['url']
            if not (url.startswith('http://') or url.startswith('https://') or 
                    url.startswith('ws://') or url.startswith('wss://')):
                logger.error(f"Invalid MCP server URL: {url}")
                return False
        
        return True