#!/usr/bin/env python3
"""
Simple runner for Data Analysis Agent with mock Google ADK support.
This script allows you to run the agent without requiring full Google Cloud setup.
"""

import asyncio
import logging
import sys
import os
import json
from pathlib import Path
from typing import Dict, Any

# Add current directory to Python path
sys.path.insert(0, str(Path(__file__).parent))

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Mock Google ADK for testing
class MockGoogleADK:
    """Mock Google ADK runner for testing purposes."""
    
    def __init__(self, instruction: str = ""):
        self.instruction = instruction
        logger.info("Initialized Mock Google ADK Runner")
    
    async def run(self, message: str) -> str:
        """Mock ADK run method."""
        logger.debug(f"Mock ADK processing: {message[:100]}...")
        
        # Simulate ADK processing
        if "analyze" in message.lower():
            return f"Mock ADK Analysis: Processed request '{message[:50]}...'"
        elif "calculate" in message.lower():
            return f"Mock ADK Calculation: Computed result for '{message[:50]}...'"
        else:
            return f"Mock ADK Response: Handled '{message[:50]}...'"

# Create mock modules to satisfy imports
sys.modules['google'] = type('MockGoogle', (), {})()
sys.modules['google.adk'] = type('MockADK', (), {
    'create_runner': lambda instruction: MockGoogleADK(instruction)
})()

# Mock A2A SDK
class MockA2AServer:
    """Mock A2A Server for testing."""
    
    def __init__(self, name: str, description: str, capabilities: list, tags: list = None):
        self.name = name
        self.description = description
        self.capabilities = capabilities
        self.tags = tags or []
        self.handler = None
        logger.info(f"Created Mock A2A Server: {name}")
    
    def register_handler(self, handler):
        """Register request handler."""
        self.handler = handler
        logger.info("Registered request handler")
    
    def get_app(self):
        """Get FastAPI app."""
        from fastapi import FastAPI, HTTPException
        from fastapi.responses import JSONResponse
        from pydantic import BaseModel
        
        app = FastAPI(
            title=f"{self.name} Agent",
            description=self.description,
            version="1.0.0"
        )
        
        class ProcessRequest(BaseModel):
            message: str
            context: Dict[str, Any] = {}
        
        class AgentRequest(BaseModel):
            message: str
            context: Dict[str, Any] = {}
        
        @app.get("/")
        async def root():
            return {"message": f"Welcome to {self.name} Agent"}
        
        @app.get("/health")
        async def health():
            return {
                "status": "healthy",
                "agent": self.name,
                "version": "1.0.0",
                "adk_mode": "mock"
            }
        
        @app.get("/info")
        async def info():
            return {
                "name": self.name,
                "description": self.description,
                "capabilities": self.capabilities,
                "tags": self.tags,
                "adk_integration": "mock"
            }
        
        @app.post("/process")
        async def process(request: ProcessRequest):
            if not self.handler:
                raise HTTPException(status_code=500, detail="No handler registered")
            
            try:
                # Convert to agent request format
                agent_request = AgentRequest(
                    message=request.message,
                    context=request.context
                )
                
                # Process with handler
                response = await self.handler(agent_request)
                
                return {
                    "message": response.message if hasattr(response, 'message') else str(response),
                    "status": "success",
                    "data": response.data if hasattr(response, 'data') else {}
                }
            except Exception as e:
                logger.error(f"Processing error: {e}")
                raise HTTPException(status_code=500, detail=str(e))
        
        return app

# Mock agent response
class MockAgentResponse:
    def __init__(self, message: str, status: str = "success", data: Dict = None):
        self.message = message
        self.status = status
        self.data = data or {}

# Now import our actual agent modules
try:
    # Mock the modules that might not be available
    sys.modules['common.a2a_server'] = type('MockA2AModule', (), {
        'A2AServer': MockA2AServer
    })()
    
    # Import the data analysis agent
    from agents.data_analysis.data_analysis_agent import DataAnalysisAgent
    AGENT_AVAILABLE = True
    logger.info("✅ Successfully imported DataAnalysisAgent")
except ImportError as e:
    logger.error(f"❌ Failed to import DataAnalysisAgent: {e}")
    AGENT_AVAILABLE = False

class DataAnalysisAgentRunner:
    """Runner for the Data Analysis Agent with mock ADK support."""
    
    def __init__(self):
        self.agent = None
        self.server = None
        
    async def setup_agent(self):
        """Set up the data analysis agent."""
        if not AGENT_AVAILABLE:
            raise RuntimeError("DataAnalysisAgent not available")
        
        logger.info("Setting up Data Analysis Agent...")
        
        # Create the agent
        self.agent = DataAnalysisAgent()
        logger.info(f"Created agent: {self.agent.name}")
        logger.info(f"Description: {self.agent.description}")
        logger.info(f"Capabilities: {self.agent.get_capabilities()}")
        
        # Create mock A2A server
        self.server = MockA2AServer(
            name=self.agent.name,
            description=self.agent.description,
            capabilities=self.agent.get_capabilities(),
            tags=["data_analysis", "mock_adk", "statistics"]
        )
        
        # Register handler
        async def handle_request(request):
            logger.info(f"Processing: {request.message[:100]}...")
            
            try:
                # Use the agent's internal processing method
                result = await self.agent._run_agent(
                    request.message,
                    request.context,
                    "mock_session"
                )
                
                return MockAgentResponse(
                    message=result.get("message", "No response"),
                    status=result.get("status", "success"),
                    data=result.get("data", {})
                )
            except Exception as e:
                logger.error(f"Agent processing error: {e}")
                return MockAgentResponse(
                    message=f"Error processing request: {str(e)}",
                    status="error",
                    data={"error": str(e)}
                )
        
        self.server.register_handler(handle_request)
        logger.info("✅ Agent setup completed")
    
    async def run_server(self, host: str = "0.0.0.0", port: int = 8000):
        """Run the agent server."""
        logger.info(f"Starting Data Analysis Agent server...")
        
        try:
            import uvicorn
            app = self.server.get_app()
            
            logger.info(f"🚀 Server starting on {host}:{port}")
            logger.info(f"📊 Agent endpoints:")
            logger.info(f"   Health: http://{host}:{port}/health")
            logger.info(f"   Info: http://{host}:{port}/info")
            logger.info(f"   Process: http://{host}:{port}/process")
            logger.info(f"   Docs: http://{host}:{port}/docs")
            
            config = uvicorn.Config(app, host=host, port=port, log_level="info")
            server = uvicorn.Server(config)
            await server.serve()
            
        except ImportError:
            logger.error("uvicorn not available, running basic test instead")
            await self.run_basic_test()
        except Exception as e:
            logger.error(f"Failed to start server: {e}")
            raise
    
    async def run_basic_test(self):
        """Run basic functionality test."""
        logger.info("🧪 Running basic functionality test...")
        
        # Test data
        test_scenarios = [
            {
                "message": "Analyze this sales data for trends",
                "context": {
                    "data": [
                        {"month": "Jan", "sales": 10000, "customers": 100},
                        {"month": "Feb", "sales": 12000, "customers": 120},
                        {"month": "Mar", "sales": 15000, "customers": 140}
                    ]
                }
            },
            {
                "message": "Perform statistical analysis on customer data",
                "context": {
                    "data": [
                        {"age": 25, "income": 50000, "purchases": 5},
                        {"age": 35, "income": 70000, "purchases": 12},
                        {"age": 45, "income": 90000, "purchases": 18}
                    ]
                }
            }
        ]
        
        for i, scenario in enumerate(test_scenarios, 1):
            logger.info(f"\n--- Test {i}: {scenario['message'][:50]}... ---")
            
            try:
                # Create mock request
                request = type('MockRequest', (), {
                    'message': scenario['message'],
                    'context': scenario['context']
                })()
                
                # Process with handler
                response = await self.server.handler(request)
                
                logger.info(f"✅ Status: {response.status}")
                logger.info(f"📝 Response: {response.message[:200]}...")
                
                if response.data:
                    logger.info(f"📊 Data keys: {list(response.data.keys())}")
                
            except Exception as e:
                logger.error(f"❌ Test {i} failed: {e}")
        
        logger.info("\n🎉 Basic test completed!")

async def main():
    """Main function."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Run Data Analysis Agent with mock Google ADK")
    parser.add_argument("--host", default="0.0.0.0", help="Host to bind to")
    parser.add_argument("--port", type=int, default=8000, help="Port to run on")
    parser.add_argument("--test-only", action="store_true", help="Run tests only, don't start server")
    
    args = parser.parse_args()
    
    logger.info("🚀 Data Analysis Agent with Mock Google ADK")
    logger.info("=" * 50)
    
    if not AGENT_AVAILABLE:
        logger.error("❌ DataAnalysisAgent not available")
        logger.error("Please ensure all dependencies are installed")
        sys.exit(1)
    
    try:
        # Create runner
        runner = DataAnalysisAgentRunner()
        
        # Setup agent
        await runner.setup_agent()
        
        if args.test_only:
            # Run basic test
            await runner.run_basic_test()
        else:
            # Run server
            await runner.run_server(args.host, args.port)
    
    except KeyboardInterrupt:
        logger.info("\n👋 Shutting down...")
    except Exception as e:
        logger.error(f"💥 Fatal error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(main())