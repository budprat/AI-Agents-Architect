from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse, StreamingResponse
from typing import Callable, Optional, Dict, Any, AsyncGenerator
import logging
import json
from .models import AgentRequest, AgentResponse, AgentMetadata, AgentStatus
from .a2a_server import A2AServer

logger = logging.getLogger(__name__)


class StreamingA2AServer(A2AServer):
    """
    Extended A2A server with streaming capabilities.
    Similar to the reference repository's implementation.
    """
    
    def __init__(
        self,
        name: str,
        description: str,
        version: str = "1.0.0",
        capabilities: list = None,
        tags: list = None,
    ):
        super().__init__(name, description, version, capabilities, tags)
        self.streaming_handler = None
    
    def register_streaming_handler(self, handler: Callable):
        """
        Register a handler that supports streaming responses.
        
        Args:
            handler: Async function that yields streaming chunks
        """
        self.streaming_handler = handler
        
        @self.app.post("/stream")
        async def stream_run(request: AgentRequest):
            """
            Stream agent responses in real-time.
            """
            try:
                logger.info(f"Streaming request: {request.message[:100]}...")
                
                async def generate_stream():
                    try:
                        async for chunk in handler(request):
                            # Format chunk as Server-Sent Events
                            yield f"data: {json.dumps(chunk)}\n\n"
                    except Exception as e:
                        error_chunk = {
                            "type": "error",
                            "content": str(e),
                            "timestamp": "2024-01-01T00:00:00Z"
                        }
                        yield f"data: {json.dumps(error_chunk)}\n\n"
                        yield "event: error\ndata: Stream ended due to error\n\n"
                
                return StreamingResponse(
                    generate_stream(),
                    media_type="text/plain",
                    headers={
                        "Cache-Control": "no-cache",
                        "Connection": "keep-alive",
                        "Content-Type": "text/event-stream",
                    }
                )
                
            except Exception as e:
                logger.error(f"Error in streaming endpoint: {str(e)}")
                raise HTTPException(status_code=500, detail=str(e))
    
    def _setup_routes(self):
        """Override to add streaming-specific endpoints."""
        super()._setup_routes()
        
        @self.app.get("/.well-known/agent.json")
        async def agent_metadata():
            """Extended metadata with streaming capabilities."""
            metadata = AgentMetadata(
                name=self.name,
                description=self.description,
                version=self.version,
                capabilities=self.capabilities + ["streaming"],
                endpoints={
                    "run": "/run",
                    "stream": "/stream",
                    "health": "/health",
                    "metadata": "/.well-known/agent.json",
                },
                tags=self.tags + ["streaming"],
            )
            return JSONResponse(content=metadata.model_dump())
        
        @self.app.get("/capabilities")
        async def get_capabilities():
            """Get agent capabilities including streaming support."""
            return {
                "capabilities": self.capabilities,
                "streaming_supported": True,
                "endpoints": {
                    "run": "/run",
                    "stream": "/stream",
                    "health": "/health"
                }
            }