"""A2A (Agent-to-Agent) Connector for Master Architect V2.0 Enhanced.

Enables communication and collaboration between agents.
"""

from typing import Dict, List, Any, Optional, Callable
from dataclasses import dataclass
from datetime import datetime
import asyncio
import logging
from enum import Enum
import json

logger = logging.getLogger(__name__)


class MessageType(str, Enum):
    """Types of A2A messages."""
    REQUEST = "request"
    RESPONSE = "response"
    BROADCAST = "broadcast"
    NOTIFICATION = "notification"
    COLLABORATION = "collaboration"
    SYNC = "sync"


@dataclass
class A2AMessage:
    """Message format for agent communication."""
    id: str
    from_agent: str
    to_agent: str  # Can be "broadcast" for all agents
    message_type: MessageType
    payload: Dict[str, Any]
    timestamp: datetime
    reply_to: Optional[str] = None
    timeout: Optional[int] = 30
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            'id': self.id,
            'from_agent': self.from_agent,
            'to_agent': self.to_agent,
            'message_type': self.message_type.value,
            'payload': self.payload,
            'timestamp': self.timestamp.isoformat(),
            'reply_to': self.reply_to,
            'timeout': self.timeout
        }


@dataclass
class AgentCapability:
    """Agent capability registration."""
    agent_id: str
    name: str
    capabilities: List[str]
    protocols: List[str]
    status: str = "active"
    endpoints: Dict[str, str] = None
    
    def __post_init__(self):
        if self.endpoints is None:
            self.endpoints = {}


class MessageBus:
    """Central message bus for agent communication."""
    
    def __init__(self):
        self.subscribers = {}
        self.message_queue = asyncio.Queue()
        self.message_history = []
        self.active = False
        self._processor_task = None
    
    async def start(self):
        """Start message bus processing."""
        self.active = True
        self._processor_task = asyncio.create_task(self._process_messages())
        logger.info("Message bus started")
    
    async def stop(self):
        """Stop message bus processing."""
        self.active = False
        if self._processor_task:
            await self._processor_task
        logger.info("Message bus stopped")
    
    async def publish(self, message: A2AMessage):
        """Publish message to bus."""
        await self.message_queue.put(message)
        
        # Store in history
        self.message_history.append(message)
        if len(self.message_history) > 1000:
            self.message_history = self.message_history[-900:]
    
    def subscribe(self, agent_id: str, handler: Callable):
        """Subscribe agent to messages."""
        self.subscribers[agent_id] = handler
        logger.debug(f"Agent {agent_id} subscribed to message bus")
    
    def unsubscribe(self, agent_id: str):
        """Unsubscribe agent from messages."""
        if agent_id in self.subscribers:
            del self.subscribers[agent_id]
            logger.debug(f"Agent {agent_id} unsubscribed from message bus")
    
    async def _process_messages(self):
        """Process messages from queue."""
        while self.active:
            try:
                message = await asyncio.wait_for(
                    self.message_queue.get(), 
                    timeout=1.0
                )
                
                # Route message
                if message.to_agent == "broadcast":
                    # Send to all agents except sender
                    for agent_id, handler in self.subscribers.items():
                        if agent_id != message.from_agent:
                            asyncio.create_task(handler(message))
                else:
                    # Send to specific agent
                    handler = self.subscribers.get(message.to_agent)
                    if handler:
                        asyncio.create_task(handler(message))
                    else:
                        logger.warning(f"No handler for agent: {message.to_agent}")
                        
            except asyncio.TimeoutError:
                continue
            except Exception as e:
                logger.error(f"Error processing message: {e}")


class AgentRegistry:
    """Registry for agent capabilities and discovery."""
    
    def __init__(self):
        self.agents = {}
        self.capability_index = {}  # capability -> [agent_ids]
    
    async def register(self, capability: AgentCapability):
        """Register agent capabilities."""
        self.agents[capability.agent_id] = capability
        
        # Index capabilities
        for cap in capability.capabilities:
            if cap not in self.capability_index:
                self.capability_index[cap] = []
            if capability.agent_id not in self.capability_index[cap]:
                self.capability_index[cap].append(capability.agent_id)
        
        logger.info(f"Registered agent: {capability.agent_id} with {len(capability.capabilities)} capabilities")
    
    async def unregister(self, agent_id: str):
        """Unregister agent."""
        if agent_id in self.agents:
            capability = self.agents[agent_id]
            
            # Remove from capability index
            for cap in capability.capabilities:
                if cap in self.capability_index:
                    self.capability_index[cap] = [
                        aid for aid in self.capability_index[cap] 
                        if aid != agent_id
                    ]
            
            del self.agents[agent_id]
            logger.info(f"Unregistered agent: {agent_id}")
    
    def find_agents_by_capability(self, capability: str) -> List[str]:
        """Find agents with specific capability."""
        return self.capability_index.get(capability, [])
    
    def get_agent(self, agent_id: str) -> Optional[AgentCapability]:
        """Get agent information."""
        return self.agents.get(agent_id)
    
    def get_all_agents(self) -> Dict[str, AgentCapability]:
        """Get all registered agents."""
        return self.agents.copy()


class A2AProtocol:
    """A2A Protocol implementation."""
    
    def __init__(self):
        self.registry = AgentRegistry()
        self.message_bus = MessageBus()
        self.pending_requests = {}
        self.message_counter = 0
    
    async def start(self):
        """Start A2A protocol."""
        await self.message_bus.start()
        logger.info("A2A Protocol started")
    
    async def stop(self):
        """Stop A2A protocol."""
        await self.message_bus.stop()
        logger.info("A2A Protocol stopped")
    
    async def register_agent(self, agent_id: str, name: str, 
                           capabilities: List[str], 
                           message_handler: Callable) -> AgentCapability:
        """Register an agent with A2A protocol."""
        # Create capability registration
        capability = AgentCapability(
            agent_id=agent_id,
            name=name,
            capabilities=capabilities,
            protocols=["a2a", "rpc", "pubsub"]
        )
        
        # Register with registry
        await self.registry.register(capability)
        
        # Subscribe to message bus
        self.message_bus.subscribe(agent_id, message_handler)
        
        return capability
    
    async def send_request(self, from_agent: str, to_agent: str, 
                         payload: Dict[str, Any], timeout: int = 30) -> Any:
        """Send request and wait for response."""
        # Generate message ID
        message_id = f"{from_agent}_{self.message_counter}"
        self.message_counter += 1
        
        # Create request message
        message = A2AMessage(
            id=message_id,
            from_agent=from_agent,
            to_agent=to_agent,
            message_type=MessageType.REQUEST,
            payload=payload,
            timestamp=datetime.now(),
            timeout=timeout
        )
        
        # Create response future
        response_future = asyncio.Future()
        self.pending_requests[message_id] = response_future
        
        # Send message
        await self.message_bus.publish(message)
        
        try:
            # Wait for response
            response = await asyncio.wait_for(response_future, timeout=timeout)
            return response
        except asyncio.TimeoutError:
            logger.error(f"Request timeout: {message_id}")
            raise
        finally:
            # Clean up
            if message_id in self.pending_requests:
                del self.pending_requests[message_id]
    
    async def send_response(self, original_message: A2AMessage, 
                          response_payload: Dict[str, Any]):
        """Send response to a request."""
        response = A2AMessage(
            id=f"resp_{original_message.id}",
            from_agent=original_message.to_agent,
            to_agent=original_message.from_agent,
            message_type=MessageType.RESPONSE,
            payload=response_payload,
            timestamp=datetime.now(),
            reply_to=original_message.id
        )
        
        await self.message_bus.publish(response)
    
    async def broadcast(self, from_agent: str, payload: Dict[str, Any]):
        """Broadcast message to all agents."""
        message = A2AMessage(
            id=f"broadcast_{from_agent}_{self.message_counter}",
            from_agent=from_agent,
            to_agent="broadcast",
            message_type=MessageType.BROADCAST,
            payload=payload,
            timestamp=datetime.now()
        )
        self.message_counter += 1
        
        await self.message_bus.publish(message)
    
    def handle_response(self, message: A2AMessage):
        """Handle response messages."""
        if message.reply_to and message.reply_to in self.pending_requests:
            future = self.pending_requests[message.reply_to]
            if not future.done():
                future.set_result(message.payload)


class A2AConnector:
    """High-level A2A connector for agents."""
    
    def __init__(self, protocol: A2AProtocol):
        self.protocol = protocol
        self.agent_id = None
        self.agent_name = None
        self.message_handlers = {}
    
    async def connect(self, agent_id: str, agent_name: str, 
                     capabilities: List[str]) -> AgentCapability:
        """Connect agent to A2A network."""
        self.agent_id = agent_id
        self.agent_name = agent_name
        
        # Register with protocol
        capability = await self.protocol.register_agent(
            agent_id=agent_id,
            name=agent_name,
            capabilities=capabilities,
            message_handler=self._handle_message
        )
        
        logger.info(f"Agent {agent_name} connected to A2A network")
        return capability
    
    async def disconnect(self):
        """Disconnect from A2A network."""
        if self.agent_id:
            await self.protocol.registry.unregister(self.agent_id)
            self.protocol.message_bus.unsubscribe(self.agent_id)
            logger.info(f"Agent {self.agent_name} disconnected from A2A network")
    
    async def request_collaboration(self, target_agent: str, 
                                  task: Dict[str, Any]) -> Any:
        """Request collaboration from another agent."""
        return await self.protocol.send_request(
            from_agent=self.agent_id,
            to_agent=target_agent,
            payload={
                'type': 'collaboration_request',
                'task': task
            }
        )
    
    async def find_agent_for_capability(self, capability: str) -> Optional[str]:
        """Find agent with specific capability."""
        agents = self.protocol.registry.find_agents_by_capability(capability)
        return agents[0] if agents else None
    
    async def broadcast_status(self, status: Dict[str, Any]):
        """Broadcast status update."""
        await self.protocol.broadcast(
            from_agent=self.agent_id,
            payload={
                'type': 'status_update',
                'status': status
            }
        )
    
    def on_message(self, message_type: str, handler: Callable):
        """Register message handler."""
        self.message_handlers[message_type] = handler
    
    async def _handle_message(self, message: A2AMessage):
        """Handle incoming messages."""
        payload_type = message.payload.get('type', 'unknown')
        
        # Check for registered handler
        handler = self.message_handlers.get(payload_type)
        if handler:
            result = await handler(message)
            
            # Send response if this was a request
            if message.message_type == MessageType.REQUEST:
                await self.protocol.send_response(message, result)
        else:
            logger.warning(f"No handler for message type: {payload_type}")


# Example usage patterns
"""
# Initialize A2A Protocol
protocol = A2AProtocol()
await protocol.start()

# Create connector for an agent
connector = A2AConnector(protocol)
await connector.connect(
    agent_id="goal_planner_1",
    agent_name="Goal Planner Agent",
    capabilities=["planning", "decomposition", "prioritization"]
)

# Register message handler
async def handle_collaboration(message):
    task = message.payload.get('task')
    # Process collaboration request
    return {'status': 'accepted', 'plan': {...}}

connector.on_message('collaboration_request', handle_collaboration)

# Request collaboration
result = await connector.request_collaboration(
    target_agent="task_executor_1",
    task={'name': 'Execute plan', 'steps': [...]}
)

# Find agent by capability
executor_id = await connector.find_agent_for_capability("execution")

# Broadcast status
await connector.broadcast_status({'status': 'idle', 'capacity': 0.8})
"""