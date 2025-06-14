"""An AI agent that helps with research by searching the web and managing documents"""

import logging
from typing import List, Dict, Any, Optional
from agents.base_agent import BaseAgent
from common.models import AgentResponse

from datetime import datetime
from typing import Dict, Any, List
import time


import logging
import os
import requests


logger = logging.getLogger(__name__)


class ResearchAssistantAgent(BaseAgent):
    """Research Assistant Agent - Help users find, analyze, and organize information from various sources"""
    
    def __init__(self):
        super().__init__()
        self.domain = "research and information gathering"
        self.emotional_tone = "professional"
        
        # Initialize tools
        # Initialize tool classes
        self.api_client = APIClient()
        
        
        self.conversation_memory = []
        self.entity_memory = {}
        
        
        self.metrics = {
            "total_requests": 0,
            "response_times": [],
            "error_count": 0
        }
        
    
    def get_default_instruction(self) -> str:
        """Get the default instruction for this agent."""
        return """You are a research and information gathering expert designed to Help users find, analyze, and organize information from various sources.

Key characteristics:
- Domain: research and information gathering
- Tone: professional
- Output Format: markdown

You follow these guidelines:
- Verify information from multiple sources
- Cite sources properly
- Respect intellectual property

You handle these core tasks:
- Search the web for information
- Read and analyze documents
- Summarize findings
- Organize research notes"""
    
    def get_capabilities(self) -> List[str]:
        """Get the list of capabilities."""
        return ['Search the web for information', 'Read and analyze documents', 'Summarize findings', 'Organize research notes', 'research and information gathering domain expertise', 'Professional communication style', 'Markdown output formatting']
    
    async def process_request(self, request: str, session_id: str) -> AgentResponse:
        """Process user request."""
        try:
            
            import time
            start_time = time.time()
            
            
            # Input validation
            
            
            # Process request through pipeline
            response = await self._process_pipeline(request, session_id)
            
            
            # Store in memory
            self.remember_conversation(request, "user")
            self.remember_conversation(response.message, "assistant")
            
            
            
            # Track metrics
            duration = time.time() - start_time
            self.track_request("process", duration, response.success)
            
            
            return response
            
        except Exception as e:
            logger.error(f"Error processing request: {str(e)}")
            
            self.metrics["error_count"] += 1
            
            return AgentResponse(
                message=f"I encountered an error: {str(e)}",
                success=False
            )
    
    async def _process_pipeline(self, request: str, session_id: str) -> AgentResponse:
        """Main processing pipeline."""
        # Pipeline: 
        
        
        # Retrieve relevant context
        context = self.recall_context(request, limit=3)
        
        
        # Core processing logic
        response_text = await self._generate_response(request, context)
        
        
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
                
                "context_used": len(context),
                
                
                "request_count": self.metrics["total_requests"] + 1
                
            }
        )
    
    async def _generate_response(self, request: str, context: List[Dict[str, Any]]) -> str:
        """Generate response based on request and context."""
        # Domain-specific response generation
        prompt = f"""Domain: {self.domain}
Purpose: Help users find, analyze, and organize information from various sources

User Request: {request}

Relevant Context: {context}


Generate a {self.emotional_tone} response that addresses the user's needs."""
        
        # In production, this would call the LLM
        # For now, return a placeholder that demonstrates the agent's configuration
        return f"As a research and information gathering agent with professional tone, I'm here to help with Help users find, analyze, and organize information from various sources. [Response would be generated here based on the request]"
    
    def _format_output(self, response: str) -> str:
        """Format output according to configured format."""
        
        # Default format
        return response
        
    
    
    # Module implementations
    
        def __init__(self):
            super().__init__()
            self.conversation_memory = []
            self.entity_memory = {}
            self.task_memory = {}
        
        def remember_conversation(self, message: str, role: str = "user"):
            """Store conversation in memory."""
            self.conversation_memory.append({
                "timestamp": datetime.now().isoformat(),
                "role": role,
                "message": message
            })
            
            # Keep only last 100 messages
            if len(self.conversation_memory) > 100:
                self.conversation_memory = self.conversation_memory[-100:]
        
        def recall_context(self, query: str, limit: int = 5) -> List[Dict[str, Any]]:
            """Recall relevant context from memory."""
            # Simple keyword matching - can be enhanced with embeddings
            relevant = []
            keywords = query.lower().split()
            
            for memory in reversed(self.conversation_memory):
                if any(kw in memory["message"].lower() for kw in keywords):
                    relevant.append(memory)
                    if len(relevant) >= limit:
                        break
            
            return relevant


        def __init__(self):
            super().__init__()
            self.metrics = {
                "total_requests": 0,
                "response_times": [],
                "error_count": 0,
                "user_satisfaction": []
            }
        
        def track_request(self, request_type: str, duration: float, success: bool = True):
            """Track request metrics."""
            self.metrics["total_requests"] += 1
            self.metrics["response_times"].append(duration)
            
            if not success:
                self.metrics["error_count"] += 1
        
        def get_analytics_summary(self) -> Dict[str, Any]:
            """Get analytics summary."""
            avg_response_time = sum(self.metrics["response_times"]) / len(self.metrics["response_times"]) if self.metrics["response_times"] else 0
            
            return {
                "total_requests": self.metrics["total_requests"],
                "average_response_time": avg_response_time,
                "error_rate": self.metrics["error_count"] / self.metrics["total_requests"] if self.metrics["total_requests"] > 0 else 0,
                "performance_rating": "good" if avg_response_time < 1.0 else "needs_improvement"
            }


        def validate_data(self, data: Any, schema: Dict[str, Any]) -> Dict[str, Any]:
            """Validate data against schema."""
            errors = []
            
            # Type validation
            for field, expected_type in schema.get("types", {}).items():
                if field in data:
                    if not isinstance(data[field], expected_type):
                        errors.append(f"{field} must be {expected_type.__name__}")
            
            # Required fields
            for required_field in schema.get("required", []):
                if required_field not in data:
                    errors.append(f"{required_field} is required")
            
            return {
                "valid": len(errors) == 0,
                "errors": errors,
                "data": data if not errors else None
            }
    
    
    
    # Tool implementations
    
    def search_web(query: str, max_results: int = 5) -> List[Dict[str, Any]]:
        """Search the web for information.
        
        Args:
            query: Search query
            max_results: Maximum number of results
            
        Returns:
            List of search results with title, url, and snippet
        """
        try:
            # Implementation depends on chosen search provider
            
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
            
        except Exception as e:
            logger.error(f"Web search error: {str(e)}")
            return []


    def read_file(file_path: str) -> str:
        """Read contents of a file.
        
        Args:
            file_path: Path to the file
            
        Returns:
            File contents as string
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        except Exception as e:
            logger.error(f"Error reading file {file_path}: {str(e)}")
            return f"Error: Could not read file - {str(e)}"

    def write_file(file_path: str, content: str) -> bool:
        """Write content to a file.
        
        Args:
            file_path: Path to the file
            content: Content to write
            
        Returns:
            True if successful, False otherwise
        """
        try:
            os.makedirs(os.path.dirname(file_path), exist_ok=True)
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            return True
        except Exception as e:
            logger.error(f"Error writing file {file_path}: {str(e)}")
            return False

    def list_files(directory: str, pattern: str = "*") -> List[str]:
        """List files in a directory.
        
        Args:
            directory: Directory path
            pattern: Glob pattern for filtering
            
        Returns:
            List of file paths
        """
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


    class APIClient:
        """Generic API client tool."""
        
        def __init__(self):
            self.base_url = "https://api.example.com"
            self.headers = {
                "Content-Type": "application/json",
                
                "Authorization": f"Bearer {os.getenv('API_TOKEN')}"
                
            }
            self.timeout = 60
        
        def make_request(
            self,
            method: str,
            endpoint: str,
            params: Optional[Dict] = None,
            data: Optional[Dict] = None
        ) -> Dict[str, Any]:
            """Make API request.
            
            Args:
                method: HTTP method
                endpoint: API endpoint
                params: URL parameters
                data: Request body data
                
            Returns:
                API response as dictionary
            """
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
            """Make GET request."""
            return self.make_request("GET", endpoint, params=params)
        
        def post(self, endpoint: str, data: Dict[str, Any]) -> Dict[str, Any]:
            """Make POST request."""
            return self.make_request("POST", endpoint, data=data)
    