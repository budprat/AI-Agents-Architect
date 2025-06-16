#!/usr/bin/env python3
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
from common.a2a_server import A2AServer
from agents.agent_factory import AgentFactory

# Import all agents to register them
from agents.calculator import CalculatorAgent
from agents.weather import WeatherAgent  
from agents.translator import TranslatorAgent
from agents.coordinator import CoordinatorAgent
from agents.router import RouterAgent
from agents.vision_analyst.vision_analyst.agent import VisionAnalystAgent as VisionAgent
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
    parser = argparse.ArgumentParser(description="Run an AI agent with A2A protocol")
    parser.add_argument("agent", choices=AgentFactory.list_agents(), 
                      help="Name of the agent to run")
    parser.add_argument("--port", type=int, default=8000,
                      help="Port to run the agent on (default: 8000)")
    parser.add_argument("--host", default="0.0.0.0",
                      help="Host to bind to (default: 0.0.0.0)")
    
    args = parser.parse_args()
    
    # Create the agent
    logger.info(f"Creating {args.agent} agent...")
    agent = AgentFactory.create(args.agent)
    
    if not agent:
        logger.error(f"Failed to create agent: {args.agent}")
        sys.exit(1)
    
    # Create A2A server
    server = A2AServer(
        name=agent.name,
        description=agent.description,
        capabilities=agent.get_capabilities(),
        tags=[args.agent, "adk", "a2a"]
    )
    
    # Register the agent handler
    async def handle_request(request):
        return await agent.process_request(request)
    
    server.register_handler(handle_request)
    
    # Get the FastAPI app
    app = server.get_app()
    
    # Run the server
    logger.info(f"Starting {args.agent} agent on {args.host}:{args.port}")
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