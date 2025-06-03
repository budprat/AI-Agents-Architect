#!/usr/bin/env python3
"""
Run an AI agent with proper A2A protocol compliance.
Uses the official A2A endpoints: message/send, message/stream, tasks/get, tasks/cancel
"""
import asyncio
import argparse
import logging
import os
import sys
from pathlib import Path
import uvicorn

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from dotenv import load_dotenv
from common.a2a_protocol_server import A2AProtocolServer
from common.task_manager import TaskManager
from agents.agent_factory import AgentFactory

# Import all agents to register them
from agents.calculator import CalculatorAgent
from agents.weather import WeatherAgent  
from agents.translator import TranslatorAgent
from agents.coordinator import CoordinatorAgent
from agents.router import RouterAgent
from agents.vision import VisionAgent
from agents.web_research import WebResearchAgent
from agents.data_analysis import DataAnalysisAgent

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO"),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


async def main():
    parser = argparse.ArgumentParser(description="Run an AI agent with A2A protocol compliance")
    parser.add_argument("agent", choices=AgentFactory.list_agents(), 
                      help="Name of the agent to run")
    parser.add_argument("--port", type=int, default=8000,
                      help="Port to run the agent on (default: 8000)")
    parser.add_argument("--host", default="0.0.0.0",
                      help="Host to bind to (default: 0.0.0.0)")
    parser.add_argument("--streaming", action="store_true", default=True,
                      help="Enable streaming support (default: True)")
    
    args = parser.parse_args()
    
    # Create the agent
    logger.info(f"Creating {args.agent} agent...")
    agent = AgentFactory.create(args.agent)
    
    if not agent:
        logger.error(f"Failed to create agent: {args.agent}")
        sys.exit(1)
    
    # Create A2A protocol server
    server = A2AProtocolServer(
        name=agent.name,
        description=agent.description,
        capabilities=agent.get_capabilities(),
        streaming=args.streaming,
        tags=[args.agent, "adk", "a2a", "protocol-compliant"]
    )
    
    # Create task manager
    task_manager = TaskManager(
        agent=agent.agent,
        app_name=f"{agent.name}_a2a",
        session_service=agent.session_service,
        artifact_service=agent.artifact_service
    )
    
    # Register the handler
    async def handle_a2a_request(request):
        """Handle A2A protocol requests."""
        result = await task_manager.process_task(
            request.message,
            request.context,
            request.session_id
        )
        
        # Convert to A2A response format
        from common.models import AgentResponse, AgentStatus
        return AgentResponse(
            message=result.get("message", ""),
            status=result.get("status", AgentStatus.SUCCESS),
            data=result.get("data", {}),
            session_id=result.get("session_id"),
            metadata=result.get("metadata", {}),
            errors=result.get("errors", [])
        )
    
    server.register_handler(handle_a2a_request)
    
    # Get the FastAPI app
    app = server.get_app()
    
    # Add additional routes for debugging/compatibility
    @app.get("/endpoints")
    async def list_endpoints():
        """List all available endpoints for debugging."""
        return {
            "a2a_protocol": {
                "message_send": "/message/send",
                "message_stream": "/message/stream",
                "tasks_get": "/tasks/get",
                "tasks_cancel": "/tasks/cancel"
            },
            "management": {
                "health": "/health",
                "metadata": "/.well-known/agent.json",
                "endpoints": "/endpoints"
            },
            "agent": {
                "name": agent.name,
                "capabilities": agent.get_capabilities(),
                "streaming_enabled": args.streaming
            }
        }
    
    # Run the server
    logger.info(f"Starting {args.agent} agent with A2A protocol on {args.host}:{args.port}")
    logger.info(f"Available endpoints:")
    logger.info(f"  A2A message/send: http://{args.host}:{args.port}/message/send")
    if args.streaming:
        logger.info(f"  A2A message/stream: http://{args.host}:{args.port}/message/stream")
    logger.info(f"  A2A tasks/get: http://{args.host}:{args.port}/tasks/get")
    logger.info(f"  A2A tasks/cancel: http://{args.host}:{args.port}/tasks/cancel")
    logger.info(f"  Health check: http://{args.host}:{args.port}/health")
    logger.info(f"  Agent metadata: http://{args.host}:{args.port}/.well-known/agent.json")
    
    config = uvicorn.Config(
        app,
        host=args.host,
        port=args.port,
        log_level=os.getenv("LOG_LEVEL", "info").lower()
    )
    server = uvicorn.Server(config)
    await server.serve()


if __name__ == "__main__":
    asyncio.run(main())