from typing import AsyncGenerator, Dict, Any, Optional
from google.adk.runners import Runner
import logging
import json
from datetime import datetime
import asyncio
import aiohttp

logger = logging.getLogger(__name__)


class StreamingHandler:
    """
    Handles streaming responses from Google ADK agents with WebSocket resilience.
    """
    
    def __init__(self, runner: Runner, enable_fallback: bool = True):
        self.runner = runner
        self.enable_fallback = enable_fallback
        self.connection_failures = 0
        self.max_failures = 3
    
    async def stream_response(
        self,
        message: str,
        session_id: str = None,
        format_json: bool = False
    ) -> AsyncGenerator[Dict[str, Any], None]:
        """
        Stream responses from the agent runner with WebSocket resilience.
        
        Args:
            message: The input message
            session_id: Session identifier
            format_json: Whether to format responses as JSON
            
        Yields:
            Dictionaries containing response chunks
        """
        try:
            # Try normal streaming
            async for result in self.runner.run(message, session_id=session_id):
                chunk = await self._format_chunk(result, format_json)
                if chunk:
                    yield chunk
            # Reset failure count on success
            self.connection_failures = 0
            
        except (aiohttp.ClientError, asyncio.TimeoutError) as e:
            # Handle WebSocket/connection errors specifically
            self.connection_failures += 1
            logger.error(f"Connection error during streaming (attempt {self.connection_failures}): {str(e)}")
            
            if self.enable_fallback and self.connection_failures <= self.max_failures:
                # Try fallback approach
                logger.info("Attempting fallback streaming method...")
                async for chunk in self._fallback_stream(message, session_id, format_json):
                    yield chunk
            else:
                yield {
                    "type": "error",
                    "content": f"Connection failed: {str(e)}",
                    "timestamp": datetime.utcnow().isoformat(),
                    "retry_available": self.connection_failures < self.max_failures
                }
                
        except Exception as e:
            logger.error(f"Error during streaming: {str(e)}")
            yield {
                "type": "error",
                "content": str(e),
                "timestamp": datetime.utcnow().isoformat()
            }
    
    async def _format_chunk(self, result, format_json: bool) -> Dict[str, Any]:
        """
        Format a single result chunk.
        """
        chunk = {
            "timestamp": datetime.utcnow().isoformat()
        }
        
        # Handle different result types
        result_type = result.__class__.__name__ if hasattr(result, "__class__") else "unknown"
        
        if result_type == "TextResponse":
            chunk.update({
                "type": "text",
                "content": result.text,
                "partial": getattr(result, "partial", False)
            })
        
        elif result_type == "ToolCall":
            chunk.update({
                "type": "tool_call",
                "tool_name": result.tool_name,
                "args": result.args,
                "result": getattr(result, "result", None)
            })
        
        elif result_type == "Artifact":
            chunk.update({
                "type": "artifact",
                "name": result.name,
                "artifact_type": result.type,
                "data": result.data,
                "metadata": getattr(result, "metadata", {})
            })
        
        elif result_type == "Error":
            chunk.update({
                "type": "error",
                "content": result.message,
                "error_code": getattr(result, "code", None)
            })
        
        else:
            # Generic handling
            chunk.update({
                "type": result_type.lower(),
                "content": str(result)
            })
        
        # Format as JSON string if requested
        if format_json:
            return {"data": json.dumps(chunk)}
        
        return chunk
    
    async def _fallback_stream(
        self,
        message: str,
        session_id: str,
        format_json: bool
    ) -> AsyncGenerator[Dict[str, Any], None]:
        """
        Fallback streaming method for when WebSocket fails.
        Uses a polling approach to collect the full response.
        """
        try:
            # Collect full response with shorter timeout
            full_response = await self.collect_full_response(
                message, session_id
            )
            
            # Yield as a single chunk
            if format_json:
                yield {"data": json.dumps(full_response)}
            else:
                yield full_response
                
        except Exception as e:
            logger.error(f"Fallback stream failed: {str(e)}")
            yield {
                "type": "error",
                "content": f"Fallback failed: {str(e)}",
                "timestamp": datetime.utcnow().isoformat()
            }
    
    async def collect_full_response(
        self,
        message: str,
        session_id: str = None
    ) -> Dict[str, Any]:
        """
        Collect the full response from streaming chunks.
        """
        chunks = []
        async for chunk in self.stream_response(message, session_id, format_json=False):
            chunks.append(chunk)
        
        # Combine chunks into a single response
        return self._combine_chunks(chunks)
    
    def _combine_chunks(self, chunks: list) -> Dict[str, Any]:
        """
        Combine streaming chunks into a single response.
        """
        text_parts = []
        tool_calls = []
        artifacts = []
        errors = []
        
        for chunk in chunks:
            chunk_type = chunk.get("type", "unknown")
            
            if chunk_type == "text":
                text_parts.append(chunk.get("content", ""))
            elif chunk_type == "tool_call":
                tool_calls.append(chunk)
            elif chunk_type == "artifact":
                artifacts.append(chunk)
            elif chunk_type == "error":
                errors.append(chunk.get("content", "Unknown error"))
        
        # Combine text parts
        full_text = "".join(text_parts).strip()
        
        return {
            "message": full_text,
            "tool_calls": tool_calls,
            "artifacts": artifacts,
            "errors": errors,
            "chunk_count": len(chunks),
            "timestamp": datetime.utcnow().isoformat(),
            "connection_mode": "websocket" if self.connection_failures == 0 else "fallback"
        }
        
    async def health_check(self) -> Dict[str, Any]:
        """
        Check the health of the streaming connection.
        """
        return {
            "healthy": self.connection_failures < self.max_failures,
            "connection_failures": self.connection_failures,
            "fallback_enabled": self.enable_fallback,
            "timestamp": datetime.utcnow().isoformat()
        }