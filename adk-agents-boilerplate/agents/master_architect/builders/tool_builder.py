"""Tool generation builder for Master Architect."""

import logging
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from jinja2 import Template
from agents.master_architect.models import AgentDesignSpec

logger = logging.getLogger(__name__)


@dataclass
class ToolDefinition:
    """Definition for a tool that an agent can use."""
    name: str
    description: str
    parameters: Dict[str, Any]
    implementation: str
    imports: List[str] = field(default_factory=list)
    dependencies: List[str] = field(default_factory=list)
    
    
class ToolBuilder:
    """Generates tool implementations for agents."""
    
    def __init__(self):
        self._setup_tool_templates()
        
    def _setup_tool_templates(self):
        """Set up tool templates."""
        # Web Search Tool Template
        self.web_search_template = Template("""
def search_web(query: str, max_results: int = 5) -> List[Dict[str, Any]]:
    \"\"\"Search the web for information.
    
    Args:
        query: Search query
        max_results: Maximum number of results
        
    Returns:
        List of search results with title, url, and snippet
    \"\"\"
    try:
        # Implementation depends on chosen search provider
        {% if provider == "serper" %}
        import requests
        response = requests.post(
            "https://google.serper.dev/search",
            headers={"X-API-KEY": os.getenv("SERPER_API_KEY")},
            json={"q": query, "num": max_results}
        )
        results = response.json().get("organic", [])
        return [
            {
                "title": r.get("title"),
                "url": r.get("link"),
                "snippet": r.get("snippet")
            }
            for r in results[:max_results]
        ]
        {% elif provider == "tavily" %}
        from tavily import TavilyClient
        client = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))
        response = client.search(query, max_results=max_results)
        return [
            {
                "title": r.get("title"),
                "url": r.get("url"),
                "snippet": r.get("content")
            }
            for r in response.get("results", [])
        ]
        {% else %}
        # Default Google Custom Search
        from googleapiclient.discovery import build
        service = build("customsearch", "v1", developerKey=os.getenv("GOOGLE_API_KEY"))
        result = service.cse().list(q=query, cx=os.getenv("GOOGLE_CSE_ID"), num=max_results).execute()
        return [
            {
                "title": item.get("title"),
                "url": item.get("link"),
                "snippet": item.get("snippet")
            }
            for item in result.get("items", [])
        ]
        {% endif %}
    except Exception as e:
        logger.error(f"Web search error: {str(e)}")
        return []
""")

        # File Management Tool Template
        self.file_management_template = Template("""
def read_file(file_path: str) -> str:
    \"\"\"Read contents of a file.
    
    Args:
        file_path: Path to the file
        
    Returns:
        File contents as string
    \"\"\"
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()
    except Exception as e:
        logger.error(f"Error reading file {file_path}: {str(e)}")
        return f"Error: Could not read file - {str(e)}"

def write_file(file_path: str, content: str) -> bool:
    \"\"\"Write content to a file.
    
    Args:
        file_path: Path to the file
        content: Content to write
        
    Returns:
        True if successful, False otherwise
    \"\"\"
    try:
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        return True
    except Exception as e:
        logger.error(f"Error writing file {file_path}: {str(e)}")
        return False

def list_files(directory: str, pattern: str = "*") -> List[str]:
    \"\"\"List files in a directory.
    
    Args:
        directory: Directory path
        pattern: Glob pattern for filtering
        
    Returns:
        List of file paths
    \"\"\"
    try:
        from pathlib import Path
        import glob
        
        path = Path(directory)
        if not path.exists():
            return []
            
        files = []
        for file_path in path.glob(pattern):
            if file_path.is_file():
                files.append(str(file_path))
        return files
    except Exception as e:
        logger.error(f"Error listing files in {directory}: {str(e)}")
        return []
""")

        # Database Tool Template
        self.database_template = Template("""
class DatabaseTool:
    \"\"\"Database operations tool.\"\"\"
    
    def __init__(self):
        self.connection_string = os.getenv("DATABASE_URL")
        self._connection = None
    
    def connect(self):
        \"\"\"Establish database connection.\"\"\"
        {% if db_type == "postgresql" %}
        import psycopg2
        self._connection = psycopg2.connect(self.connection_string)
        {% elif db_type == "mysql" %}
        import mysql.connector
        self._connection = mysql.connector.connect(self.connection_string)
        {% elif db_type == "sqlite" %}
        import sqlite3
        self._connection = sqlite3.connect(self.connection_string or "agent.db")
        {% endif %}
    
    def execute_query(self, query: str, params: Optional[tuple] = None) -> List[Dict[str, Any]]:
        \"\"\"Execute a database query.
        
        Args:
            query: SQL query
            params: Query parameters
            
        Returns:
            Query results as list of dictionaries
        \"\"\"
        try:
            if not self._connection:
                self.connect()
                
            cursor = self._connection.cursor()
            cursor.execute(query, params or ())
            
            # Fetch column names
            columns = [desc[0] for desc in cursor.description] if cursor.description else []
            
            # Fetch results
            results = []
            for row in cursor.fetchall():
                results.append(dict(zip(columns, row)))
                
            return results
        except Exception as e:
            logger.error(f"Database query error: {str(e)}")
            return []
    
    def close(self):
        \"\"\"Close database connection.\"\"\"
        if self._connection:
            self._connection.close()
            self._connection = None
""")

        # API Client Tool Template
        self.api_client_template = Template("""
class APIClient:
    \"\"\"Generic API client tool.\"\"\"
    
    def __init__(self):
        self.base_url = "{{ base_url }}"
        self.headers = {
            "Content-Type": "application/json",
            {% if auth_type == "bearer" %}
            "Authorization": f"Bearer {os.getenv('API_TOKEN')}"
            {% elif auth_type == "api_key" %}
            "X-API-Key": os.getenv("API_KEY")
            {% endif %}
        }
        self.timeout = {{ timeout|default(30) }}
    
    def make_request(
        self,
        method: str,
        endpoint: str,
        params: Optional[Dict] = None,
        data: Optional[Dict] = None
    ) -> Dict[str, Any]:
        \"\"\"Make API request.
        
        Args:
            method: HTTP method
            endpoint: API endpoint
            params: URL parameters
            data: Request body data
            
        Returns:
            API response as dictionary
        \"\"\"
        import requests
        
        try:
            url = f"{self.base_url}/{endpoint.lstrip('/')}"
            
            response = requests.request(
                method=method,
                url=url,
                headers=self.headers,
                params=params,
                json=data,
                timeout=self.timeout
            )
            
            response.raise_for_status()
            return response.json()
            
        except requests.exceptions.RequestException as e:
            logger.error(f"API request error: {str(e)}")
            return {"error": str(e)}
    
    def get(self, endpoint: str, params: Optional[Dict] = None) -> Dict[str, Any]:
        \"\"\"Make GET request.\"\"\"
        return self.make_request("GET", endpoint, params=params)
    
    def post(self, endpoint: str, data: Dict[str, Any]) -> Dict[str, Any]:
        \"\"\"Make POST request.\"\"\"
        return self.make_request("POST", endpoint, data=data)
""")

        # MCP Integration Tool Template
        self.mcp_template = Template("""
class MCPTool:
    \"\"\"Model Context Protocol integration tool.\"\"\"
    
    def __init__(self):
        self.servers = {{ servers }}
        self.clients = {}
        self._connect_to_servers()
    
    def _connect_to_servers(self):
        \"\"\"Connect to MCP servers.\"\"\"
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
        \"\"\"Call a tool on an MCP server.
        
        Args:
            server_name: Name of the MCP server
            tool_name: Name of the tool to call
            parameters: Tool parameters
            
        Returns:
            Tool execution result
        \"\"\"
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
        \"\"\"List available tools on a server.\"\"\"
        if server_name not in self.clients:
            return []
        
        try:
            response = self.clients[server_name].get("/tools")
            response.raise_for_status()
            return response.json().get("tools", [])
        except Exception as e:
            logger.error(f"Error listing tools: {str(e)}")
            return []
""")
    
    def generate_tool_definitions(self, spec: AgentDesignSpec) -> List[ToolDefinition]:
        """Generate tool definitions based on agent requirements."""
        tools = []
        
        # Web Search Tool
        if "web_search" in spec.tools_required:
            provider = spec.tool_config.get("search_provider", "serper")
            tools.append(ToolDefinition(
                name="search_web",
                description="Search the web for information",
                parameters={
                    "query": {"type": "string", "description": "Search query"},
                    "max_results": {"type": "integer", "description": "Maximum results", "default": 5}
                },
                implementation=self.web_search_template.render(provider=provider),
                imports=["os", "logging"] + self._get_search_imports(provider),
                dependencies=self._get_search_dependencies(provider)
            ))
        
        # File Management Tools
        if "file_management" in spec.tools_required:
            tools.append(ToolDefinition(
                name="file_operations",
                description="Read, write, and list files",
                parameters={},
                implementation=self.file_management_template.render(),
                imports=["os", "logging"],
                dependencies=[]
            ))
        
        # Database Tool
        if "database" in spec.tools_required:
            db_type = spec.tool_config.get("database_type", "sqlite")
            tools.append(ToolDefinition(
                name="database_tool",
                description="Execute database queries",
                parameters={},
                implementation=self.database_template.render(db_type=db_type),
                imports=["os", "logging"],
                dependencies=self._get_db_dependencies(db_type)
            ))
        
        # API Client Tool
        if "api_client" in spec.tools_required:
            api_config = spec.tool_config.get("api_config", {})
            tools.append(ToolDefinition(
                name="api_client",
                description="Make HTTP API requests",
                parameters={},
                implementation=self.api_client_template.render(**api_config),
                imports=["os", "logging"],
                dependencies=["requests"]
            ))
        
        # MCP Integration
        if spec.mcp_servers:
            tools.append(ToolDefinition(
                name="mcp_tool",
                description="Interact with MCP servers",
                parameters={},
                implementation=self.mcp_template.render(servers=spec.mcp_servers),
                imports=["os", "logging"],
                dependencies=["httpx"]
            ))
        
        return tools
    
    def _get_search_imports(self, provider: str) -> List[str]:
        """Get imports for search provider."""
        if provider == "serper":
            return ["requests"]
        elif provider == "tavily":
            return []  # tavily imports itself
        else:
            return []  # google imports itself
    
    def _get_search_dependencies(self, provider: str) -> List[str]:
        """Get dependencies for search provider."""
        if provider == "serper":
            return ["requests"]
        elif provider == "tavily":
            return ["tavily-python"]
        else:
            return ["google-api-python-client"]
    
    def _get_db_dependencies(self, db_type: str) -> List[str]:
        """Get database dependencies."""
        if db_type == "postgresql":
            return ["psycopg2-binary"]
        elif db_type == "mysql":
            return ["mysql-connector-python"]
        else:
            return []  # sqlite is built-in
    
    def generate_tool_imports(self, tools: List[ToolDefinition]) -> str:
        """Generate import statements for tools."""
        imports = set()
        for tool in tools:
            imports.update(tool.imports)
        
        return "\n".join(f"import {imp}" for imp in sorted(imports))
    
    def generate_tool_initialization(self, tools: List[ToolDefinition]) -> str:
        """Generate tool initialization code."""
        init_code = []
        
        # Check if any tools need class initialization
        class_tools = [t for t in tools if "class" in t.implementation]
        
        if class_tools:
            init_code.append("# Initialize tool classes")
            for tool in class_tools:
                class_name = self._extract_class_name(tool.implementation)
                if class_name:
                    init_code.append(f"self.{tool.name} = {class_name}()")
        
        return "\n        ".join(init_code)
    
    def _extract_class_name(self, implementation: str) -> Optional[str]:
        """Extract class name from implementation."""
        import re
        match = re.search(r'class\s+(\w+)', implementation)
        return match.group(1) if match else None