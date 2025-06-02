import httpx
from typing import Dict, Any, Optional
import logging
from .models import AgentRequest, AgentResponse, AgentMetadata

logger = logging.getLogger(__name__)


class A2AClient:
    def __init__(self, base_url: str, timeout: float = 30.0):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.client = httpx.AsyncClient(timeout=timeout)

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.close()

    async def close(self):
        await self.client.aclose()

    async def get_metadata(self) -> Optional[AgentMetadata]:
        try:
            response = await self.client.get(f"{self.base_url}/.well-known/agent.json")
            response.raise_for_status()
            return AgentMetadata(**response.json())
        except Exception as e:
            logger.error(f"Failed to fetch agent metadata: {str(e)}")
            return None

    async def health_check(self) -> bool:
        try:
            response = await self.client.get(f"{self.base_url}/health")
            response.raise_for_status()
            return response.json().get("status") == "healthy"
        except Exception as e:
            logger.error(f"Health check failed: {str(e)}")
            return False

    async def run(
        self,
        message: str,
        context: Dict[str, Any] = None,
        session_id: Optional[str] = None,
        metadata: Dict[str, Any] = None,
    ) -> AgentResponse:
        request = AgentRequest(
            message=message,
            context=context or {},
            session_id=session_id,
            metadata=metadata or {},
        )

        try:
            response = await self.client.post(
                f"{self.base_url}/run",
                json=request.model_dump(),
            )
            response.raise_for_status()
            return AgentResponse(**response.json())
        except httpx.HTTPStatusError as e:
            logger.error(f"HTTP error occurred: {e.response.status_code}")
            return AgentResponse(
                message=f"HTTP error: {e.response.status_code}",
                status="error",
                errors=[str(e)],
                session_id=session_id,
            )
        except Exception as e:
            logger.error(f"Request failed: {str(e)}")
            return AgentResponse(
                message=f"Request failed: {str(e)}",
                status="error",
                errors=[str(e)],
                session_id=session_id,
            )