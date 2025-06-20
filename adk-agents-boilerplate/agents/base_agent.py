from typing import List, Optional, Dict, Any, Callable
import logging
import os
from abc import ABC, abstractmethod

# Use centralized ADK imports
try:
    from agents.master_architect.adk_integration.adk_imports import (
        Agent, SessionService, ArtifactService,
        ADK_AVAILABLE
    )
except ImportError:
    # Fallback for when master_architect is not available
    from google.adk.agents import Agent
    from google.adk.sessions import InMemorySessionService as SessionService
    from google.adk.artifacts import InMemoryArtifactService as ArtifactService
    ADK_AVAILABLE = True

from common.models import AgentRequest, AgentResponse, AgentStatus
from common.session import SessionManager
from common.task_manager import TaskManager
from common.agent_state import get_agent_state, AgentStateManager

logger = logging.getLogger(__name__)


class BaseAgent(ABC):
    def __init__(
        self,
        name: str,
        description: str,
        model: str = None,
        instruction: str = None,
        tools: List[Callable] = None,
        sub_agents: List[Agent] = None,
    ):
        self.name = name
        self.description = description
        self.model = model or os.getenv("DEFAULT_MODEL", "gemini-1.5-flash-latest")
        self.instruction = instruction or self.get_default_instruction()
        self.tools = tools or []
        self.sub_agents = sub_agents or []
        
        # Initialize services
        self.session_manager = SessionManager()
        self.session_service = SessionService()
        self.artifact_service = ArtifactService()
        
        # Initialize state management
        self.state_manager: AgentStateManager = get_agent_state(name)
        
        # Create ADK agent
        self.agent = self._create_agent()
        
        # Create task manager
        self.task_manager = TaskManager(
            agent=self.agent,
            app_name=f"{name}_app",
            session_service=self.session_service,
            artifact_service=self.artifact_service,
        )

    def _create_agent(self) -> Agent:
        return Agent(
            name=self.name,
            description=self.description,
            model=self.model,
            instruction=self.instruction,
            tools=self.tools,
            sub_agents=self.sub_agents,
        )

    @abstractmethod
    def get_default_instruction(self) -> str:
        pass

    @abstractmethod
    def get_capabilities(self) -> List[str]:
        pass

    async def process_request(self, request: AgentRequest) -> AgentResponse:
        try:
            # Get or create session
            session_data = None
            if request.session_id:
                session_data = self.session_manager.get_session(request.session_id)
            
            if not session_data:
                session_data = self.session_manager.create_session()
                request.session_id = session_data.session_id

            # Prepare context
            context = {
                **request.context,
                **session_data.context,
                "metadata": request.metadata,
            }

            # Track conversation in state
            await self.state_manager.add_conversation_turn(
                session_data.session_id,
                role="user",
                content=request.message,
                metadata=request.metadata
            )
            
            # Load persisted context
            agent_context = await self.state_manager.get_context(session_data.session_id)
            if agent_context:
                context.update(agent_context.context_data)
            
            # Run agent using task manager
            result = await self.task_manager.process_task(
                request.message, 
                context, 
                session_data.session_id
            )
            
            # Update session context
            if "context_update" in result:
                self.session_manager.update_session(
                    session_data.session_id,
                    result["context_update"]
                )
                # Also persist to state
                await self.state_manager.update_context_data(
                    session_data.session_id,
                    result["context_update"]
                )
            
            # Track response in state
            response_message = result.get("message", "")
            await self.state_manager.add_conversation_turn(
                session_data.session_id,
                role="assistant",
                content=response_message,
                metadata=result.get("metadata", {})
            )
            
            # Track usage
            await self.state_manager.track_usage(session_data.session_id)

            return AgentResponse(
                message=response_message,
                status=AgentStatus.SUCCESS,
                data=result.get("data", {}),
                session_id=session_data.session_id,
                metadata=result.get("metadata", {}),
            )

        except Exception as e:
            logger.error(f"Error processing request: {str(e)}")
            return AgentResponse(
                message=f"Error: {str(e)}",
                status=AgentStatus.ERROR,
                errors=[str(e)],
                session_id=request.session_id,
            )

    async def _run_agent(self, message: str, context: Dict[str, Any], session_id: str) -> Dict[str, Any]:
        """
        Run the agent using the task manager.
        This method can be overridden by subclasses for custom processing.
        """
        # Default implementation uses task manager
        return await self.task_manager.process_task(message, context, session_id)
    
    # State management methods
    
    async def get_conversation_history(self, session_id: str, limit: Optional[int] = None) -> List[Dict[str, Any]]:
        """Get conversation history for a session"""
        history = await self.state_manager.get_conversation_history(session_id, limit)
        return [turn.dict() for turn in history]
    
    async def get_context_value(self, session_id: str, key: str, default: Any = None) -> Any:
        """Get a specific value from session context"""
        return await self.state_manager.get_context_value(session_id, key, default)
    
    async def set_context_value(self, session_id: str, key: str, value: Any) -> bool:
        """Set a specific value in session context"""
        return await self.state_manager.set_context_value(session_id, key, value)
    
    async def get_usage_stats(self, period: str = "total") -> Dict[str, int]:
        """Get usage statistics for this agent"""
        return await self.state_manager.get_usage_stats(period)
    
    async def clear_session(self, session_id: str) -> bool:
        """Clear all data for a session"""
        # Clear state manager data
        await self.state_manager.clear_session(session_id)
        # Clear session manager data
        self.session_manager.delete_session(session_id)
        return True
    
    async def get_agent_metrics(self) -> Dict[str, int]:
        """Get all metrics for this agent"""
        pattern = "metric:*"
        keys = await self.state_manager.keys(pattern)
        metrics = {}
        for key in keys:
            metric_name = key.replace("metric:", "")
            value = await self.state_manager.get(key, 0)
            metrics[metric_name] = value
        return metrics