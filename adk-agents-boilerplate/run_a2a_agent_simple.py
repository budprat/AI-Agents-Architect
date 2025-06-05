#!/usr/bin/env python3
"""
Simple A2A Agent Runner for Data Analysis
Implements A2A protocol without Google ADK dependencies.
"""

import asyncio
import logging
import sys
import os
import json
import uuid
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, Optional, List

# Add current directory to Python path
sys.path.insert(0, str(Path(__file__).parent))

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Import FastAPI and dependencies
try:
    from fastapi import FastAPI, HTTPException
    from fastapi.responses import JSONResponse, StreamingResponse
    from pydantic import BaseModel
    import uvicorn
    import pandas as pd
    import numpy as np
except ImportError as e:
    logger.error(f"Missing dependency: {e}")
    logger.error("Please install: pip install fastapi uvicorn pandas numpy")
    sys.exit(1)


# A2A Protocol Models
class MessagePart(BaseModel):
    contentType: str = "text"
    content: str
    encoding: Optional[str] = None
    mimeType: Optional[str] = None
    metadata: Dict[str, Any] = {}


class Message(BaseModel):
    parts: List[MessagePart]
    metadata: Dict[str, Any] = {}


class Task(BaseModel):
    id: str
    status: str  # pending, running, completed, failed
    message: Optional[Message] = None
    response: Optional[Message] = None
    artifacts: List[Dict] = []
    created_at: str
    updated_at: str
    metadata: Dict[str, Any] = {}


# Simple Data Analysis Agent
class SimpleDataAnalysisAgent:
    """Data Analysis Agent with A2A protocol support."""
    
    def __init__(self):
        self.name = "data_analysis"
        self.description = "Data analysis agent with statistical capabilities"
        self.capabilities = [
            "data_processing",
            "statistical_analysis",
            "correlation_analysis",
            "trend_detection",
            "outlier_identification"
        ]
        self.pd = pd
        self.np = np
        logger.info(f"Initialized {self.name} agent")
    
    async def process_message(self, message: Message, session_id: Optional[str] = None) -> Message:
        """Process a message and return response."""
        try:
            # Extract text content from message parts
            text_content = ""
            data_content = None
            
            for part in message.parts:
                if part.contentType == "text":
                    text_content += part.content + " "
                elif part.contentType == "json":
                    try:
                        data_content = json.loads(part.content)
                    except:
                        pass
            
            text_content = text_content.strip()
            
            # Analyze based on content
            if data_content:
                # Analyze provided data
                response_text = await self._analyze_data(data_content, text_content)
            else:
                # Extract data from text if possible
                data = self._extract_data_from_text(text_content)
                if data:
                    response_text = await self._analyze_data(data, text_content)
                else:
                    response_text = self._get_help_message()
            
            # Create response message
            response = Message(
                parts=[
                    MessagePart(
                        contentType="text",
                        content=response_text
                    )
                ],
                metadata={"agent": self.name, "timestamp": datetime.now().isoformat()}
            )
            
            return response
        
        except Exception as e:
            logger.error(f"Error processing message: {e}")
            return Message(
                parts=[
                    MessagePart(
                        contentType="text",
                        content=f"Error processing request: {str(e)}"
                    )
                ],
                metadata={"error": True}
            )
    
    async def _analyze_data(self, data: Any, request_text: str) -> str:
        """Analyze data and return insights."""
        try:
            # Log that functionality is not supported without proper libraries
            logger.error("Data Analysis: Functionality Not Supported - Real data analysis requires proper pandas/numpy setup and Google ADK")
            
            # Return error message indicating functionality not supported
            error_response = (
                "Error: Data Analysis Functionality Not Supported\n\n"
                "This is a simplified A2A agent that cannot perform actual data analysis.\n"
                "To enable real data analysis capabilities:\n"
                "1. Use the full Google ADK implementation (run_a2a_agent.py)\n"
                "2. Ensure pandas and numpy are properly installed\n"
                "3. Configure appropriate API keys and services\n\n"
                f"Unable to analyze: {str(data)[:100]}{'...' if len(str(data)) > 100 else ''}"
            )
            
            return error_response
        
        except Exception as e:
            logger.error(f"Analysis error: {e}")
            return f"Error: Data analysis functionality not supported. {str(e)}"
    
    def _extract_data_from_text(self, text: str) -> Optional[Any]:
        """Try to extract data from text."""
        logger.warning("Data extraction: Functionality Not Supported - Unable to extract and process data without proper implementation")
        return None
    
    def _get_help_message(self) -> str:
        """Return help message."""
        logger.error("Data Analysis Agent: Functionality Not Supported - This is a simplified stub implementation")
        return """Error: Data Analysis Functionality Not Supported

This is a simplified A2A protocol agent that does not support actual data analysis.

To enable data analysis capabilities:
1. Use the full ADK implementation at scripts/run_a2a_agent.py
2. Ensure Google ADK is properly installed
3. Configure required API keys and environment variables

This stub implementation only demonstrates A2A protocol compliance but lacks actual functionality.
For production use, please deploy the full ADK-based implementation.
"""


# A2A Protocol Server
class A2AServer:
    """A2A Protocol Server implementation."""
    
    def __init__(self, agent: SimpleDataAnalysisAgent, port: int = 8000):
        self.agent = agent
        self.port = port
        self.tasks: Dict[str, Task] = {}
        
        # Create FastAPI app
        self.app = FastAPI(
            title=f"{agent.name} A2A Agent",
            description=agent.description,
            version="1.0.0"
        )
        
        self._setup_routes()
    
    def _setup_routes(self):
        """Set up A2A protocol routes."""
        
        @self.app.get("/")
        async def root():
            return {
                "name": self.agent.name,
                "description": self.agent.description,
                "protocol": "a2a",
                "version": "1.0.0",
                "capabilities": self.agent.capabilities,
                "endpoints": {
                    "discovery": "/.well-known/agent.json",
                    "message_send": "/message/send",
                    "message_stream": "/message/stream",
                    "task_get": "/tasks/get",
                    "task_cancel": "/tasks/cancel"
                }
            }
        
        @self.app.get("/.well-known/agent.json")
        async def agent_discovery():
            """A2A agent discovery endpoint."""
            return {
                "name": self.agent.name,
                "description": self.agent.description,
                "version": "1.0.0",
                "protocol_version": "1.0",
                "capabilities": self.agent.capabilities,
                "endpoints": {
                    "base_url": f"http://localhost:{self.port}",
                    "message_send": "/message/send",
                    "message_stream": "/message/stream",
                    "tasks_get": "/tasks/get",
                    "tasks_cancel": "/tasks/cancel"
                },
                "metadata": {
                    "streaming": False,
                    "max_message_size": 1048576,
                    "supported_content_types": ["text", "json"]
                }
            }
        
        @self.app.get("/health")
        async def health():
            return {"status": "healthy", "agent": self.agent.name}
        
        @self.app.post("/message/send")
        async def message_send(request: dict):
            """A2A message send endpoint."""
            try:
                # Extract JSON-RPC request
                jsonrpc = request.get("jsonrpc", "2.0")
                request_id = request.get("id", str(uuid.uuid4()))
                params = request.get("params", {})
                
                # Extract message
                message_data = params.get("message", {})
                session_id = params.get("session_id")
                
                # Create Message object
                message = Message(
                    parts=message_data.get("parts", []),
                    metadata=message_data.get("metadata", {})
                )
                
                # Create task
                task_id = str(uuid.uuid4())
                task = Task(
                    id=task_id,
                    status="running",
                    message=message,
                    response=None,
                    artifacts=[],
                    created_at=datetime.now().isoformat(),
                    updated_at=datetime.now().isoformat(),
                    metadata={}
                )
                self.tasks[task_id] = task
                
                # Process message
                response_message = await self.agent.process_message(message, session_id)
                
                # Update task
                task.status = "completed"
                task.response = response_message
                task.updated_at = datetime.now().isoformat()
                
                # Return JSON-RPC response
                return {
                    "jsonrpc": jsonrpc,
                    "id": request_id,
                    "result": {
                        "task": task.dict(),
                        "message": response_message.dict()
                    }
                }
            
            except Exception as e:
                logger.error(f"Error in message_send: {e}")
                return {
                    "jsonrpc": "2.0",
                    "id": request.get("id", "error"),
                    "error": {
                        "code": -32603,
                        "message": "Internal error",
                        "data": str(e)
                    }
                }
        
        @self.app.get("/tasks/get")
        async def tasks_get(task_id: str):
            """Get task status."""
            if task_id in self.tasks:
                return {
                    "jsonrpc": "2.0",
                    "id": str(uuid.uuid4()),
                    "result": {
                        "task": self.tasks[task_id].dict()
                    }
                }
            else:
                raise HTTPException(status_code=404, detail="Task not found")
        
        @self.app.post("/tasks/cancel")
        async def tasks_cancel(request: dict):
            """Cancel a task."""
            task_id = request.get("task_id")
            if task_id in self.tasks:
                self.tasks[task_id].status = "cancelled"
                self.tasks[task_id].updated_at = datetime.now().isoformat()
                return {"success": True}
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


async def main():
    """Main function."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Run Data Analysis Agent with A2A Protocol")
    parser.add_argument("--port", type=int, default=8003, help="Port to run on")
    parser.add_argument("--host", default="0.0.0.0", help="Host to bind to")
    
    args = parser.parse_args()
    
    logger.info("🚀 Data Analysis Agent with A2A Protocol")
    logger.info("=" * 50)
    
    # Create agent
    agent = SimpleDataAnalysisAgent()
    
    # Create A2A server
    server = A2AServer(agent, port=args.port)
    
    logger.info(f"📊 Agent: {agent.name}")
    logger.info(f"📝 Description: {agent.description}")
    logger.info(f"🛠️  Capabilities: {', '.join(agent.capabilities)}")
    logger.info(f"")
    logger.info(f"🌐 A2A Server starting on {args.host}:{args.port}")
    logger.info(f"")
    logger.info(f"📡 A2A Protocol Endpoints:")
    logger.info(f"   GET  {args.host}:{args.port}/.well-known/agent.json  - Agent discovery")
    logger.info(f"   POST {args.host}:{args.port}/message/send          - Send message")
    logger.info(f"   POST {args.host}:{args.port}/message/stream        - Stream message")
    logger.info(f"   GET  {args.host}:{args.port}/tasks/get            - Get task status")
    logger.info(f"   POST {args.host}:{args.port}/tasks/cancel         - Cancel task")
    logger.info(f"")
    logger.info(f"💡 Test with:")
    logger.info(f'curl -X POST http://{args.host}:{args.port}/message/send \\')
    logger.info(f'  -H "Content-Type: application/json" \\')
    logger.info(f'  -d \'{{')
    logger.info(f'    "jsonrpc": "2.0",')
    logger.info(f'    "id": "test-1",')
    logger.info(f'    "method": "message/send",')
    logger.info(f'    "params": {{')
    logger.info(f'      "message": {{')
    logger.info(f'        "parts": [{{')
    logger.info(f'          "contentType": "text",')
    logger.info(f'          "content": "Analyze this data: [100, 120, 150, 130, 160]"')
    logger.info(f'        }}]')
    logger.info(f'      }}')
    logger.info(f'    }}')
    logger.info(f'  }}\'')
    
    # Run server
    await server.run(args.host)


if __name__ == "__main__":
    asyncio.run(main())