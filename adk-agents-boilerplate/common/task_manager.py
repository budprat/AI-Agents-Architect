from typing import Dict, Any, Optional, List, AsyncGenerator
from google.adk.agents import Agent
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService as SessionService
from google.adk.artifacts import InMemoryArtifactService as ArtifactService
import logging
import json
from datetime import datetime
from .models import AgentRequest, AgentResponse, AgentStatus
from .streaming_handler import StreamingHandler

logger = logging.getLogger(__name__)


class TaskManager:
    """
    Manages the execution of agent tasks using Google ADK Runner.
    Bridges between A2A protocol requests and ADK agent execution.
    """
    
    def __init__(
        self,
        agent: Agent,
        app_name: str = "a2a_agent",
        session_service: Optional[SessionService] = None,
        artifact_service: Optional[ArtifactService] = None
    ):
        self.agent = agent
        self.app_name = app_name
        self.session_service = session_service or SessionService()
        self.artifact_service = artifact_service or ArtifactService()
        
        # Initialize runner
        self.runner = Runner(
            agent=self.agent,
            app_name=self.app_name,
            session_service=self.session_service,
            artifact_service=self.artifact_service
        )
        
        # Initialize streaming handler
        self.streaming_handler = StreamingHandler(self.runner)
        
        logger.info(f"Initialized TaskManager for agent: {agent.name}")
    
    async def process_task(
        self,
        message: str,
        context: Dict[str, Any] = None,
        session_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Process a task using the ADK runner and return structured results.
        
        Args:
            message: The task/query to process
            context: Additional context for the task
            session_id: Session identifier for stateful conversations
            
        Returns:
            Dictionary containing the processed results
        """
        try:
            logger.info(f"Processing task: {message[:100]}...")
            
            # Prepare the input with context
            if context:
                enhanced_message = self._enhance_message_with_context(message, context)
            else:
                enhanced_message = message
            
            # Collect all results from the runner
            results = []
            artifacts = []
            tool_calls = []
            
            async for result in self.runner.run(enhanced_message, session_id=session_id):
                # Handle different result types
                if hasattr(result, "__class__"):
                    result_type = result.__class__.__name__
                    
                    if result_type == "TextResponse":
                        results.append({
                            "type": "text",
                            "content": result.text,
                            "timestamp": datetime.utcnow().isoformat()
                        })
                    
                    elif result_type == "ToolCall":
                        tool_calls.append({
                            "tool": result.tool_name,
                            "args": result.args,
                            "result": result.result if hasattr(result, "result") else None
                        })
                    
                    elif result_type == "Artifact":
                        artifacts.append({
                            "name": result.name,
                            "type": result.type,
                            "data": result.data,
                            "metadata": result.metadata if hasattr(result, "metadata") else {}
                        })
                    
                    elif result_type == "Error":
                        logger.error(f"Error during execution: {result.message}")
                        results.append({
                            "type": "error",
                            "content": result.message,
                            "timestamp": datetime.utcnow().isoformat()
                        })
                    
                    else:
                        # Generic handling for other result types
                        results.append({
                            "type": result_type.lower(),
                            "content": str(result),
                            "timestamp": datetime.utcnow().isoformat()
                        })
                else:
                    # Fallback for plain text results
                    results.append({
                        "type": "text",
                        "content": str(result),
                        "timestamp": datetime.utcnow().isoformat()
                    })
            
            # Process and format the results
            return self._format_results(results, artifacts, tool_calls, session_id)
            
        except Exception as e:
            logger.error(f"Error processing task: {str(e)}", exc_info=True)
            return {
                "message": f"Error processing task: {str(e)}",
                "status": AgentStatus.ERROR,
                "errors": [str(e)],
                "session_id": session_id
            }
    
    def _enhance_message_with_context(self, message: str, context: Dict[str, Any]) -> str:
        """
        Enhance the message with relevant context information.
        """
        # Extract relevant context
        relevant_context = []
        
        # Add previous results if available
        if "last_result" in context:
            relevant_context.append(f"Previous result: {context['last_result']}")
        
        # Add calculation history
        if "calculation_history" in context:
            history = context["calculation_history"][-3:]  # Last 3 calculations
            if history:
                history_str = "\n".join([f"- {h['expression']} = {h['result']}" for h in history])
                relevant_context.append(f"Recent calculations:\n{history_str}")
        
        # Add location history for weather
        if "location_history" in context:
            locations = context["location_history"][-3:]
            if locations:
                relevant_context.append(f"Recent locations: {', '.join(locations)}")
        
        # Add translation history
        if "translation_history" in context:
            recent = context["translation_history"][-2:]
            if recent:
                relevant_context.append("Recent translations available")
        
        # Combine context with message
        if relevant_context:
            context_str = "\n".join(relevant_context)
            return f"{context_str}\n\nCurrent request: {message}"
        
        return message
    
    def _format_results(
        self,
        results: List[Dict[str, Any]],
        artifacts: List[Dict[str, Any]],
        tool_calls: List[Dict[str, Any]],
        session_id: Optional[str]
    ) -> Dict[str, Any]:
        """
        Format the collected results into a structured response.
        """
        # Combine text results
        text_parts = []
        errors = []
        
        for result in results:
            if result["type"] == "text":
                text_parts.append(result["content"])
            elif result["type"] == "error":
                errors.append(result["content"])
        
        # Create the final message
        final_message = "\n".join(text_parts).strip()
        
        if not final_message and errors:
            final_message = "Error occurred during processing"
        elif not final_message:
            final_message = "Task completed successfully"
        
        # Build response data
        data = {}
        
        if tool_calls:
            data["tool_calls"] = tool_calls
        
        if artifacts:
            data["artifacts"] = artifacts
        
        # Add execution metadata
        data["execution_metadata"] = {
            "total_results": len(results),
            "tool_calls_count": len(tool_calls),
            "artifacts_count": len(artifacts),
            "has_errors": len(errors) > 0
        }
        
        return {
            "message": final_message,
            "status": AgentStatus.ERROR if errors else AgentStatus.SUCCESS,
            "data": data,
            "errors": errors,
            "session_id": session_id,
            "metadata": {
                "agent": self.agent.name,
                "model": self.agent.model,
                "timestamp": datetime.utcnow().isoformat()
            }
        }
    
    async def get_session_data(self, session_id: str) -> Optional[Dict[str, Any]]:
        """
        Retrieve session data from the session service.
        """
        try:
            session = await self.session_service.get_session(session_id)
            if session:
                return {
                    "session_id": session.id,
                    "user_id": session.user_id,
                    "created_at": session.created_at,
                    "context": session.context
                }
        except Exception as e:
            logger.error(f"Error retrieving session data: {str(e)}")
        
        return None
    
    async def cleanup(self):
        """
        Cleanup resources used by the task manager.
        """
        try:
            # Cleanup runner resources if needed
            if hasattr(self.runner, "cleanup"):
                await self.runner.cleanup()
            
            logger.info(f"Cleaned up TaskManager for agent: {self.agent.name}")
        except Exception as e:
            logger.error(f"Error during cleanup: {str(e)}")
    
    async def stream_task(
        self,
        message: str,
        context: Dict[str, Any] = None,
        session_id: Optional[str] = None
    ) -> AsyncGenerator[Dict[str, Any], None]:
        """
        Stream the task processing results in real-time.
        
        Args:
            message: The task/query to process
            context: Additional context for the task
            session_id: Session identifier for stateful conversations
            
        Yields:
            Dictionaries containing streaming response chunks
        """
        try:
            # Enhance message with context
            if context:
                enhanced_message = self._enhance_message_with_context(message, context)
            else:
                enhanced_message = message
            
            # Stream the response
            async for chunk in self.streaming_handler.stream_response(
                enhanced_message, 
                session_id
            ):
                yield chunk
                
        except Exception as e:
            logger.error(f"Error streaming task: {str(e)}", exc_info=True)
            yield {
                "type": "error",
                "content": f"Error streaming task: {str(e)}",
                "timestamp": datetime.utcnow().isoformat()
            }