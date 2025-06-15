"""Streaming Response Module for real-time agent outputs."""

import logging
from typing import Dict, Any, List
from agents.master_architect.modules.base_module import BaseModule

logger = logging.getLogger(__name__)


class StreamingModule(BaseModule):
    """Enable real-time streaming responses for agents."""
    
    def __init__(self):
        super().__init__()
        self.name = "streaming_module"
        self.description = "Enable real-time streaming responses with markdown parsing"
        self.dependencies = ["aiostream>=0.5.0", "markdown-it-py>=3.0.0"]
        self.imports = ["asyncio", "aiostream", "markdown_it", "queue", "threading"]
    
    def generate_code(self, config: Dict[str, Any]) -> str:
        """Generate streaming response code."""
        buffer_size = config.get('buffer_size', 1024)
        flush_interval = config.get('flush_interval', 0.1)
        enable_markdown = config.get('enable_markdown_parsing', True)
        enable_chunks = config.get('enable_chunking', True)
        
        return f'''
    # Streaming Response Module
    
    def _init_streaming(self):
        """Initialize streaming components."""
        self.stream_buffer_size = {buffer_size}
        self.stream_flush_interval = {flush_interval}
        self.enable_markdown_parsing = {enable_markdown}
        self.enable_chunking = {enable_chunks}
        self.active_streams = {{}}
        
        # Initialize markdown parser if enabled
        if self.enable_markdown_parsing:
            from markdown_it import MarkdownIt
            self.md_parser = MarkdownIt()
    
    async def stream_response(self, response_generator, session_id: str, format_type: str = "text") -> None:
        """Stream response in real-time.
        
        Args:
            response_generator: Async generator yielding response chunks
            session_id: Session identifier for the stream
            format_type: Format type (text, markdown, json)
        """
        import asyncio
        from aiostream import stream
        
        # Create stream buffer
        stream_buffer = []
        stream_id = f"{{session_id}}_{{int(time.time())}}"
        
        # Initialize stream state
        self.active_streams[stream_id] = {{
            "buffer": stream_buffer,
            "complete": False,
            "format": format_type,
            "chunks_sent": 0,
            "bytes_sent": 0
        }}
        
        try:
            async for chunk in response_generator:
                # Add to buffer
                stream_buffer.append(chunk)
                
                # Process buffer if threshold reached
                if len(stream_buffer) >= self.stream_buffer_size // 100:
                    await self._flush_stream_buffer(stream_id)
                
                # Small delay to prevent overwhelming
                await asyncio.sleep(0.001)
            
            # Final flush
            await self._flush_stream_buffer(stream_id, final=True)
            
        except Exception as e:
            logger.error(f"Streaming error: {{str(e)}}")
            self.active_streams[stream_id]["error"] = str(e)
        finally:
            self.active_streams[stream_id]["complete"] = True
    
    async def _flush_stream_buffer(self, stream_id: str, final: bool = False):
        """Flush the stream buffer."""
        if stream_id not in self.active_streams:
            return
        
        stream_state = self.active_streams[stream_id]
        buffer = stream_state["buffer"]
        
        if not buffer and not final:
            return
        
        # Combine buffer chunks
        combined_text = "".join(buffer)
        
        # Apply formatting based on type
        if stream_state["format"] == "markdown" and self.enable_markdown_parsing:
            formatted_output = self._format_markdown_stream(combined_text, final)
        else:
            formatted_output = combined_text
        
        # Send formatted output
        if formatted_output:
            await self._send_stream_chunk(stream_id, formatted_output)
            stream_state["chunks_sent"] += 1
            stream_state["bytes_sent"] += len(formatted_output)
        
        # Clear buffer
        buffer.clear()
    
    def _format_markdown_stream(self, text: str, is_final: bool) -> str:
        """Format markdown for streaming output."""
        # For streaming, we need to handle partial markdown
        # This is a simplified version - in production, use a proper streaming markdown parser
        
        lines = text.split('\\n')
        formatted_lines = []
        
        for line in lines:
            # Handle code blocks specially
            if line.startswith('```'):
                formatted_lines.append(line)
            elif line.startswith('#'):
                # Headers
                formatted_lines.append(line)
            elif line.startswith('- ') or line.startswith('* '):
                # Lists
                formatted_lines.append(line)
            else:
                # Regular text
                formatted_lines.append(line)
        
        return '\\n'.join(formatted_lines)
    
    async def _send_stream_chunk(self, stream_id: str, chunk: str):
        """Send a stream chunk to the client."""
        # This is where you'd integrate with your actual streaming transport
        # For now, we'll just log it
        logger.debug(f"Stream {{stream_id}} chunk: {{len(chunk)}} bytes")
        
        # In a real implementation, this would send to:
        # - WebSocket connection
        # - Server-Sent Events (SSE)
        # - gRPC stream
        # - HTTP/2 Server Push
        
        # Example WebSocket implementation:
        # if hasattr(self, 'websocket_connections'):
        #     for ws in self.websocket_connections.get(stream_id, []):
        #         await ws.send_json({{
        #             "type": "stream_chunk",
        #             "stream_id": stream_id,
        #             "data": chunk
        #         }})
    
    async def create_streaming_response(self, request: str, session_id: str):
        """Create a streaming response for a request.
        
        Args:
            request: User request
            session_id: Session identifier
            
        Returns:
            Stream ID for tracking
        """
        stream_id = f"{{session_id}}_{{int(time.time() * 1000)}}"
        
        async def response_generator():
            # This would integrate with your LLM to get streaming tokens
            # For demonstration, we'll simulate streaming
            
            response_parts = [
                "I'll help you with that. ",
                "Let me analyze your request... ",
                "\\n\\n",
                "Here's what I found:\\n",
                "1. First point about your query\\n",
                "2. Second point with more details\\n",
                "3. Final recommendations\\n",
                "\\n",
                "Is there anything else you'd like to know?"
            ]
            
            for part in response_parts:
                yield part
                await asyncio.sleep(0.1)  # Simulate processing time
        
        # Start streaming in background
        asyncio.create_task(
            self.stream_response(response_generator(), session_id, "markdown")
        )
        
        return stream_id
    
    def get_stream_status(self, stream_id: str) -> Dict[str, Any]:
        """Get status of a stream.
        
        Args:
            stream_id: Stream identifier
            
        Returns:
            Stream status information
        """
        if stream_id not in self.active_streams:
            return {{"status": "not_found"}}
        
        stream_state = self.active_streams[stream_id]
        return {{
            "status": "complete" if stream_state["complete"] else "active",
            "chunks_sent": stream_state["chunks_sent"],
            "bytes_sent": stream_state["bytes_sent"],
            "format": stream_state["format"],
            "error": stream_state.get("error")
        }}
    
    async def cancel_stream(self, stream_id: str) -> bool:
        """Cancel an active stream.
        
        Args:
            stream_id: Stream identifier
            
        Returns:
            Success status
        """
        if stream_id in self.active_streams:
            self.active_streams[stream_id]["complete"] = True
            self.active_streams[stream_id]["cancelled"] = True
            return True
        return False
    
    def cleanup_old_streams(self, max_age_seconds: int = 3600):
        """Clean up old completed streams."""
        current_time = time.time()
        to_remove = []
        
        for stream_id, state in self.active_streams.items():
            # Extract timestamp from stream_id
            try:
                stream_timestamp = int(stream_id.split('_')[-1]) / 1000
                if state["complete"] and (current_time - stream_timestamp) > max_age_seconds:
                    to_remove.append(stream_id)
            except:
                pass
        
        for stream_id in to_remove:
            del self.active_streams[stream_id]
        
        if to_remove:
            logger.info(f"Cleaned up {{len(to_remove)}} old streams")
'''
    
    def generate_imports(self) -> List[str]:
        """Generate import statements."""
        return [
            "import asyncio",
            "import time",
            "from aiostream import stream",
            "from typing import Dict, Any, AsyncGenerator",
            "import logging"
        ]
    
    def get_initialization_code(self, config: Dict[str, Any]) -> str:
        """Generate initialization code."""
        return """
        # Initialize streaming components
        self._init_streaming()
        
        # Start cleanup task
        asyncio.create_task(self._stream_cleanup_task())"""
    
    def get_method_definitions(self, config: Dict[str, Any]) -> str:
        """Get method definitions including cleanup task."""
        base_code = self.generate_code(config)
        
        cleanup_task = '''
    
    async def _stream_cleanup_task(self):
        """Periodically clean up old streams."""
        while True:
            await asyncio.sleep(300)  # Every 5 minutes
            self.cleanup_old_streams()
'''
        
        return base_code + cleanup_task
    
    def validate_config(self, config: Dict[str, Any]) -> bool:
        """Validate streaming configuration."""
        buffer_size = config.get('buffer_size', 1024)
        if not isinstance(buffer_size, int) or buffer_size < 128:
            logger.error("Buffer size must be an integer >= 128")
            return False
        
        flush_interval = config.get('flush_interval', 0.1)
        if not isinstance(flush_interval, (int, float)) or flush_interval <= 0:
            logger.error("Flush interval must be a positive number")
            return False
        
        return True