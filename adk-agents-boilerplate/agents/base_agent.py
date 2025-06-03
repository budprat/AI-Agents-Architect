from typing import List, Optional, Dict, Any, Callable
from google.adk.agents import Agent
from google.adk.sessions import InMemorySessionService as SessionService
from google.adk.artifacts import InMemoryArtifactService as ArtifactService
import logging
import os
from abc import ABC, abstractmethod
from common.models import AgentRequest, AgentResponse, AgentStatus
from common.session import SessionManager
from common.task_manager import TaskManager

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

            return AgentResponse(
                message=result.get("message", ""),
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