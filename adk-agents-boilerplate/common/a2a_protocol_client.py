import httpx
from typing import Dict, Any, Optional, List
import logging
import json
import uuid
from datetime import datetime
from .models import AgentResponse, AgentMetadata

logger = logging.getLogger(__name__)


class A2AProtocolClient:
    """
    A2A Protocol compliant client implementation.
    Uses the correct A2A endpoints: message/send, message/stream, tasks/get, tasks/cancel
    """
    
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

    async def get_metadata(self) -> Optional[Dict[str, Any]]:
        """Get agent metadata from .well-known/agent.json"""
        try:
            response = await self.client.get(f"{self.base_url}/.well-known/agent.json")
            response.raise_for_status()
            return response.json()
        except Exception as e:
            logger.error(f"Failed to fetch agent metadata: {str(e)}")
            return None

    async def health_check(self) -> bool:
        """Check agent health status"""
        try:
            response = await self.client.get(f"{self.base_url}/health")
            response.raise_for_status()
            return response.json().get("status") == "healthy"
        except Exception as e:
            logger.error(f"Health check failed: {str(e)}")
            return False

    async def message_send(
        self,
        message: str,
        content_type: str = "text",
        metadata: Dict[str, Any] = None,
        session_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Send a message using A2A protocol message/send endpoint.
        
        Args:
            message: The message content
            content_type: Content type (default: "text")
            metadata: Additional metadata
            session_id: Session identifier
            
        Returns:
            A2A response with task information
        """
        request_id = str(uuid.uuid4())
        
        # Build A2A compliant request
        a2a_request = {
            "jsonrpc": "2.0",
            "id": request_id,
            "method": "message/send",
            "params": {
                "message": {
                    "parts": [
                        {
                            "contentType": content_type,
                            "content": message
                        }
                    ],
                    "metadata": metadata or {}
                }
            }
        }
        
        # Add session_id to params if provided
        if session_id:
            a2a_request["params"]["session_id"] = session_id

        try:
            response = await self.client.post(
                f"{self.base_url}/message/send",
                json=a2a_request,
            )
            response.raise_for_status()
            return response.json()
        except httpx.HTTPStatusError as e:
            logger.error(f"HTTP error occurred: {e.response.status_code}")
            return {
                "jsonrpc": "2.0",
                "id": request_id,
                "error": {
                    "code": e.response.status_code,
                    "message": f"HTTP error: {e.response.status_code}"
                }
            }
        except Exception as e:
            logger.error(f"Request failed: {str(e)}")
            return {
                "jsonrpc": "2.0",
                "id": request_id,
                "error": {
                    "code": -32603,
                    "message": f"Request failed: {str(e)}"
                }
            }

    async def message_stream(
        self,
        message: str,
        content_type: str = "text",
        metadata: Dict[str, Any] = None,
        session_id: Optional[str] = None,
    ):
        """
        Send a message using A2A protocol message/stream endpoint.
        Returns an async generator of streaming responses.
        
        Args:
            message: The message content
            content_type: Content type (default: "text")
            metadata: Additional metadata
            session_id: Session identifier
            
        Yields:
            A2A streaming response chunks
        """
        request_id = str(uuid.uuid4())
        
        # Build A2A compliant request
        a2a_request = {
            "jsonrpc": "2.0",
            "id": request_id,
            "method": "message/stream",
            "params": {
                "message": {
                    "parts": [
                        {
                            "contentType": content_type,
                            "content": message
                        }
                    ],
                    "metadata": metadata or {}
                }
            }
        }
        
        if session_id:
            a2a_request["params"]["session_id"] = session_id

        try:
            async with self.client.stream(
                "POST",
                f"{self.base_url}/message/stream",
                json=a2a_request,
            ) as response:
                response.raise_for_status()
                
                async for line in response.aiter_lines():
                    if line.startswith("data: "):
                        try:
                            data = json.loads(line[6:])  # Remove "data: " prefix
                            yield data
                        except json.JSONDecodeError:
                            logger.warning(f"Failed to parse streaming data: {line}")
                            
        except Exception as e:
            logger.error(f"Streaming failed: {str(e)}")
            yield {
                "jsonrpc": "2.0",
                "id": request_id,
                "error": {
                    "code": -32603,
                    "message": f"Streaming failed: {str(e)}"
                }
            }

    async def get_task(self, task_id: str) -> Dict[str, Any]:
        """
        Get task status using A2A protocol tasks/get endpoint.
        
        Args:
            task_id: The task identifier
            
        Returns:
            Task information
        """
        try:
            response = await self.client.get(
                f"{self.base_url}/tasks/get",
                params={"task_id": task_id}
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            logger.error(f"Failed to get task {task_id}: {str(e)}")
            return {
                "jsonrpc": "2.0",
                "id": str(uuid.uuid4()),
                "error": {
                    "code": -32603,
                    "message": f"Failed to get task: {str(e)}"
                }
            }

    async def cancel_task(self, task_id: str) -> Dict[str, Any]:
        """
        Cancel a task using A2A protocol tasks/cancel endpoint.
        
        Args:
            task_id: The task identifier
            
        Returns:
            Cancellation result
        """
        try:
            response = await self.client.post(
                f"{self.base_url}/tasks/cancel",
                json={"task_id": task_id}
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            logger.error(f"Failed to cancel task {task_id}: {str(e)}")
            return {
                "jsonrpc": "2.0",
                "id": str(uuid.uuid4()),
                "error": {
                    "code": -32603,
                    "message": f"Failed to cancel task: {str(e)}"
                }
            }

    # Convenience methods for backward compatibility with existing code
    async def run(
        self,
        message: str,
        context: Dict[str, Any] = None,
        session_id: Optional[str] = None,
    ) -> AgentResponse:
        """
        Convenience method that mimics the old /run endpoint using A2A protocol.
        Converts A2A response back to AgentResponse format for compatibility.
        """
        try:
            a2a_response = await self.message_send(
                message=message,
                metadata=context or {},
                session_id=session_id
            )
            
            # Handle A2A error response
            if "error" in a2a_response:
                error = a2a_response["error"]
                return AgentResponse(
                    message=error.get("message", "Unknown error"),
                    status="error",
                    errors=[error.get("message", "Unknown error")],
                    session_id=session_id,
                )
            
            # Extract task and message from A2A response
            result = a2a_response.get("result", {})
            task = result.get("task", {})
            response_message = result.get("message", {})
            
            # Get message content
            message_content = ""
            if response_message and "parts" in response_message:
                message_content = "\n".join([
                    part.get("content", "") 
                    for part in response_message["parts"]
                ])
            
            # Convert to AgentResponse
            return AgentResponse(
                message=message_content,
                status="success" if task.get("status") == "completed" else "error",
                data=task.get("artifacts", {}),
                session_id=session_id,
                metadata=task.get("metadata", {}),
            )
            
        except Exception as e:
            logger.error(f"Run request failed: {str(e)}")
            return AgentResponse(
                message=f"Request failed: {str(e)}",
                status="error",
                errors=[str(e)],
                session_id=session_id,
            )