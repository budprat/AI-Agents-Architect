"""An AI agent that analyzes data from databases"""

import logging
from typing import List, Dict, Any, Optional
from agents.base_agent import BaseAgent
from common.models import AgentResponse

from typing import Dict, Any, List
import time


import logging
import os


logger = logging.getLogger(__name__)


class DataAnalystAgent(BaseAgent):
    """Data Analyst Agent - Query databases and analyze data patterns"""
    
    def __init__(self):
        super().__init__()
        self.domain = "data analysis"
        self.emotional_tone = "professional"
        
        # Initialize tools
        # Initialize tool classes
        self.database_tool = DatabaseTool()
        
        
        
        self.metrics = {
            "total_requests": 0,
            "response_times": [],
            "error_count": 0
        }
        
    
    def get_default_instruction(self) -> str:
        """Get the default instruction for this agent."""
        return """You are a data analysis expert designed to Query databases and analyze data patterns.

Key characteristics:
- Domain: data analysis
- Tone: professional
- Output Format: json

You follow these guidelines:


You handle these core tasks:
"""
    
    def get_capabilities(self) -> List[str]:
        """Get the list of capabilities."""
        return ['data analysis domain expertise', 'Professional communication style', 'Json output formatting']
    
    async def process_request(self, request: str, session_id: str) -> AgentResponse:
        """Process user request."""
        try:
            
            import time
            start_time = time.time()
            
            
            # Input validation
            
            
            # Process request through pipeline
            response = await self._process_pipeline(request, session_id)
            
            
            
            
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
                
                
                "request_count": self.metrics["total_requests"] + 1
                
            }
        )
    
    async def _generate_response(self, request: str) -> str:
        """Generate response based on request and context."""
        # Domain-specific response generation
        prompt = f"""Domain: {self.domain}
Purpose: Query databases and analyze data patterns

User Request: {request}


Generate a {self.emotional_tone} response that addresses the user's needs."""
        
        # In production, this would call the LLM
        # For now, return a placeholder that demonstrates the agent's configuration
        return f"As a data analysis agent with professional tone, I'm here to help with Query databases and analyze data patterns. [Response would be generated here based on the request]"
    
    def _format_output(self, response: str) -> str:
        """Format output according to configured format."""
        
        # Convert to JSON format
        import json
        return json.dumps({
            "response": response,
            "metadata": {
                "agent": "Data Analyst Agent",
                "domain": self.domain,
                "format": "json"
            }
        }, indent=2)
        
    
    
    # Module implementations
    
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


    class DatabaseTool:
        """Database operations tool."""
        
        def __init__(self):
            self.connection_string = os.getenv("DATABASE_URL")
            self._connection = None
        
        def connect(self):
            """Establish database connection."""
            
            import psycopg2
            self._connection = psycopg2.connect(self.connection_string)
            
        
        def execute_query(self, query: str, params: Optional[tuple] = None) -> List[Dict[str, Any]]:
            """Execute a database query.
            
            Args:
                query: SQL query
                params: Query parameters
                
            Returns:
                Query results as list of dictionaries
            """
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
            """Close database connection."""
            if self._connection:
                self._connection.close()
                self._connection = None
    