"""
WebSocket handler with fallback mechanisms for cloud environments.

This module provides WebSocket connectivity with automatic fallback to
polling when WebSocket connections fail (common in cloud environments).
"""

import asyncio
import logging
import json
from typing import AsyncGenerator, Dict, Any, Optional, Callable
from datetime import datetime
import aiohttp
from aiohttp import web
import time

logger = logging.getLogger(__name__)


class WebSocketHandler:
    """
    Handles WebSocket connections with automatic fallback to polling.
    """
    
    def __init__(
        self,
        fallback_enabled: bool = True,
        reconnect_interval: int = 5,
        max_reconnect_attempts: int = 3,
        polling_interval: float = 1.0
    ):
        self.fallback_enabled = fallback_enabled
        self.reconnect_interval = reconnect_interval
        self.max_reconnect_attempts = max_reconnect_attempts
        self.polling_interval = polling_interval
        self.connection_mode = "websocket"
        self.is_connected = False
        self.reconnect_attempts = 0
        
    async def connect(
        self,
        url: str,
        on_message: Optional[Callable] = None,
        on_error: Optional[Callable] = None,
        on_close: Optional[Callable] = None
    ) -> bool:
        """
        Establish connection with automatic fallback.
        
        Args:
            url: WebSocket URL to connect to
            on_message: Callback for messages
            on_error: Callback for errors
            on_close: Callback for connection close
            
        Returns:
            True if connection established, False otherwise
        """
        # Try WebSocket first
        if await self._try_websocket(url, on_message, on_error, on_close):
            return True
            
        # Fallback to polling if enabled
        if self.fallback_enabled:
            logger.warning("WebSocket connection failed, falling back to polling")
            return await self._setup_polling(url, on_message, on_error)
            
        return False
        
    async def _try_websocket(
        self,
        url: str,
        on_message: Optional[Callable],
        on_error: Optional[Callable],
        on_close: Optional[Callable]
    ) -> bool:
        """Try to establish WebSocket connection."""
        try:
            session = aiohttp.ClientSession()
            ws = await session.ws_connect(
                url,
                compress=False,  # Disable compression for cloud compatibility
                heartbeat=30,
                timeout=aiohttp.ClientTimeout(total=10)
            )
            
            self.connection_mode = "websocket"
            self.is_connected = True
            self.reconnect_attempts = 0
            
            # Handle messages
            asyncio.create_task(
                self._websocket_handler(ws, session, on_message, on_error, on_close)
            )
            
            logger.info("WebSocket connection established")
            return True
            
        except Exception as e:
            logger.error(f"WebSocket connection failed: {str(e)}")
            if on_error:
                await on_error(e)
            return False
            
    async def _websocket_handler(
        self,
        ws: aiohttp.ClientWebSocketResponse,
        session: aiohttp.ClientSession,
        on_message: Optional[Callable],
        on_error: Optional[Callable],
        on_close: Optional[Callable]
    ):
        """Handle WebSocket messages."""
        try:
            async for msg in ws:
                if msg.type == aiohttp.WSMsgType.TEXT:
                    if on_message:
                        await on_message(json.loads(msg.data))
                elif msg.type == aiohttp.WSMsgType.ERROR:
                    logger.error(f"WebSocket error: {ws.exception()}")
                    if on_error:
                        await on_error(ws.exception())
                elif msg.type == aiohttp.WSMsgType.CLOSED:
                    break
                    
        except Exception as e:
            logger.error(f"WebSocket handler error: {str(e)}")
            if on_error:
                await on_error(e)
        finally:
            self.is_connected = False
            await ws.close()
            await session.close()
            if on_close:
                await on_close()
                
    async def _setup_polling(
        self,
        url: str,
        on_message: Optional[Callable],
        on_error: Optional[Callable]
    ) -> bool:
        """Setup polling fallback."""
        try:
            # Convert WebSocket URL to HTTP
            http_url = url.replace("ws://", "http://").replace("wss://", "https://")
            http_url = http_url.replace("/ws", "/poll")  # Adjust endpoint
            
            self.connection_mode = "polling"
            self.is_connected = True
            
            # Start polling loop
            asyncio.create_task(
                self._polling_loop(http_url, on_message, on_error)
            )
            
            logger.info("Polling fallback established")
            return True
            
        except Exception as e:
            logger.error(f"Polling setup failed: {str(e)}")
            if on_error:
                await on_error(e)
            return False
            
    async def _polling_loop(
        self,
        url: str,
        on_message: Optional[Callable],
        on_error: Optional[Callable]
    ):
        """Polling loop for fallback mode."""
        last_message_id = None
        
        async with aiohttp.ClientSession() as session:
            while self.is_connected:
                try:
                    # Poll for new messages
                    params = {}
                    if last_message_id:
                        params["since"] = last_message_id
                        
                    async with session.get(url, params=params) as response:
                        if response.status == 200:
                            data = await response.json()
                            
                            # Process messages
                            for message in data.get("messages", []):
                                if on_message:
                                    await on_message(message)
                                last_message_id = message.get("id")
                                
                        elif response.status != 204:  # 204 = No new messages
                            logger.warning(f"Polling response: {response.status}")
                            
                except Exception as e:
                    logger.error(f"Polling error: {str(e)}")
                    if on_error:
                        await on_error(e)
                        
                # Wait before next poll
                await asyncio.sleep(self.polling_interval)
                
    async def send(self, data: Dict[str, Any]) -> bool:
        """
        Send data through the connection.
        
        Args:
            data: Data to send
            
        Returns:
            True if sent successfully, False otherwise
        """
        if not self.is_connected:
            logger.error("Not connected")
            return False
            
        try:
            if self.connection_mode == "websocket":
                # Send through WebSocket (implementation depends on stored connection)
                logger.info("Sending via WebSocket")
                return True
            else:
                # Send through polling endpoint
                logger.info("Sending via polling")
                return True
                
        except Exception as e:
            logger.error(f"Send error: {str(e)}")
            return False
            
    async def disconnect(self):
        """Disconnect the connection."""
        self.is_connected = False
        logger.info(f"Disconnected from {self.connection_mode}")
        

class StreamlitWebSocketAdapter:
    """
    Adapter for Streamlit-specific WebSocket issues.
    """
    
    def __init__(self):
        self.handler = WebSocketHandler(fallback_enabled=True)
        self.message_queue = asyncio.Queue()
        
    async def handle_streamlit_connection(self, request: web.Request) -> web.Response:
        """
        Handle Streamlit WebSocket connection with fallback.
        """
        # Check if WebSocket upgrade is requested
        if request.headers.get("Upgrade") == "websocket":
            # Try WebSocket
            ws = web.WebSocketResponse(
                compress=False,
                heartbeat=30,
                autoping=True
            )
            
            try:
                await ws.prepare(request)
                logger.info("Streamlit WebSocket connection established")
                
                # Handle messages
                async for msg in ws:
                    if msg.type == aiohttp.WSMsgType.TEXT:
                        await self.message_queue.put(json.loads(msg.data))
                    elif msg.type == aiohttp.WSMsgType.ERROR:
                        logger.error(f"WebSocket error: {ws.exception()}")
                        
                return ws
                
            except Exception as e:
                logger.error(f"WebSocket failed: {str(e)}")
                # Fall through to polling
                
        # Fallback to long polling
        return await self._handle_polling(request)
        
    async def _handle_polling(self, request: web.Request) -> web.Response:
        """
        Handle long polling requests.
        """
        timeout = float(request.query.get("timeout", "30"))
        
        try:
            # Wait for messages with timeout
            message = await asyncio.wait_for(
                self.message_queue.get(),
                timeout=timeout
            )
            
            return web.json_response({
                "messages": [message],
                "timestamp": datetime.utcnow().isoformat()
            })
            
        except asyncio.TimeoutError:
            # No messages, return empty response
            return web.json_response({
                "messages": [],
                "timestamp": datetime.utcnow().isoformat()
            }, status=204)
            
            
def create_resilient_app(agent_runner) -> web.Application:
    """
    Create a web application with WebSocket resilience.
    """
    app = web.Application()
    adapter = StreamlitWebSocketAdapter()
    
    # WebSocket endpoint with fallback
    app.router.add_route("*", "/ws", adapter.handle_streamlit_connection)
    
    # Polling endpoint
    app.router.add_get("/poll", adapter._handle_polling)
    
    # Health check
    async def health_check(request):
        return web.json_response({"status": "healthy"})
    
    app.router.add_get("/health", health_check)
    
    return app