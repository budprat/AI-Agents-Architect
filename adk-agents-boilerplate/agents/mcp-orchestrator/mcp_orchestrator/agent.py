"""An AI agent that connects to MCP servers for extended capabilities"""

import logging
from typing import List, Dict, Any, Optional
from agents.base_agent import BaseAgent
from common.models import AgentResponse

import logging
import os



logger = logging.getLogger(__name__)


class McpOrchestratorAgent(BaseAgent):
    """MCP Orchestrator Agent - Orchestrate multiple MCP servers and tools"""
    
    def __init__(self):
        super().__init__()
        self.domain = "tool orchestration"
        self.emotional_tone = "professional"
        
        # Initialize tools
        # Initialize tool classes
        self.mcp_tool = MCPTool()
        
        
        
        
    
    def get_default_instruction(self) -> str:
        """Get the default instruction for this agent."""
        return """You are a tool orchestration expert designed to Orchestrate multiple MCP servers and tools.

Key characteristics:
- Domain: tool orchestration
- Tone: professional
- Output Format: json

You follow these guidelines:


You handle these core tasks:
- Connect to MCP servers
- Discover available tools
- Execute remote tools
- Aggregate results from multiple servers"""
    
    def get_capabilities(self) -> List[str]:
        """Get the list of capabilities."""
        return ['Connect to MCP servers', 'Discover available tools', 'Execute remote tools', 'Aggregate results from multiple servers', 'tool orchestration domain expertise', 'Professional communication style', 'Json output formatting']
    
    async def process_request(self, request: str, session_id: str) -> AgentResponse:
        """Process user request."""
        try:
            
            
            # Input validation
            
            
            # Process request through pipeline
            response = await self._process_pipeline(request, session_id)
            
            
            
            
            
            return response
            
        except Exception as e:
            logger.error(f"Error processing request: {str(e)}")
            
            return AgentResponse(
                message=f"I encountered an error: {str(e)}",
                success=False
            )
    
    async def _process_pipeline(self, request: str, session_id: str) -> AgentResponse:
        """Main processing pipeline."""
        # Pipeline: 
        
        
        
        # Core processing logic
        response_text = await self._generate_response(request)
        
        
        # Check for bias
        bias_check = self.check_bias(response_text)
        if bias_check["has_bias"]:
            logger.warning(f"Bias detected: {bias_check['bias_types']}")
            # Apply bias mitigation
            response_text = self._mitigate_bias(response_text, bias_check)
        
        
        
        # Apply emotional tone
        response_text = self.apply_emotional_tone(response_text, self.emotional_tone)
        
        
        # Format output
        formatted_response = self._format_output(response_text)
        
        return AgentResponse(
            message=formatted_response,
            success=True,
            data={
                "domain": self.domain,
                "tone": self.emotional_tone,
                
                
            }
        )
    
    async def _generate_response(self, request: str) -> str:
        """Generate response based on request and context."""
        # Domain-specific response generation
        prompt = f"""Domain: {self.domain}
Purpose: Orchestrate multiple MCP servers and tools

User Request: {request}


Generate a {self.emotional_tone} response that addresses the user's needs."""
        
        # In production, this would call the LLM
        # For now, return a placeholder that demonstrates the agent's configuration
        return f"As a tool orchestration agent with professional tone, I'm here to help with Orchestrate multiple MCP servers and tools. [Response would be generated here based on the request]"
    
    def _format_output(self, response: str) -> str:
        """Format output according to configured format."""
        
        # Convert to JSON format
        import json
        return json.dumps({
            "response": response,
            "metadata": {
                "agent": "MCP Orchestrator Agent",
                "domain": self.domain,
                "format": "json"
            }
        }, indent=2)
        
    
    
    
    
    # Tool implementations
    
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
    