from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from typing import Callable, Optional, Dict, Any
import logging
from .models import AgentRequest, AgentResponse, AgentMetadata, AgentStatus
import json

logger = logging.getLogger(__name__)


class A2AServer:
    def __init__(
        self,
        name: str,
        description: str,
        version: str = "1.0.0",
        capabilities: list = None,
        tags: list = None,
    ):
        self.name = name
        self.description = description
        self.version = version
        self.capabilities = capabilities or []
        self.tags = tags or []
        self.app = FastAPI(
            title=f"{name} Agent",
            description=description,
            version=version,
        )
        self._setup_routes()

    def _setup_routes(self):
        @self.app.get("/")
        async def root():
            return {"name": self.name, "description": self.description}

        @self.app.get("/health")
        async def health():
            return {"status": "healthy", "agent": self.name}

        @self.app.get("/.well-known/agent.json")
        async def agent_metadata():
            metadata = AgentMetadata(
                name=self.name,
                description=self.description,
                version=self.version,
                capabilities=self.capabilities,
                endpoints={
                    "run": "/run",
                    "health": "/health",
                    "metadata": "/.well-known/agent.json",
                },
                tags=self.tags,
            )
            return JSONResponse(content=metadata.model_dump())

    def register_handler(self, handler: Callable):
        @self.app.post("/run", response_model=AgentResponse)
        async def run(request: AgentRequest):
            try:
                logger.info(f"Processing request: {request.message[:100]}...")
                response = await handler(request)
                if not isinstance(response, AgentResponse):
                    response = AgentResponse(
                        message=str(response),
                        session_id=request.session_id,
                    )
                return response
            except Exception as e:
                logger.error(f"Error processing request: {str(e)}")
                return AgentResponse(
                    message=f"Error: {str(e)}",
                    status=AgentStatus.ERROR,
                    errors=[str(e)],
                    session_id=request.session_id,
                )

    def get_app(self):
        return self.app