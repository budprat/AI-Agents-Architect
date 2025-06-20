"""
Agent-specific state management

Provides state management specifically tailored for agents,
including conversation history, context, and agent-specific data.
"""

import logging
from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field

from .state_manager import get_state_manager, StateManager

logger = logging.getLogger(__name__)


class ConversationTurn(BaseModel):
    """Model for a conversation turn"""
    role: str  # 'user' or 'assistant'
    content: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    metadata: Dict[str, Any] = Field(default_factory=dict)


class AgentContext(BaseModel):
    """Model for agent context"""
    agent_name: str
    session_id: str
    user_id: Optional[str] = None
    conversation_history: List[ConversationTurn] = Field(default_factory=list)
    context_data: Dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        arbitrary_types_allowed = True


class AgentStateManager:
    """Manages state for individual agents"""
    
    def __init__(self, agent_name: str, state_manager: Optional[StateManager] = None):
        self.agent_name = agent_name
        self.state_manager = (state_manager or get_state_manager()).namespace(f"agent:{agent_name}")
    
    async def get_context(self, session_id: str) -> Optional[AgentContext]:
        """Get agent context for a session"""
        key = f"context:{session_id}"
        data = await self.state_manager.get_json(key)
        if data:
            return AgentContext(**data)
        return None
    
    async def create_context(self, session_id: str, user_id: Optional[str] = None) -> AgentContext:
        """Create a new agent context"""
        context = AgentContext(
            agent_name=self.agent_name,
            session_id=session_id,
            user_id=user_id
        )
        await self.save_context(context)
        return context
    
    async def save_context(self, context: AgentContext) -> bool:
        """Save agent context"""
        context.updated_at = datetime.utcnow()
        key = f"context:{context.session_id}"
        return await self.state_manager.set_json(key, context.dict())
    
    async def add_conversation_turn(
        self,
        session_id: str,
        role: str,
        content: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> bool:
        """Add a conversation turn to the history"""
        context = await self.get_context(session_id)
        if not context:
            context = await self.create_context(session_id)
        
        turn = ConversationTurn(
            role=role,
            content=content,
            metadata=metadata or {}
        )
        
        context.conversation_history.append(turn)
        
        # Limit conversation history size
        max_history = 100  # Configurable
        if len(context.conversation_history) > max_history:
            context.conversation_history = context.conversation_history[-max_history:]
        
        return await self.save_context(context)
    
    async def get_conversation_history(
        self,
        session_id: str,
        limit: Optional[int] = None
    ) -> List[ConversationTurn]:
        """Get conversation history for a session"""
        context = await self.get_context(session_id)
        if context:
            history = context.conversation_history
            if limit:
                return history[-limit:]
            return history
        return []
    
    async def update_context_data(
        self,
        session_id: str,
        data: Dict[str, Any],
        merge: bool = True
    ) -> bool:
        """Update context data for a session"""
        context = await self.get_context(session_id)
        if not context:
            context = await self.create_context(session_id)
        
        if merge:
            context.context_data.update(data)
        else:
            context.context_data = data
        
        return await self.save_context(context)
    
    async def get_context_value(
        self,
        session_id: str,
        key: str,
        default: Any = None
    ) -> Any:
        """Get a specific value from context data"""
        context = await self.get_context(session_id)
        if context:
            return context.context_data.get(key, default)
        return default
    
    async def set_context_value(
        self,
        session_id: str,
        key: str,
        value: Any
    ) -> bool:
        """Set a specific value in context data"""
        return await self.update_context_data(session_id, {key: value})
    
    # Agent-specific state methods
    
    async def get_agent_preference(self, key: str, default: Any = None) -> Any:
        """Get an agent-level preference"""
        return await self.state_manager.get(f"preference:{key}", default)
    
    async def set_agent_preference(self, key: str, value: Any) -> bool:
        """Set an agent-level preference"""
        return await self.state_manager.set(f"preference:{key}", value)
    
    async def get_agent_metric(self, metric_name: str) -> int:
        """Get an agent metric"""
        return await self.state_manager.get(f"metric:{metric_name}", 0)
    
    async def increment_agent_metric(self, metric_name: str, amount: int = 1) -> int:
        """Increment an agent metric"""
        return await self.state_manager.increment(f"metric:{metric_name}", amount)
    
    async def track_usage(self, session_id: str, usage_type: str = "request") -> bool:
        """Track agent usage"""
        # Track per-session usage
        session_key = f"usage:session:{session_id}:{usage_type}"
        await self.state_manager.increment(session_key)
        
        # Track daily usage
        today = datetime.utcnow().strftime("%Y-%m-%d")
        daily_key = f"usage:daily:{today}:{usage_type}"
        await self.state_manager.increment(daily_key)
        
        # Track total usage
        total_key = f"usage:total:{usage_type}"
        await self.state_manager.increment(total_key)
        
        return True
    
    async def get_usage_stats(self, period: str = "total") -> Dict[str, int]:
        """Get usage statistics"""
        if period == "total":
            pattern = "usage:total:*"
        elif period == "today":
            today = datetime.utcnow().strftime("%Y-%m-%d")
            pattern = f"usage:daily:{today}:*"
        else:
            pattern = f"usage:{period}:*"
        
        keys = await self.state_manager.keys(pattern)
        stats = {}
        
        for key in keys:
            value = await self.state_manager.get(key, 0)
            # Extract usage type from key
            usage_type = key.split(":")[-1]
            stats[usage_type] = value
        
        return stats
    
    async def clear_session(self, session_id: str) -> bool:
        """Clear all data for a session"""
        # Clear context
        context_key = f"context:{session_id}"
        await self.state_manager.delete(context_key)
        
        # Clear session usage
        usage_pattern = f"usage:session:{session_id}:*"
        usage_keys = await self.state_manager.keys(usage_pattern)
        for key in usage_keys:
            await self.state_manager.delete(key)
        
        return True


class GlobalAgentState:
    """Global state management for all agents"""
    
    def __init__(self, state_manager: Optional[StateManager] = None):
        self.state_manager = (state_manager or get_state_manager()).namespace("global")
        self._agent_managers: Dict[str, AgentStateManager] = {}
    
    def get_agent_state(self, agent_name: str) -> AgentStateManager:
        """Get state manager for a specific agent"""
        if agent_name not in self._agent_managers:
            self._agent_managers[agent_name] = AgentStateManager(agent_name)
        return self._agent_managers[agent_name]
    
    async def list_active_sessions(self) -> List[str]:
        """List all active sessions across all agents"""
        pattern = "agent:*:context:*"
        keys = await get_state_manager().keys(pattern)
        # Extract session IDs from keys
        sessions = set()
        for key in keys:
            parts = key.split(":")
            if len(parts) >= 4:
                session_id = parts[3]
                sessions.add(session_id)
        return list(sessions)
    
    async def get_session_agents(self, session_id: str) -> List[str]:
        """Get all agents that have interacted with a session"""
        pattern = f"agent:*:context:{session_id}"
        keys = await get_state_manager().keys(pattern)
        agents = []
        for key in keys:
            parts = key.split(":")
            if len(parts) >= 2:
                agent_name = parts[1]
                agents.append(agent_name)
        return agents
    
    async def clear_all_sessions(self) -> bool:
        """Clear all session data (use with caution)"""
        pattern = "agent:*:context:*"
        keys = await get_state_manager().keys(pattern)
        for key in keys:
            await get_state_manager().delete(key)
        return True
    
    async def get_global_metrics(self) -> Dict[str, Dict[str, int]]:
        """Get metrics for all agents"""
        pattern = "agent:*:metric:*"
        keys = await get_state_manager().keys(pattern)
        
        metrics = {}
        for key in keys:
            parts = key.split(":")
            if len(parts) >= 4:
                agent_name = parts[1]
                metric_name = parts[3]
                value = await get_state_manager().get(key, 0)
                
                if agent_name not in metrics:
                    metrics[agent_name] = {}
                metrics[agent_name][metric_name] = value
        
        return metrics


# Global instance
_global_agent_state: Optional[GlobalAgentState] = None


def get_global_agent_state() -> GlobalAgentState:
    """Get the global agent state instance"""
    global _global_agent_state
    if _global_agent_state is None:
        _global_agent_state = GlobalAgentState()
    return _global_agent_state


# Convenience functions
def get_agent_state(agent_name: str) -> AgentStateManager:
    """Get state manager for a specific agent"""
    return get_global_agent_state().get_agent_state(agent_name)