#!/usr/bin/env python3
"""
Standalone A2A Agent Runner
Runs agents with A2A protocol without requiring Google ADK installation.
"""

import asyncio
import argparse
import logging
import os
import sys
from pathlib import Path
from typing import Dict, Any, Optional
import uvicorn
from datetime import datetime
import uuid

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO"),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


# Service stubs that indicate functionality not supported
class UnsupportedArtifactService:
    """Artifact service stub that returns proper error messages."""
    def __init__(self):
        logger.warning("ArtifactService: Functionality Not Supported - Google ADK required for artifact management")
    
    def create_artifact(self, content: str, mime_type: str = "text/plain"):
        logger.error("ArtifactService.create_artifact: Functionality Not Supported - Google ADK required")
        raise NotImplementedError("Artifact creation requires Google ADK. Please use the full ADK implementation.")
    
    def get_artifact(self, artifact_id: str):
        logger.error("ArtifactService.get_artifact: Functionality Not Supported - Google ADK required")
        raise NotImplementedError("Artifact retrieval requires Google ADK. Please use the full ADK implementation.")


class UnsupportedSessionService:
    """Session service stub that returns proper error messages."""
    def __init__(self):
        logger.warning("SessionService: Functionality Not Supported - Google ADK required for session management")
    
    def create_session(self, session_id: Optional[str] = None):
        logger.error("SessionService.create_session: Functionality Not Supported - Google ADK required")
        raise NotImplementedError("Session management requires Google ADK. Please use the full ADK implementation.")
    
    def get_session(self, session_id: str):
        logger.error("SessionService.get_session: Functionality Not Supported - Google ADK required")
        raise NotImplementedError("Session retrieval requires Google ADK. Please use the full ADK implementation.")
    
    def update_session(self, session_id: str, message: Dict):
        logger.error("SessionService.update_session: Functionality Not Supported - Google ADK required")
        raise NotImplementedError("Session updates require Google ADK. Please use the full ADK implementation.")


class UnsupportedADKAgent:
    """ADK Agent stub that returns proper error messages."""
    def __init__(self, name: str, instruction: str):
        self.name = name
        self.instruction = instruction
        logger.warning(f"ADKAgent ({name}): Functionality Not Supported - Google ADK required for agent execution")
    
    async def run(self, message: str, session_id: Optional[str] = None) -> str:
        logger.error(f"ADKAgent.run ({self.name}): Functionality Not Supported - Google ADK required")
        return f"Error: Agent functionality not supported without Google ADK. This is a standalone stub that requires the full ADK implementation to process: {message}"


# Create a standalone base agent
class StandaloneBaseAgent:
    """Base agent that works without Google ADK."""
    
    def __init__(self, name: str, description: str, **kwargs):
        self.name = name
        self.description = description
        self.instruction = kwargs.get('instruction', '')
        
        # Unsupported services - will log warnings
        self.artifact_service = UnsupportedArtifactService()
        self.session_service = UnsupportedSessionService()
        
        # Create unsupported agent stub
        self.agent = UnsupportedADKAgent(name, self.instruction)
        
        logger.info(f"Created standalone agent: {name}")
    
    def get_capabilities(self):
        """Return agent capabilities."""
        return ["text_processing", "task_execution"]
    
    def get_default_instruction(self):
        """Return default instruction."""
        return f"You are a {self.name} agent."
    
    async def process_request(self, request):
        """Process a request."""
        try:
            message = request.message
            context = request.context
            
            # Simple processing
            response = await self.agent.run(message)
            
            return type('Response', (), {
                'message': response,
                'status': 'success',
                'data': {}
            })()
        except Exception as e:
            logger.error(f"Error processing request: {e}")
            return type('Response', (), {
                'message': f"Error: {str(e)}",
                'status': 'error',
                'data': {}
            })()


# Import A2A protocol server
try:
    from common.a2a_protocol_server import A2AProtocolServer
except ImportError:
    logger.error("A2A Protocol Server not found, creating minimal version")
    
    # Create minimal A2A server
    from fastapi import FastAPI, HTTPException
    from fastapi.responses import JSONResponse, StreamingResponse
    from pydantic import BaseModel
    from typing import List, Optional
    import json
    
    class MessagePart(BaseModel):
        contentType: str = "text"
        content: str
    
    class Message(BaseModel):
        parts: List[MessagePart]
        metadata: Dict[str, Any] = {}
    
    class MessageRequest(BaseModel):
        message: Message
        session_id: Optional[str] = None
    
    class A2AProtocolServer:
        """Minimal A2A Protocol Server implementation."""
        
        def __init__(self, agent):
            self.agent = agent
            self.port = 8000
            self.app = FastAPI(
                title=f"{agent.name} A2A Agent",
                description=agent.description,
                version="1.0.0"
            )
            self.tasks = {}
            self._setup_routes()
        
        def _setup_routes(self):
            @self.app.get("/")
            async def root():
                return {
                    "name": self.agent.name,
                    "description": self.agent.description,
                    "protocol": "a2a",
                    "endpoints": {
                        "message_send": "/message/send",
                        "message_stream": "/message/stream",
                        "task_get": "/tasks/get",
                        "task_cancel": "/tasks/cancel"
                    }
                }
            
            @self.app.get("/health")
            async def health():
                return {"status": "healthy", "agent": self.agent.name}
            
            @self.app.post("/message/send")
            async def message_send(request: dict):
                try:
                    # Extract message from JSON-RPC request
                    if "params" in request:
                        params = request["params"]
                        message_data = params.get("message", {})
                        message_parts = message_data.get("parts", [])
                        
                        if message_parts:
                            message_text = message_parts[0].get("content", "")
                        else:
                            message_text = ""
                        
                        session_id = params.get("session_id")
                    else:
                        message_text = request.get("message", "")
                        session_id = request.get("session_id")
                    
                    # Create task
                    task_id = str(uuid.uuid4())
                    task = {
                        "id": task_id,
                        "status": "running",
                        "created_at": datetime.now().isoformat(),
                        "updated_at": datetime.now().isoformat()
                    }
                    self.tasks[task_id] = task
                    
                    # Process with agent
                    agent_request = type('Request', (), {
                        'message': message_text,
                        'context': {}
                    })()
                    
                    response = await self.agent.process_request(agent_request)
                    
                    # Update task
                    task["status"] = "completed"
                    task["response"] = {
                        "parts": [{
                            "contentType": "text",
                            "content": response.message
                        }]
                    }
                    task["updated_at"] = datetime.now().isoformat()
                    
                    # Return JSON-RPC response
                    return {
                        "jsonrpc": "2.0",
                        "id": request.get("id", "1"),
                        "result": {
                            "task": task,
                            "message": {
                                "parts": [{
                                    "contentType": "text",
                                    "content": response.message
                                }]
                            }
                        }
                    }
                
                except Exception as e:
                    logger.error(f"Error in message_send: {e}")
                    return {
                        "jsonrpc": "2.0",
                        "id": request.get("id", "1"),
                        "error": {
                            "code": -32603,
                            "message": str(e)
                        }
                    }
            
            @self.app.get("/tasks/get")
            async def task_get(task_id: str):
                if task_id in self.tasks:
                    return {
                        "jsonrpc": "2.0",
                        "id": "1",
                        "result": {
                            "task": self.tasks[task_id]
                        }
                    }
                else:
                    raise HTTPException(status_code=404, detail="Task not found")
        
        async def run(self, host: str = "0.0.0.0"):
            """Run the A2A server."""
            config = uvicorn.Config(
                self.app, 
                host=host, 
                port=self.port,
                log_level="info"
            )
            server = uvicorn.Server(config)
            await server.serve()


# Create agent implementations
def create_calculator_agent():
    """Create calculator agent."""
    
    class CalculatorAgent(StandaloneBaseAgent):
        def __init__(self):
            super().__init__(
                name="calculator",
                description="Mathematical calculation agent"
            )
        
        def get_capabilities(self):
            return ["arithmetic", "algebra", "calculus"]
        
        async def process_request(self, request):
            try:
                message = request.message
                
                # Log that real calculation functionality is not supported
                logger.error(f"Calculator Agent: Functionality Not Supported - Real calculations require Google ADK implementation")
                
                # Return error message instead of mock calculation
                response = (
                    "Error: Calculator functionality not supported in standalone mode. "
                    "This agent requires Google ADK for actual mathematical calculations. "
                    f"Unable to process: {message}"
                )
                
                return type('Response', (), {
                    'message': response,
                    'status': 'error',
                    'data': {'error': 'functionality_not_supported'}
                })()
            except Exception as e:
                logger.error(f"Calculator agent error: {str(e)}")
                return type('Response', (), {
                    'message': f"Calculator agent error: {str(e)}",
                    'status': 'error',
                    'data': {}
                })()
    
    return CalculatorAgent()


def create_weather_agent():
    """Create weather agent."""
    
    class WeatherAgent(StandaloneBaseAgent):
        def __init__(self):
            super().__init__(
                name="weather",
                description="Weather information agent"
            )
        
        def get_capabilities(self):
            return ["current_weather", "forecast", "alerts"]
        
        async def process_request(self, request):
            try:
                message = request.message
                
                # Log that real weather functionality is not supported
                logger.error(f"Weather Agent: Functionality Not Supported - Real weather data requires API keys and Google ADK")
                
                # Return error message instead of mock weather data
                response = (
                    "Error: Weather functionality not supported in standalone mode. "
                    "This agent requires OpenWeatherMap API key and Google ADK for actual weather data. "
                    f"Unable to retrieve weather for: {message}"
                )
                
                return type('Response', (), {
                    'message': response,
                    'status': 'error',
                    'data': {'error': 'functionality_not_supported', 'required': 'OPENWEATHERMAP_API_KEY'}
                })()
            except Exception as e:
                logger.error(f"Weather agent error: {str(e)}")
                return type('Response', (), {
                    'message': f"Weather agent error: {str(e)}",
                    'status': 'error',
                    'data': {}
                })()
    
    return WeatherAgent()


def create_data_analysis_agent():
    """Create data analysis agent."""
    
    class DataAnalysisAgent(StandaloneBaseAgent):
        def __init__(self):
            super().__init__(
                name="data_analysis",
                description="Data analysis and insights agent"
            )
        
        def get_capabilities(self):
            return ["statistical_analysis", "data_visualization", "insights_generation"]
        
        async def process_request(self, request):
            try:
                message = request.message
                context = request.context
                
                # Log that real data analysis functionality is not supported
                logger.error(f"Data Analysis Agent: Functionality Not Supported - Real data analysis requires pandas, numpy, and Google ADK")
                
                # Return error message instead of mock analysis
                response = (
                    "Error: Data analysis functionality not supported in standalone mode. "
                    "This agent requires pandas, numpy libraries and Google ADK for actual data analysis. "
                    f"Unable to analyze data from: {message}"
                )
                
                return type('Response', (), {
                    'message': response,
                    'status': 'error',
                    'data': {'error': 'functionality_not_supported', 'required_libs': ['pandas', 'numpy', 'google-adk']}
                })()
            except Exception as e:
                logger.error(f"Data analysis agent error: {str(e)}")
                return type('Response', (), {
                    'message': f"Data analysis agent error: {str(e)}",
                    'status': 'error',
                    'data': {}
                })()
    
    return DataAnalysisAgent()


# Agent factory
AGENT_FACTORIES = {
    "calculator": create_calculator_agent,
    "weather": create_weather_agent,
    "data_analysis": create_data_analysis_agent,
}


async def main():
    parser = argparse.ArgumentParser(description="Run a standalone A2A agent")
    parser.add_argument("agent", choices=list(AGENT_FACTORIES.keys()), 
                      help="Name of the agent to run")
    parser.add_argument("--port", type=int, default=8000,
                      help="Port to run the agent on (default: 8000)")
    parser.add_argument("--host", default="0.0.0.0",
                      help="Host to bind to (default: 0.0.0.0)")
    
    args = parser.parse_args()
    
    # Create the agent
    logger.info(f"Creating {args.agent} agent...")
    
    if args.agent in AGENT_FACTORIES:
        agent = AGENT_FACTORIES[args.agent]()
    else:
        logger.error(f"Unknown agent: {args.agent}")
        sys.exit(1)
    
    # Create A2A server
    logger.info(f"Creating A2A protocol server...")
    server = A2AProtocolServer(agent)
    server.port = args.port
    
    # Log endpoints
    logger.info(f"Starting {args.agent} A2A agent on {args.host}:{args.port}")
    logger.info(f"A2A Endpoints:")
    logger.info(f"  POST {args.host}:{args.port}/message/send")
    logger.info(f"  POST {args.host}:{args.port}/message/stream")
    logger.info(f"  GET  {args.host}:{args.port}/tasks/get")
    logger.info(f"  POST {args.host}:{args.port}/tasks/cancel")
    logger.info(f"")
    logger.info(f"Test with:")
    logger.info(f'  curl -X POST http://{args.host}:{args.port}/message/send \\')
    logger.info(f'    -H "Content-Type: application/json" \\')
    logger.info(f'    -d \'{{"jsonrpc": "2.0", "id": "1", "method": "message/send", ')
    logger.info(f'         "params": {{"message": {{"parts": [{{"contentType": "text", "content": "Hello"}}]}}}}}}\' ')
    
    # Run the server
    await server.run(args.host)


if __name__ == "__main__":
    asyncio.run(main())