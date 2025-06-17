"""Sacred Space Controller for secure agent isolation and orchestration."""

import logging
from typing import Dict, Any, List, Optional, Tuple, Set
import json
import asyncio
import hashlib
import time
import uuid
from collections import defaultdict
from contextlib import asynccontextmanager
from agents.master_architect.modules.base_module import BaseModule

logger = logging.getLogger(__name__)


class SacredSpaceController(BaseModule):
    """Manages isolated environments for secure agent execution and interaction."""
    
    def __init__(self):
        super().__init__()
        self.name = "sacred_space_controller"
        self.description = "Secure environment isolation, resource management, and agent orchestration"
        self.dependencies = ["aiofiles>=23.0.0", "psutil>=5.9.0"]
        self.imports = ["logging", "json", "asyncio", "hashlib", "time", "collections", "contextlib", "typing", "uuid", "psutil"]
    
    def generate_code(self, config: Dict[str, Any]) -> str:
        """Generate sacred space controller code."""
        enable_isolation = config.get('enable_isolation', True)
        enable_resource_limits = config.get('enable_resource_limits', True)
        enable_communication_control = config.get('enable_communication_control', True)
        enable_state_management = config.get('enable_state_management', True)
        max_concurrent_spaces = config.get('max_concurrent_spaces', 10)
        
        return f'''
    # Sacred Space Controller Module
    
    def _initialize_sacred_space_controller(self):
        """Initialize sacred space controller components."""
        self.enable_isolation = {enable_isolation}
        self.enable_resource_limits = {enable_resource_limits}
        self.enable_communication_control = {enable_communication_control}
        self.enable_state_management = {enable_state_management}
        self.max_concurrent_spaces = {max_concurrent_spaces}
        
        # Sacred space registry
        self.sacred_spaces = {{}}
        self.space_resources = defaultdict(dict)
        self.space_communications = defaultdict(list)
        self.space_states = defaultdict(dict)
        
        # Resource pools
        self.resource_pools = self._initialize_resource_pools()
        self.communication_channels = defaultdict(asyncio.Queue)
        self.space_locks = defaultdict(asyncio.Lock)
        
        # Security policies
        self.isolation_policies = self._load_isolation_policies()
        self.communication_policies = self._load_communication_policies()
        
        logger.info(f"Sacred space controller initialized with max spaces: {{self.max_concurrent_spaces}}")
    
    def _initialize_resource_pools(self) -> Dict[str, Any]:
        """Initialize resource allocation pools."""
        return {{
            "cpu": {{
                "total_cores": psutil.cpu_count(),
                "allocated": 0,
                "reservations": {{}}
            }},
            "memory": {{
                "total_gb": psutil.virtual_memory().total / (1024**3),
                "allocated_gb": 0,
                "reservations": {{}}
            }},
            "storage": {{
                "total_gb": 100,  # Configurable limit
                "allocated_gb": 0,
                "reservations": {{}}
            }},
            "network": {{
                "bandwidth_mbps": 1000,  # Configurable limit
                "allocated_mbps": 0,
                "reservations": {{}}
            }}
        }}
    
    def _load_isolation_policies(self) -> Dict[str, Dict[str, Any]]:
        """Load isolation and security policies."""
        return {{
            "strict": {{
                "network_access": False,
                "file_system_access": "read_only",
                "process_creation": False,
                "memory_isolation": True,
                "cpu_isolation": True,
                "communication": "internal_only"
            }},
            "moderate": {{
                "network_access": "filtered",
                "file_system_access": "sandboxed",
                "process_creation": "limited",
                "memory_isolation": True,
                "cpu_isolation": False,
                "communication": "monitored"
            }},
            "relaxed": {{
                "network_access": True,
                "file_system_access": "full",
                "process_creation": True,
                "memory_isolation": False,
                "cpu_isolation": False,
                "communication": "unrestricted"
            }}
        }}
    
    def _load_communication_policies(self) -> Dict[str, Dict[str, Any]]:
        """Load inter-space communication policies."""
        return {{
            "broadcast": {{
                "allowed": True,
                "rate_limit": 100,  # messages per minute
                "size_limit": 1024 * 1024,  # 1MB
                "encryption": False
            }},
            "direct": {{
                "allowed": True,
                "authentication_required": True,
                "rate_limit": 1000,
                "size_limit": 10 * 1024 * 1024,  # 10MB
                "encryption": True
            }},
            "query": {{
                "allowed": True,
                "timeout": 30,  # seconds
                "retry_limit": 3,
                "cache_results": True
            }}
        }}
    
    async def create_sacred_space(self, space_config: Dict[str, Any]) -> Dict[str, Any]:
        """Create a new sacred space for agent execution.
        
        Args:
            space_config: Configuration for the sacred space
            
        Returns:
            Dict containing space details and access credentials
        """
        if not self.enable_isolation:
            return {{"error": "Sacred space isolation is disabled"}}
        
        # Check concurrent space limit
        if len(self.sacred_spaces) >= self.max_concurrent_spaces:
            return {{
                "error": "Maximum concurrent spaces reached",
                "limit": self.max_concurrent_spaces
            }}
        
        # Generate space ID
        space_id = self._generate_space_id(space_config)
        
        # Validate and allocate resources
        resource_allocation = await self._allocate_resources(space_id, space_config)
        if "error" in resource_allocation:
            return resource_allocation
        
        # Create space
        space = {{
            "id": space_id,
            "name": space_config.get("name", f"space_{{space_id[:8]}}"),
            "created_at": time.time(),
            "isolation_level": space_config.get("isolation_level", "moderate"),
            "agents": [],
            "resources": resource_allocation,
            "status": "active",
            "metadata": space_config.get("metadata", {{}})
        }}
        
        # Apply isolation policy
        isolation_policy = self.isolation_policies[space["isolation_level"]]
        space["isolation_policy"] = isolation_policy
        
        # Initialize space components
        self.sacred_spaces[space_id] = space
        self.space_states[space_id] = {{
            "agent_states": {{}},
            "shared_memory": {{}},
            "message_queue": [],
            "event_log": []
        }}
        
        # Create communication channel
        if self.enable_communication_control:
            self.communication_channels[space_id] = asyncio.Queue(maxsize=1000)
        
        logger.info(f"Created sacred space: {{space_id}} with isolation level: {{space['isolation_level']}}")
        
        return {{
            "space_id": space_id,
            "access_token": self._generate_access_token(space_id),
            "resources": resource_allocation,
            "isolation_level": space["isolation_level"],
            "status": "active"
        }}
    
    def _generate_space_id(self, config: Dict[str, Any]) -> str:
        """Generate unique space ID."""
        unique_string = f"{{config.get('name', '')}}_{time.time()}_{id(config)}"
        return hashlib.sha256(unique_string.encode()).hexdigest()[:16]
    
    def _generate_access_token(self, space_id: str) -> str:
        """Generate access token for space."""
        token_string = f"{{space_id}}_{time.time()}_{uuid.uuid4()}"
        return hashlib.sha256(token_string.encode()).hexdigest()
    
    async def _allocate_resources(self, space_id: str, config: Dict[str, Any]) -> Dict[str, Any]:
        """Allocate resources for sacred space."""
        if not self.enable_resource_limits:
            return {{"status": "unlimited"}}
        
        requested = config.get("resources", {{}})
        allocated = {{}}
        
        # CPU allocation
        cpu_request = requested.get("cpu_cores", 1)
        if self.resource_pools["cpu"]["allocated"] + cpu_request > self.resource_pools["cpu"]["total_cores"]:
            return {{"error": "Insufficient CPU resources"}}
        
        # Memory allocation
        memory_request = requested.get("memory_gb", 2)
        if self.resource_pools["memory"]["allocated_gb"] + memory_request > self.resource_pools["memory"]["total_gb"]:
            return {{"error": "Insufficient memory resources"}}
        
        # Storage allocation
        storage_request = requested.get("storage_gb", 10)
        if self.resource_pools["storage"]["allocated_gb"] + storage_request > self.resource_pools["storage"]["total_gb"]:
            return {{"error": "Insufficient storage resources"}}
        
        # Network allocation
        network_request = requested.get("network_mbps", 10)
        if self.resource_pools["network"]["allocated_mbps"] + network_request > self.resource_pools["network"]["bandwidth_mbps"]:
            return {{"error": "Insufficient network bandwidth"}}
        
        # Allocate resources
        self.resource_pools["cpu"]["allocated"] += cpu_request
        self.resource_pools["cpu"]["reservations"][space_id] = cpu_request
        allocated["cpu_cores"] = cpu_request
        
        self.resource_pools["memory"]["allocated_gb"] += memory_request
        self.resource_pools["memory"]["reservations"][space_id] = memory_request
        allocated["memory_gb"] = memory_request
        
        self.resource_pools["storage"]["allocated_gb"] += storage_request
        self.resource_pools["storage"]["reservations"][space_id] = storage_request
        allocated["storage_gb"] = storage_request
        
        self.resource_pools["network"]["allocated_mbps"] += network_request
        self.resource_pools["network"]["reservations"][space_id] = network_request
        allocated["network_mbps"] = network_request
        
        return allocated
    
    async def add_agent_to_space(self, space_id: str, agent_config: Dict[str, Any], 
                                access_token: str) -> Dict[str, Any]:
        """Add an agent to a sacred space.
        
        Args:
            space_id: ID of the sacred space
            agent_config: Agent configuration
            access_token: Access token for authentication
            
        Returns:
            Dict containing agent registration details
        """
        # Validate space and token
        if space_id not in self.sacred_spaces:
            return {{"error": "Space not found"}}
        
        space = self.sacred_spaces[space_id]
        
        # TODO: Validate access token in production
        
        # Check space capacity
        max_agents = space.get("resources", {{}}).get("max_agents", 10)
        if len(space["agents"]) >= max_agents:
            return {{"error": "Space agent capacity reached"}}
        
        # Create agent entry
        agent_id = self._generate_agent_id(agent_config)
        agent = {{
            "id": agent_id,
            "name": agent_config.get("name", f"agent_{{agent_id[:8]}}"),
            "type": agent_config.get("type", "standard"),
            "capabilities": agent_config.get("capabilities", []),
            "added_at": time.time(),
            "status": "active",
            "resource_usage": {{
                "cpu": 0.0,
                "memory_mb": 0,
                "messages_sent": 0,
                "messages_received": 0
            }}
        }}
        
        # Add to space
        space["agents"].append(agent)
        
        # Initialize agent state
        if self.enable_state_management:
            self.space_states[space_id]["agent_states"][agent_id] = {{
                "internal_state": {{}},
                "communication_log": [],
                "performance_metrics": {{}}
            }}
        
        logger.info(f"Added agent {{agent_id}} to space {{space_id}}")
        
        return {{
            "agent_id": agent_id,
            "space_id": space_id,
            "status": "registered",
            "capabilities": agent["capabilities"]
        }}
    
    def _generate_agent_id(self, config: Dict[str, Any]) -> str:
        """Generate unique agent ID."""
        unique_string = f"{{config.get('name', '')}}_{time.time()}_{id(config)}"
        return hashlib.sha256(unique_string.encode()).hexdigest()[:12]
    
    @asynccontextmanager
    async def agent_context(self, space_id: str, agent_id: str):
        """Context manager for agent execution within sacred space.
        
        Args:
            space_id: ID of the sacred space
            agent_id: ID of the agent
            
        Yields:
            Agent execution context
        """
        if space_id not in self.sacred_spaces:
            raise ValueError(f"Space {{space_id}} not found")
        
        space = self.sacred_spaces[space_id]
        agent = next((a for a in space["agents"] if a["id"] == agent_id), None)
        
        if not agent:
            raise ValueError(f"Agent {{agent_id}} not found in space {{space_id}}")
        
        # Acquire space lock
        async with self.space_locks[space_id]:
            # Create execution context
            context = {{
                "space_id": space_id,
                "agent_id": agent_id,
                "isolation_policy": space["isolation_policy"],
                "shared_memory": self.space_states[space_id]["shared_memory"],
                "message_queue": self.communication_channels.get(space_id),
                "start_time": time.time()
            }}
            
            try:
                # Update agent status
                agent["status"] = "executing"
                
                yield context
                
            finally:
                # Update resource usage
                execution_time = time.time() - context["start_time"]
                agent["resource_usage"]["cpu"] += execution_time
                
                # Update agent status
                agent["status"] = "active"
                
                # Log execution
                if self.enable_state_management:
                    self.space_states[space_id]["event_log"].append({{
                        "type": "execution",
                        "agent_id": agent_id,
                        "duration": execution_time,
                        "timestamp": time.time()
                    }})
    
    async def send_message(self, space_id: str, message: Dict[str, Any]) -> Dict[str, Any]:
        """Send message within or between sacred spaces.
        
        Args:
            space_id: Source space ID
            message: Message to send
            
        Returns:
            Dict containing send confirmation
        """
        if not self.enable_communication_control:
            return {{"error": "Communication control is disabled"}}
        
        if space_id not in self.sacred_spaces:
            return {{"error": "Space not found"}}
        
        # Validate message
        message_type = message.get("type", "direct")
        if message_type not in self.communication_policies:
            return {{"error": f"Unknown message type: {{message_type}}"}}
        
        policy = self.communication_policies[message_type]
        
        # Check message size
        message_size = len(json.dumps(message))
        if message_size > policy["size_limit"]:
            return {{"error": "Message exceeds size limit"}}
        
        # Apply rate limiting
        # TODO: Implement rate limiting
        
        # Route message
        target_space = message.get("target_space", space_id)
        
        if target_space == space_id:
            # Internal message
            await self._route_internal_message(space_id, message)
        else:
            # Cross-space message
            if not await self._check_cross_space_permission(space_id, target_space):
                return {{"error": "Cross-space communication not permitted"}}
            
            await self._route_cross_space_message(space_id, target_space, message)
        
        # Update metrics
        if "from_agent" in message:
            agent = next((a for a in self.sacred_spaces[space_id]["agents"] 
                         if a["id"] == message["from_agent"]), None)
            if agent:
                agent["resource_usage"]["messages_sent"] += 1
        
        return {{
            "status": "sent",
            "message_id": message.get("id", "unknown"),
            "timestamp": time.time()
        }}
    
    async def _route_internal_message(self, space_id: str, message: Dict[str, Any]) -> None:
        """Route message within a sacred space."""
        channel = self.communication_channels.get(space_id)
        if channel:
            await channel.put(message)
        
        # Log message
        if self.enable_state_management:
            self.space_states[space_id]["message_queue"].append({{
                "message": message,
                "timestamp": time.time(),
                "routed": True
            }})
    
    async def _route_cross_space_message(self, source_space: str, target_space: str, 
                                       message: Dict[str, Any]) -> None:
        """Route message between sacred spaces."""
        # Add routing information
        message["routing"] = {{
            "source_space": source_space,
            "target_space": target_space,
            "timestamp": time.time()
        }}
        
        # Route to target space
        target_channel = self.communication_channels.get(target_space)
        if target_channel:
            await target_channel.put(message)
    
    async def _check_cross_space_permission(self, source_space: str, 
                                          target_space: str) -> bool:
        """Check if cross-space communication is allowed."""
        source_policy = self.sacred_spaces[source_space]["isolation_policy"]
        target_policy = self.sacred_spaces[target_space]["isolation_policy"]
        
        # Check communication policies
        if source_policy["communication"] == "internal_only":
            return False
        
        if target_policy["communication"] == "internal_only":
            return False
        
        return True
    
    async def get_space_state(self, space_id: str, component: Optional[str] = None) -> Dict[str, Any]:
        """Get current state of a sacred space.
        
        Args:
            space_id: ID of the sacred space
            component: Optional specific component to retrieve
            
        Returns:
            Dict containing space state
        """
        if not self.enable_state_management:
            return {{"error": "State management is disabled"}}
        
        if space_id not in self.sacred_spaces:
            return {{"error": "Space not found"}}
        
        space = self.sacred_spaces[space_id]
        state = self.space_states[space_id]
        
        if component:
            if component in state:
                return {{
                    "space_id": space_id,
                    "component": component,
                    "data": state[component],
                    "timestamp": time.time()
                }}
            else:
                return {{"error": f"Component {{component}} not found"}}
        
        # Return full state
        return {{
            "space_id": space_id,
            "status": space["status"],
            "agents": len(space["agents"]),
            "active_agents": sum(1 for a in space["agents"] if a["status"] == "active"),
            "resource_usage": self._calculate_space_resource_usage(space_id),
            "message_queue_size": self.communication_channels[space_id].qsize() if space_id in self.communication_channels else 0,
            "state_components": list(state.keys()),
            "timestamp": time.time()
        }}
    
    def _calculate_space_resource_usage(self, space_id: str) -> Dict[str, Any]:
        """Calculate current resource usage for a space."""
        usage = {{
            "cpu_cores": self.resource_pools["cpu"]["reservations"].get(space_id, 0),
            "memory_gb": self.resource_pools["memory"]["reservations"].get(space_id, 0),
            "storage_gb": self.resource_pools["storage"]["reservations"].get(space_id, 0),
            "network_mbps": self.resource_pools["network"]["reservations"].get(space_id, 0)
        }}
        
        # Add agent-level usage
        space = self.sacred_spaces[space_id]
        total_cpu_time = sum(a["resource_usage"]["cpu"] for a in space["agents"])
        total_messages = sum(a["resource_usage"]["messages_sent"] for a in space["agents"])
        
        usage["agent_cpu_time"] = total_cpu_time
        usage["total_messages"] = total_messages
        
        return usage
    
    async def update_shared_memory(self, space_id: str, key: str, value: Any) -> Dict[str, Any]:
        """Update shared memory within a sacred space.
        
        Args:
            space_id: ID of the sacred space
            key: Memory key to update
            value: Value to store
            
        Returns:
            Dict containing update confirmation
        """
        if not self.enable_state_management:
            return {{"error": "State management is disabled"}}
        
        if space_id not in self.sacred_spaces:
            return {{"error": "Space not found"}}
        
        # Update shared memory
        async with self.space_locks[space_id]:
            self.space_states[space_id]["shared_memory"][key] = {{
                "value": value,
                "updated_at": time.time(),
                "update_count": self.space_states[space_id]["shared_memory"].get(key, {{}}).get("update_count", 0) + 1
            }}
        
        # Log update
        self.space_states[space_id]["event_log"].append({{
            "type": "memory_update",
            "key": key,
            "timestamp": time.time()
        }})
        
        return {{
            "status": "updated",
            "key": key,
            "timestamp": time.time()
        }}
    
    async def destroy_sacred_space(self, space_id: str, force: bool = False) -> Dict[str, Any]:
        """Destroy a sacred space and release resources.
        
        Args:
            space_id: ID of the sacred space
            force: Force destruction even with active agents
            
        Returns:
            Dict containing destruction confirmation
        """
        if space_id not in self.sacred_spaces:
            return {{"error": "Space not found"}}
        
        space = self.sacred_spaces[space_id]
        
        # Check for active agents
        active_agents = [a for a in space["agents"] if a["status"] == "active"]
        if active_agents and not force:
            return {{
                "error": "Space has active agents",
                "active_count": len(active_agents),
                "hint": "Use force=True to destroy anyway"
            }}
        
        # Release resources
        if self.enable_resource_limits:
            for resource_type in ["cpu", "memory", "storage", "network"]:
                pool = self.resource_pools[resource_type]
                if space_id in pool["reservations"]:
                    if resource_type in ["memory", "storage"]:
                        pool["allocated_gb"] -= pool["reservations"][space_id]
                    elif resource_type == "network":
                        pool["allocated_mbps"] -= pool["reservations"][space_id]
                    else:
                        pool["allocated"] -= pool["reservations"][space_id]
                    del pool["reservations"][space_id]
        
        # Clean up communication channels
        if space_id in self.communication_channels:
            del self.communication_channels[space_id]
        
        # Clean up state
        if space_id in self.space_states:
            del self.space_states[space_id]
        
        # Remove space
        del self.sacred_spaces[space_id]
        
        logger.info(f"Destroyed sacred space: {{space_id}}")
        
        return {{
            "status": "destroyed",
            "space_id": space_id,
            "timestamp": time.time()
        }}
    
    async def list_sacred_spaces(self, include_details: bool = False) -> Dict[str, Any]:
        """List all sacred spaces.
        
        Args:
            include_details: Include detailed information
            
        Returns:
            Dict containing list of spaces
        """
        spaces = []
        
        for space_id, space in self.sacred_spaces.items():
            space_info = {{
                "id": space_id,
                "name": space["name"],
                "status": space["status"],
                "isolation_level": space["isolation_level"],
                "agent_count": len(space["agents"]),
                "created_at": space["created_at"]
            }}
            
            if include_details:
                space_info["agents"] = [{{
                    "id": a["id"],
                    "name": a["name"],
                    "status": a["status"]
                }} for a in space["agents"]]
                space_info["resources"] = space["resources"]
                space_info["resource_usage"] = self._calculate_space_resource_usage(space_id)
            
            spaces.append(space_info)
        
        return {{
            "spaces": spaces,
            "total": len(spaces),
            "resource_availability": self._get_resource_availability()
        }}
    
    def _get_resource_availability(self) -> Dict[str, Any]:
        """Get current resource availability."""
        return {{
            "cpu_cores_available": self.resource_pools["cpu"]["total_cores"] - self.resource_pools["cpu"]["allocated"],
            "memory_gb_available": self.resource_pools["memory"]["total_gb"] - self.resource_pools["memory"]["allocated_gb"],
            "storage_gb_available": self.resource_pools["storage"]["total_gb"] - self.resource_pools["storage"]["allocated_gb"],
            "network_mbps_available": self.resource_pools["network"]["bandwidth_mbps"] - self.resource_pools["network"]["allocated_mbps"]
        }}
'''
    
    def generate_imports(self) -> List[str]:
        """Generate import statements."""
        return [
            "import logging",
            "import json",
            "import asyncio", 
            "import hashlib",
            "import time",
            "import uuid",
            "import psutil",
            "from collections import defaultdict",
            "from contextlib import asynccontextmanager",
            "from typing import Dict, Any, List, Optional, Tuple, Set"
        ]
    
    def get_initialization_code(self, config: Dict[str, Any]) -> str:
        """Generate initialization code."""
        return """
        # Initialize sacred space controller
        self._initialize_sacred_space_controller()
        self.sacred_space_enabled = True"""
    
    def validate_config(self, config: Dict[str, Any]) -> bool:
        """Validate sacred space controller configuration."""
        # Boolean validations
        boolean_options = ['enable_isolation', 'enable_resource_limits', 
                          'enable_communication_control', 'enable_state_management']
        
        for option in boolean_options:
            value = config.get(option, True)
            if not isinstance(value, bool):
                logger.error(f"{option} must be a boolean")
                return False
        
        # Numeric validations
        max_concurrent_spaces = config.get('max_concurrent_spaces', 10)
        if not isinstance(max_concurrent_spaces, int) or max_concurrent_spaces < 1:
            logger.error("max_concurrent_spaces must be a positive integer")
            return False
        
        return True