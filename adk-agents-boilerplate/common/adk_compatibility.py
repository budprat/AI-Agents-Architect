#!/usr/bin/env python3
"""
ADK API Server Compatibility Layer

This module provides compatibility between our A2A protocol implementation
and Google ADK's api_server expected request/response format.

Key differences:
- ADK uses /run endpoint with app_name, user_id, session_id format
- A2A uses /message/send with JSON-RPC 2.0 format
- ADK expects streaming responses in some cases
- Different session management patterns
"""

import json
import uuid
import asyncio
from datetime import datetime
from typing import Dict, Any, List, Optional, Union
from pydantic import BaseModel, Field
from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
import logging

logger = logging.getLogger(__name__)


# ADK Request/Response Models
class ADKMessagePart(BaseModel):
    """ADK message part format"""
    text: Optional[str] = None
    data: Optional[str] = None  # For binary data
    mime_type: Optional[str] = None


class ADKMessage(BaseModel):
    """ADK message format"""
    role: str = "user"  # or "assistant"
    parts: List[ADKMessagePart]


class ADKRunRequest(BaseModel):
    """ADK /run endpoint request format"""
    app_name: str = Field(..., description="Name of the agent/app")
    user_id: str = Field(..., description="User identifier") 
    session_id: str = Field(..., description="Session identifier")
    new_message: ADKMessage = Field(..., description="New message to process")
    
    # Optional fields seen in various implementations
    appName: Optional[str] = None  # Alternative naming
    userId: Optional[str] = None   # Alternative naming
    sessionId: Optional[str] = None # Alternative naming
    newMessage: Optional[ADKMessage] = None # Alternative naming


class ADKResponse(BaseModel):
    """ADK response format"""
    message: ADKMessage
    session_id: str
    metadata: Dict[str, Any] = {}


class ADKStreamEvent(BaseModel):
    """ADK streaming event format"""
    event_type: str  # "message_start", "message_part", "message_end", etc.
    data: Dict[str, Any]
    timestamp: str = Field(default_factory=lambda: datetime.now().isoformat())


class ADKCompatibilityLayer:
    """
    Compatibility layer that converts between ADK format and A2A protocol.
    
    This allows our A2A-based agents to work with ADK api_server clients
    while maintaining backward compatibility.
    """
    
    def __init__(self, agent_name: str, agent_instance):
        self.agent_name = agent_name
        self.agent_instance = agent_instance
        self.sessions = {}  # Session storage
        
    def convert_adk_to_a2a_request(self, adk_request: ADKRunRequest) -> Dict[str, Any]:
        """
        Convert ADK /run request format to A2A protocol format.
        
        Args:
            adk_request: ADK format request
            
        Returns:
            A2A protocol format request
        """
        # Handle alternative naming conventions
        app_name = adk_request.app_name or adk_request.appName
        user_id = adk_request.user_id or adk_request.userId  
        session_id = adk_request.session_id or adk_request.sessionId
        message = adk_request.new_message or adk_request.newMessage
        
        # Convert message parts
        a2a_parts = []
        for part in message.parts:
            a2a_part = {
                "contentType": "text",
                "content": part.text or ""
            }
            if part.mime_type:
                a2a_part["mimeType"] = part.mime_type
            if part.data:
                a2a_part["content"] = part.data
                a2a_part["contentType"] = "data"
            
            a2a_parts.append(a2a_part)
        
        # Create A2A format request
        a2a_request = {
            "jsonrpc": "2.0",
            "id": str(uuid.uuid4()),
            "method": "message/send",
            "params": {
                "message": {
                    "parts": a2a_parts,
                    "metadata": {
                        "adk_session_id": session_id,
                        "adk_user_id": user_id,
                        "adk_app_name": app_name,
                        "role": message.role
                    }
                },
                "session_id": session_id,
                "context": {
                    "user_id": user_id,
                    "app_name": app_name,
                    "adk_mode": True
                }
            }
        }
        
        return a2a_request
    
    def convert_a2a_to_adk_response(
        self, 
        a2a_response: Dict[str, Any], 
        session_id: str
    ) -> ADKResponse:
        """
        Convert A2A protocol response to ADK format.
        
        Args:
            a2a_response: A2A protocol response
            session_id: Session identifier
            
        Returns:
            ADK format response
        """
        # Extract message from A2A response
        if "result" in a2a_response:
            result = a2a_response["result"]
            if "message" in result:
                message_data = result["message"]
            elif "task" in result and "response" in result["task"]:
                message_data = result["task"]["response"]
            else:
                message_data = {"parts": [{"contentType": "text", "content": "No response"}]}
        else:
            message_data = {"parts": [{"contentType": "text", "content": "Error processing request"}]}
        
        # Convert message parts back to ADK format
        adk_parts = []
        for part in message_data.get("parts", []):
            adk_part = ADKMessagePart(
                text=part.get("content", ""),
                mime_type=part.get("mimeType")
            )
            adk_parts.append(adk_part)
        
        # Create ADK response
        adk_message = ADKMessage(
            role="assistant",
            parts=adk_parts
        )
        
        return ADKResponse(
            message=adk_message,
            session_id=session_id,
            metadata=message_data.get("metadata", {})
        )
    
    async def process_adk_request(self, adk_request: ADKRunRequest) -> ADKResponse:
        """
        Process ADK request using A2A agent and return ADK response.
        
        Args:
            adk_request: ADK format request
            
        Returns:
            ADK format response
        """
        try:
            # Convert to A2A format
            a2a_request = self.convert_adk_to_a2a_request(adk_request)
            
            # Process with A2A agent (assuming agent has process_request method)
            if hasattr(self.agent_instance, 'process_request'):
                # Create request object for agent
                request_obj = type('Request', (), {
                    'message': a2a_request["params"]["message"]["parts"][0]["content"],
                    'context': a2a_request["params"]["context"],
                    'session_id': adk_request.session_id or adk_request.sessionId
                })()
                
                agent_response = await self.agent_instance.process_request(request_obj)
                
                # Convert agent response to A2A format
                a2a_response = {
                    "jsonrpc": "2.0",
                    "id": a2a_request["id"],
                    "result": {
                        "message": {
                            "parts": [{
                                "contentType": "text",
                                "content": agent_response.message if hasattr(agent_response, 'message') else str(agent_response)
                            }],
                            "metadata": {"agent": self.agent_name}
                        }
                    }
                }
            else:
                # Fallback for agents without process_request method
                a2a_response = {
                    "jsonrpc": "2.0", 
                    "id": a2a_request["id"],
                    "result": {
                        "message": {
                            "parts": [{
                                "contentType": "text", 
                                "content": f"Processed by {self.agent_name}: {a2a_request['params']['message']['parts'][0]['content']}"
                            }]
                        }
                    }
                }
            
            # Convert back to ADK format
            session_id = adk_request.session_id or adk_request.sessionId
            return self.convert_a2a_to_adk_response(a2a_response, session_id)
            
        except Exception as e:
            logger.error(f"Error processing ADK request: {e}")
            # Return error response in ADK format
            error_message = ADKMessage(
                role="assistant",
                parts=[ADKMessagePart(text=f"Error: {str(e)}")]
            )
            return ADKResponse(
                message=error_message,
                session_id=adk_request.session_id or adk_request.sessionId or "error",
                metadata={"error": True, "error_message": str(e)}
            )
    
    async def process_adk_streaming_request(self, adk_request: ADKRunRequest):
        """
        Process ADK request with streaming response (for /run_sse endpoint).
        
        Args:
            adk_request: ADK format request
            
        Yields:
            ADK streaming events
        """
        try:
            # Send start event
            yield ADKStreamEvent(
                event_type="message_start",
                data={
                    "session_id": adk_request.session_id or adk_request.sessionId,
                    "agent": self.agent_name
                }
            )
            
            # Process request
            response = await self.process_adk_request(adk_request)
            
            # Send message parts as events
            for i, part in enumerate(response.message.parts):
                yield ADKStreamEvent(
                    event_type="message_part",
                    data={
                        "part_index": i,
                        "text": part.text,
                        "mime_type": part.mime_type
                    }
                )
            
            # Send end event
            yield ADKStreamEvent(
                event_type="message_end",
                data={
                    "session_id": response.session_id,
                    "metadata": response.metadata
                }
            )
            
        except Exception as e:
            logger.error(f"Error in streaming request: {e}")
            yield ADKStreamEvent(
                event_type="error",
                data={
                    "error": str(e),
                    "session_id": adk_request.session_id or adk_request.sessionId or "error"
                }
            )


def add_adk_endpoints(app: FastAPI, agent_name: str, agent_instance):
    """
    Add ADK-compatible endpoints to a FastAPI app.
    
    Args:
        app: FastAPI application
        agent_name: Name of the agent
        agent_instance: Agent instance
    """
    compatibility_layer = ADKCompatibilityLayer(agent_name, agent_instance)
    
    @app.post("/run")
    async def adk_run_endpoint(request: ADKRunRequest) -> ADKResponse:
        """ADK-compatible /run endpoint"""
        return await compatibility_layer.process_adk_request(request)
    
    @app.post("/run_sse")
    async def adk_run_sse_endpoint(request: ADKRunRequest):
        """ADK-compatible streaming /run_sse endpoint"""
        async def event_generator():
            async for event in compatibility_layer.process_adk_streaming_request(request):
                yield f"data: {event.json()}\n\n"
        
        return StreamingResponse(
            event_generator(),
            media_type="text/plain",
            headers={"Cache-Control": "no-cache", "Connection": "keep-alive"}
        )
    
    # Session management endpoints (ADK style)
    @app.post("/apps/{app_name}/users/{user_id}/sessions/{session_id}")
    async def create_session(app_name: str, user_id: str, session_id: str):
        """Create or update session"""
        compatibility_layer.sessions[session_id] = {
            "app_name": app_name,
            "user_id": user_id,
            "created_at": datetime.now().isoformat(),
            "messages": []
        }
        return {"session_id": session_id, "status": "created"}
    
    @app.get("/apps/{app_name}/users/{user_id}/sessions")
    async def list_sessions(app_name: str, user_id: str):
        """List sessions for user"""
        user_sessions = {
            session_id: session_data 
            for session_id, session_data in compatibility_layer.sessions.items()
            if session_data.get("user_id") == user_id and session_data.get("app_name") == app_name
        }
        return {"sessions": user_sessions}


# Utility functions for manual conversion
def convert_curl_to_adk_format(message: str, agent_name: str = "agent") -> str:
    """
    Generate curl command for ADK API server format.
    
    Args:
        message: Message to send
        agent_name: Name of the agent
        
    Returns:
        Curl command string
    """
    adk_request = {
        "app_name": agent_name,
        "user_id": "test-user",
        "session_id": f"test-session-{int(datetime.now().timestamp())}",
        "new_message": {
            "role": "user",
            "parts": [{"text": message}]
        }
    }
    
    return f"""curl -X POST http://localhost:8000/run \\
  -H "Content-Type: application/json" \\
  -d '{json.dumps(adk_request, indent=2)}'"""


if __name__ == "__main__":
    # Example usage
    print("ADK Compatibility Layer")
    print("=" * 40)
    
    # Example curl command
    example_curl = convert_curl_to_adk_format("Calculate 2 + 2", "calculator")
    print("Example ADK request:")
    print(example_curl)