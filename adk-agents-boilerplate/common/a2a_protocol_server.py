from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse, StreamingResponse
from typing import Callable, Optional, Dict, Any, AsyncGenerator
import logging
import json
import uuid
import asyncio
from datetime import datetime
from pydantic import BaseModel, Field
from .models import AgentRequest, AgentResponse, AgentMetadata, AgentStatus

logger = logging.getLogger(__name__)


# Additional A2A Protocol Models
class TaskPushNotificationConfig(BaseModel):
    task_id: str
    webhook_url: str
    auth_token: Optional[str] = None
    auth_type: str = "bearer"  # bearer, basic, custom
    enabled: bool = True
    events: list = Field(default_factory=lambda: ["task.completed", "task.failed", "task.progress"])
    retry_config: Dict[str, Any] = Field(default_factory=lambda: {
        "max_retries": 3,
        "retry_delay": 1000,  # milliseconds
        "backoff_multiplier": 2.0
    })


class TaskIdParams(BaseModel):
    task_id: str


class AgentCard(BaseModel):
    """Extended agent card for authenticated access."""
    name: str
    description: str
    version: str
    capabilities: list
    streaming: bool
    endpoints: Dict[str, str]
    authentication: Dict[str, Any] = Field(default_factory=dict)
    rate_limits: Dict[str, Any] = Field(default_factory=dict)
    extended_info: Dict[str, Any] = Field(default_factory=dict)
    last_updated: datetime = Field(default_factory=datetime.utcnow)


# A2A Protocol Models (JSON-RPC 2.0 compliant)
class MessagePart(BaseModel):
    contentType: str = "text"
    content: str


class A2AMessage(BaseModel):
    parts: list[MessagePart]
    metadata: Dict[str, Any] = Field(default_factory=dict)


class A2AMessageRequest(BaseModel):
    jsonrpc: str = "2.0"
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    method: str = "message/send"
    params: Dict[str, Any]


class A2ATask(BaseModel):
    id: str
    status: str = "pending"  # pending, running, completed, failed
    message: A2AMessage
    response: Optional[A2AMessage] = None
    artifacts: list = Field(default_factory=list)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    metadata: Dict[str, Any] = Field(default_factory=dict)


class A2AResponse(BaseModel):
    jsonrpc: str = "2.0"
    id: str
    result: Optional[Dict[str, Any]] = None
    error: Optional[Dict[str, Any]] = None


class A2AProtocolServer:
    """
    A2A Protocol compliant server implementation.
    Follows the official A2A specification with proper endpoints.
    """
    
    def __init__(
        self,
        name: str,
        description: str,
        version: str = "1.0.0",
        capabilities: list = None,
        streaming: bool = True,
        tags: list = None,
    ):
        self.name = name
        self.description = description
        self.version = version
        self.capabilities = capabilities or []
        self.streaming = streaming
        self.tags = tags or []
        self.tasks: Dict[str, A2ATask] = {}
        self.push_configs: Dict[str, TaskPushNotificationConfig] = {}
        
        self.app = FastAPI(
            title=f"{name} A2A Agent",
            description=description,
            version=version,
        )
        self._setup_routes()

    def _setup_routes(self):
        """Setup A2A protocol compliant routes."""
        
        @self.app.get("/")
        async def root():
            return {"name": self.name, "description": self.description, "protocol": "A2A"}

        @self.app.get("/health")
        async def health():
            return {"status": "healthy", "agent": self.name}

        @self.app.get("/.well-known/agent.json")
        async def agent_metadata():
            """A2A agent metadata endpoint."""
            metadata = {
                "name": self.name,
                "description": self.description,
                "version": self.version,
                "capabilities": self.capabilities,
                "streaming": self.streaming,
                "endpoints": {
                    "message_send": "/message/send",
                    "message_stream": "/message/stream",
                    "tasks_get": "/tasks/get",
                    "tasks_cancel": "/tasks/cancel",
                    "tasks_push_config_set": "/tasks/pushNotificationConfig/set",
                    "tasks_push_config_get": "/tasks/pushNotificationConfig/get",
                    "tasks_resubscribe": "/tasks/resubscribe",
                    "agent_authenticated_card": "/agent/authenticatedExtendedCard",
                    "health": "/health",
                    "metadata": "/.well-known/agent.json",
                },
                "tags": self.tags,
                "protocol": "A2A",
                "created_at": datetime.utcnow().isoformat()
            }
            return JSONResponse(content=metadata)

    def register_handler(self, handler: Callable):
        """Register the message handler for A2A protocol."""
        
        @self.app.post("/message/send")
        async def message_send(request: A2AMessageRequest):
            """
            A2A compliant message/send endpoint.
            Follows JSON-RPC 2.0 specification.
            """
            try:
                logger.info(f"A2A message/send request: {request.id}")
                
                # Extract message from params
                message_data = request.params.get("message", {})
                if not message_data:
                    return A2AResponse(
                        id=request.id,
                        error={
                            "code": -32602,
                            "message": "Invalid params: message required"
                        }
                    ).model_dump()
                
                # Create A2A message
                a2a_message = A2AMessage(**message_data)
                
                # Convert to internal format
                text_content = "\n".join([part.content for part in a2a_message.parts])
                agent_request = AgentRequest(
                    message=text_content,
                    context=a2a_message.metadata,
                    session_id=request.params.get("session_id")
                )
                
                # Create task
                task = A2ATask(
                    id=str(uuid.uuid4()),
                    status="running",
                    message=a2a_message,
                    metadata=request.params.get("metadata", {})
                )
                self.tasks[task.id] = task
                
                # Process with handler
                response = await handler(agent_request)
                
                # Update task with response
                response_message = A2AMessage(
                    parts=[MessagePart(content=response.message)],
                    metadata=response.metadata
                )
                
                task.response = response_message
                task.status = "completed" if response.status == AgentStatus.SUCCESS else "failed"
                task.updated_at = datetime.utcnow()
                task.artifacts = response.data.get("artifacts", [])
                
                # Return A2A response
                return A2AResponse(
                    id=request.id,
                    result={
                        "task": task.model_dump(),
                        "message": response_message.model_dump()
                    }
                ).model_dump()
                
            except Exception as e:
                logger.error(f"Error in message/send: {str(e)}")
                return A2AResponse(
                    id=request.id,
                    error={
                        "code": -32603,
                        "message": f"Internal error: {str(e)}"
                    }
                ).model_dump()

        if self.streaming:
            @self.app.post("/message/stream")
            async def message_stream(request: A2AMessageRequest):
                """
                A2A compliant message/stream endpoint with Server-Sent Events.
                """
                try:
                    logger.info(f"A2A message/stream request: {request.id}")
                    
                    # Similar setup as message/send
                    message_data = request.params.get("message", {})
                    a2a_message = A2AMessage(**message_data)
                    text_content = "\n".join([part.content for part in a2a_message.parts])
                    
                    agent_request = AgentRequest(
                        message=text_content,
                        context=a2a_message.metadata,
                        session_id=request.params.get("session_id")
                    )
                    
                    # Create task
                    task = A2ATask(
                        id=str(uuid.uuid4()),
                        status="running",
                        message=a2a_message
                    )
                    self.tasks[task.id] = task
                    
                    async def generate_stream():
                        try:
                            # Send initial task info
                            initial_response = A2AResponse(
                                id=request.id,
                                result={"task": task.model_dump()}
                            )
                            yield f"data: {json.dumps(initial_response.model_dump())}\n\n"
                            
                            # Stream handler response (this would need to be implemented)
                            response = await handler(agent_request)
                            
                            # Send final response
                            task.status = "completed"
                            task.response = A2AMessage(
                                parts=[MessagePart(content=response.message)]
                            )
                            
                            final_response = A2AResponse(
                                id=request.id,
                                result={
                                    "task": task.model_dump(),
                                    "message": task.response.model_dump()
                                }
                            )
                            yield f"data: {json.dumps(final_response.model_dump())}\n\n"
                            
                        except Exception as e:
                            error_response = A2AResponse(
                                id=request.id,
                                error={"code": -32603, "message": str(e)}
                            )
                            yield f"data: {json.dumps(error_response.model_dump())}\n\n"
                    
                    return StreamingResponse(
                        generate_stream(),
                        media_type="text/event-stream",
                        headers={
                            "Cache-Control": "no-cache",
                            "Connection": "keep-alive",
                        }
                    )
                    
                except Exception as e:
                    logger.error(f"Error in message/stream: {str(e)}")
                    raise HTTPException(status_code=500, detail=str(e))

        @self.app.get("/tasks/get")
        async def tasks_get(task_id: str):
            """Get task status and results."""
            if task_id not in self.tasks:
                raise HTTPException(status_code=404, detail="Task not found")
            
            task = self.tasks[task_id]
            return {
                "jsonrpc": "2.0",
                "id": str(uuid.uuid4()),
                "result": {"task": task.model_dump()}
            }

        @self.app.post("/tasks/cancel")
        async def tasks_cancel(task_id: str):
            """Cancel a running task."""
            if task_id not in self.tasks:
                raise HTTPException(status_code=404, detail="Task not found")
            
            task = self.tasks[task_id]
            if task.status == "running":
                task.status = "cancelled"
                task.updated_at = datetime.utcnow()
            
            return {
                "jsonrpc": "2.0",
                "id": str(uuid.uuid4()),
                "result": {"task": task.model_dump()}
            }

        @self.app.post("/tasks/pushNotificationConfig/set")
        async def set_push_notification_config(request: dict):
            """Set push notification configuration for a task."""
            try:
                task_id = request.get("task_id")
                if not task_id:
                    return {
                        "jsonrpc": "2.0",
                        "id": str(uuid.uuid4()),
                        "error": {"code": -32602, "message": "task_id required"}
                    }
                
                # Create push notification config
                config = TaskPushNotificationConfig(**request)
                self.push_configs[task_id] = config
                
                # If task exists, update it
                if task_id in self.tasks:
                    task = self.tasks[task_id]
                    task.metadata["push_notifications"] = True
                    task.updated_at = datetime.utcnow()
                
                logger.info(f"Set push notification config for task: {task_id}")
                
                return {
                    "jsonrpc": "2.0",
                    "id": str(uuid.uuid4()),
                    "result": {"config": config.model_dump()}
                }
                
            except Exception as e:
                logger.error(f"Error setting push config: {str(e)}")
                return {
                    "jsonrpc": "2.0",
                    "id": str(uuid.uuid4()),
                    "error": {"code": -32603, "message": str(e)}
                }

        @self.app.get("/tasks/pushNotificationConfig/get")
        async def get_push_notification_config(task_id: str):
            """Get push notification configuration for a task."""
            try:
                if task_id not in self.push_configs:
                    return {
                        "jsonrpc": "2.0",
                        "id": str(uuid.uuid4()),
                        "error": {"code": -32602, "message": "Push notification config not found"}
                    }
                
                config = self.push_configs[task_id]
                
                return {
                    "jsonrpc": "2.0",
                    "id": str(uuid.uuid4()),
                    "result": {"config": config.model_dump()}
                }
                
            except Exception as e:
                logger.error(f"Error getting push config: {str(e)}")
                return {
                    "jsonrpc": "2.0",
                    "id": str(uuid.uuid4()),
                    "error": {"code": -32603, "message": str(e)}
                }

        @self.app.post("/tasks/resubscribe")
        async def tasks_resubscribe(request: dict):
            """Resubscribe to an ongoing task's stream."""
            try:
                task_id = request.get("task_id")
                if not task_id or task_id not in self.tasks:
                    return {
                        "jsonrpc": "2.0",
                        "id": str(uuid.uuid4()),
                        "error": {"code": -32602, "message": "Task not found"}
                    }
                
                task = self.tasks[task_id]
                
                # If task is still running and streaming is enabled, create new stream
                if task.status == "running" and self.streaming:
                    async def generate_resubscribe_stream():
                        # Send current task state
                        current_response = {
                            "jsonrpc": "2.0",
                            "id": str(uuid.uuid4()),
                            "result": {"task": task.model_dump()}
                        }
                        yield f"data: {json.dumps(current_response)}\n\n"
                        
                        # Continue streaming if task is still active
                        while task.status == "running":
                            await asyncio.sleep(1)  # Poll for updates
                            if task.updated_at != task.created_at:  # Task was updated
                                update_response = {
                                    "jsonrpc": "2.0",
                                    "id": str(uuid.uuid4()),
                                    "result": {"task": task.model_dump()}
                                }
                                yield f"data: {json.dumps(update_response)}\n\n"
                    
                    return StreamingResponse(
                        generate_resubscribe_stream(),
                        media_type="text/event-stream",
                        headers={
                            "Cache-Control": "no-cache",
                            "Connection": "keep-alive",
                        }
                    )
                else:
                    # Task is not running, return final state
                    return {
                        "jsonrpc": "2.0",
                        "id": str(uuid.uuid4()),
                        "result": {"task": task.model_dump()}
                    }
                    
            except Exception as e:
                logger.error(f"Error resubscribing to task: {str(e)}")
                return {
                    "jsonrpc": "2.0",
                    "id": str(uuid.uuid4()),
                    "error": {"code": -32603, "message": str(e)}
                }

        @self.app.get("/agent/authenticatedExtendedCard")
        async def get_authenticated_extended_card():
            """Get extended agent card with additional authenticated information."""
            try:
                # Extended agent card with more detailed information
                extended_card = AgentCard(
                    name=self.name,
                    description=self.description,
                    version=self.version,
                    capabilities=self.capabilities + ["push_notifications", "task_resubscription"],
                    streaming=self.streaming,
                    endpoints={
                        "message_send": "/message/send",
                        "message_stream": "/message/stream",
                        "tasks_get": "/tasks/get",
                        "tasks_cancel": "/tasks/cancel",
                        "tasks_push_config_set": "/tasks/pushNotificationConfig/set",
                        "tasks_push_config_get": "/tasks/pushNotificationConfig/get",
                        "tasks_resubscribe": "/tasks/resubscribe",
                        "agent_authenticated_card": "/agent/authenticatedExtendedCard",
                        "health": "/health",
                        "metadata": "/.well-known/agent.json",
                    },
                    authentication={
                        "supported_schemes": ["bearer", "api_key"],
                        "token_endpoint": "/auth/token",
                        "refresh_supported": True
                    },
                    rate_limits={
                        "message_send": {"requests_per_minute": 60, "burst": 10},
                        "message_stream": {"concurrent_streams": 5},
                        "tasks_get": {"requests_per_minute": 100}
                    },
                    extended_info={
                        "active_tasks": len([t for t in self.tasks.values() if t.status == "running"]),
                        "total_tasks": len(self.tasks),
                        "push_configs": len(self.push_configs),
                        "uptime_seconds": (datetime.utcnow() - datetime.utcnow()).total_seconds(),  # Would be actual uptime
                        "supported_content_types": ["text", "json", "markdown"],
                        "max_message_size": 1024 * 1024,  # 1MB
                        "streaming_features": ["server_sent_events", "task_resubscription"]
                    }
                )
                
                return JSONResponse(content=extended_card.model_dump())
                
            except Exception as e:
                logger.error(f"Error getting extended card: {str(e)}")
                raise HTTPException(status_code=500, detail=str(e))

    def get_app(self):
        return self.app