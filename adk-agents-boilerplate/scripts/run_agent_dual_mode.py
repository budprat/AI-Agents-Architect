#!/usr/bin/env python3
"""
Dual-mode agent launcher that supports both ADK API server mode and standalone A2A mode.
Similar to the reference repository's implementation.
"""
import asyncio
import argparse
import logging
import os
import sys
from pathlib import Path
import uvicorn
from concurrent.futures import ThreadPoolExecutor

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from dotenv import load_dotenv
from google.adk.servers import ADKServer
from common.a2a_server import A2AServer
from common.task_manager import TaskManager
from agents.agent_factory import AgentFactory

# Import all agents to register them
from agents.calculator import CalculatorAgent
from agents.weather import WeatherAgent  
from agents.translator import TranslatorAgent
from agents.coordinator import CoordinatorAgent

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO"),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


async def run_adk_server(agent, host: str, port: int):
    """Run the agent in ADK API server mode."""
    logger.info(f"Starting {agent.name} in ADK API server mode on {host}:{port}")
    
    # Create ADK server
    server = ADKServer(
        agent=agent.agent,
        host=host,
        port=port
    )
    
    # Run the server
    await server.serve()


async def run_a2a_server(agent, host: str, port: int):
    """Run the agent in standalone A2A mode."""
    logger.info(f"Starting {agent.name} in A2A standalone mode on {host}:{port}")
    
    # Create A2A server
    server = A2AServer(
        name=agent.name,
        description=agent.description,
        capabilities=agent.get_capabilities(),
        tags=[agent.name, "adk", "a2a", "standalone"]
    )
    
    # Create task manager for standalone mode
    task_manager = TaskManager(
        agent=agent.agent,
        app_name=f"{agent.name}_a2a",
        session_service=agent.session_service,
        artifact_service=agent.artifact_service
    )
    
    # Register the handler
    async def handle_request(request):
        result = await task_manager.process_task(
            request.message,
            request.context,
            request.session_id
        )
        return result
    
    server.register_handler(handle_request)
    
    # Get the FastAPI app
    app = server.get_app()
    
    # Run with uvicorn
    config = uvicorn.Config(
        app,
        host=host,
        port=port,
        log_level=os.getenv("LOG_LEVEL", "info").lower()
    )
    server = uvicorn.Server(config)
    await server.serve()


async def run_dual_mode(agent, adk_host: str, adk_port: int, a2a_host: str, a2a_port: int):
    """Run the agent in both ADK and A2A modes simultaneously."""
    logger.info(f"Starting {agent.name} in dual mode")
    logger.info(f"  ADK API server: {adk_host}:{adk_port}")
    logger.info(f"  A2A standalone: {a2a_host}:{a2a_port}")
    
    # Create tasks for both servers
    adk_task = asyncio.create_task(run_adk_server(agent, adk_host, adk_port))
    a2a_task = asyncio.create_task(run_a2a_server(agent, a2a_host, a2a_port))
    
    # Wait for both servers
    await asyncio.gather(adk_task, a2a_task)


async def main():
    parser = argparse.ArgumentParser(description="Run an AI agent in ADK, A2A, or dual mode")
    parser.add_argument("agent", choices=AgentFactory.list_agents(), 
                      help="Name of the agent to run")
    parser.add_argument("--mode", choices=["adk", "a2a", "dual"], default="a2a",
                      help="Running mode (default: a2a)")
    
    # ADK mode arguments
    parser.add_argument("--adk-port", type=int, default=8000,
                      help="Port for ADK API server (default: 8000)")
    parser.add_argument("--adk-host", default="0.0.0.0",
                      help="Host for ADK API server (default: 0.0.0.0)")
    
    # A2A mode arguments
    parser.add_argument("--a2a-port", type=int, default=8003,
                      help="Port for A2A standalone server (default: 8003)")
    parser.add_argument("--a2a-host", default="0.0.0.0",
                      help="Host for A2A standalone server (default: 0.0.0.0)")
    
    args = parser.parse_args()
    
    # Create the agent
    logger.info(f"Creating {args.agent} agent...")
    agent = AgentFactory.create(args.agent)
    
    if not agent:
        logger.error(f"Failed to create agent: {args.agent}")
        sys.exit(1)
    
    # Run in the selected mode
    if args.mode == "adk":
        await run_adk_server(agent, args.adk_host, args.adk_port)
    elif args.mode == "a2a":
        await run_a2a_server(agent, args.a2a_host, args.a2a_port)
    else:  # dual mode
        await run_dual_mode(
            agent,
            args.adk_host, args.adk_port,
            args.a2a_host, args.a2a_port
        )


if __name__ == "__main__":
    asyncio.run(main())