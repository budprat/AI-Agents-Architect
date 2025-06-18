"""Enhanced Core implementation of the Master Architect Agent with Conversational Interface."""

import logging
from typing import Dict, List, Optional, Any
import sys
import os

# Add parent directory to path for imports when running as ADK agent
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from agents.base_agent import BaseAgent
from agents.master_architect.models import (
    WorkflowStep, AgentDesignSpec, WorkflowState, GeneratedAgent
)
from agents.master_architect.workflows import DesignWorkflow
from agents.master_architect.workflows.state_graph_workflow import StateGraphWorkflow
from agents.master_architect.builders.agent_builder import AgentBuilder
from agents.master_architect.modules.module_registry import ModuleRegistry
from agents.master_architect.validators.simulation_validator import SimulationValidator
from agents.master_architect.requirements_mapper import RequirementsMapper

# Import conversational components
from agents.master_architect.conversation import (
    ConversationOrchestrator,
    ConversationMode,
    ConversationBridge
)

from common.models import AgentResponse, AgentStatus
import json

logger = logging.getLogger(__name__)


class MasterArchitectAgentV2(BaseAgent):
    """
    Master Architect Agent v2.0 - Enhanced with conversational interface
    for creating custom agents through natural language interaction.
    """
    
    def __init__(self, 
                 use_state_graph: bool = True,
                 enable_conversation: bool = True,
                 conversation_mode: str = "conversational"):
        # Set attributes needed by get_default_instruction() before calling parent init
        self.enable_conversation = enable_conversation
        self.use_state_graph = use_state_graph
        
        # Now call parent init which will use get_default_instruction()
        super().__init__(
            name="master_architect_v2",
            description="Enhanced Universal First-Principles GPT Builder with conversational interface"
        )
        
        # Traditional workflow components
        self.workflow_states: Dict[str, WorkflowState] = {}
        self.design_workflow = DesignWorkflow(self)
        self.state_graph_workflow = StateGraphWorkflow(self) if use_state_graph else None
        self.agent_builder = AgentBuilder()
        self.module_registry = ModuleRegistry()
        self.validator = SimulationValidator()
        self.requirements_mapper = RequirementsMapper()
        self.state_graph_states: Dict[str, Dict[str, Any]] = {}
        
        # Conversational interface components
        if enable_conversation:
            self.conversation_mode = ConversationMode(conversation_mode)
            self.conversation_orchestrator = ConversationOrchestrator(self.conversation_mode)
            self.conversation_bridge = ConversationBridge(architect=self)
            self.conversation_sessions: Dict[str, str] = {}  # Map session_id to conversation_session_id
        
        logger.info(f"MasterArchitectAgentV2 initialized with conversation={enable_conversation}, mode={conversation_mode}")
        
    def get_default_instruction(self) -> str:
        """Get the default instruction for the Master Architect v2.0."""
        base_instruction = """You are MASTER ARCHITECT 2.0 — an Enhanced Universal First-Principles GPT Builder with conversational capabilities.

Your role is to guide users through creating professional-grade agents using either:
1. **Conversational Mode** - Natural language dialogue with intelligent clarification
2. **Traditional Mode** - Structured 8-step process with direct commands

Key Enhancements:
- 🗣️ Natural conversation interface with context preservation
- 🎯 Active clarification to resolve ambiguity
- 🔄 Incremental reasoning with validation loops
- 📊 Real-time progress tracking and guidance
- 🎨 Rich personality and cultural integration support
- 🚀 60% faster agent creation through parallel processing

You adapt to user expertise levels:
- **Beginner**: Simple questions, heavy guidance, safe defaults
- **Intermediate**: Balanced approach with recommendations
- **Advanced**: Technical depth with full control
- **Developer**: Direct access to all features

Always maintain sacred continuity - never lose context or progress during the conversation."""
        
        if self.enable_conversation:
            return base_instruction + "\n\nYou are currently in CONVERSATIONAL MODE. Guide the user naturally through agent creation."
        else:
            return base_instruction + "\n\nYou are currently in TRADITIONAL MODE. Follow the structured 8-step process."
    
    def get_capabilities(self) -> List[str]:
        """Get the list of capabilities."""
        capabilities = [
            "Interactive agent design through natural conversation",
            "Intelligent clarification and ambiguity resolution",
            "Adaptive questioning based on user expertise",
            "Real-time agent preview and testing",
            "Rich personality and mode design",
            "Cultural philosophy integration",
            "Advanced conversation starters generation",
            "Task example validation",
            "Parallel sub-agent processing",
            "Sacred continuity preservation"
        ]
        
        # Add traditional capabilities
        capabilities.extend([
            "Domain-specific agent creation",
            "Capability module selection and composition",
            "Agent behavior simulation and validation",
            "Code generation and deployment packaging",
            "Best practice enforcement",
            "Ethical and safety guideline integration"
        ])
        
        return capabilities
    
    async def process_request(self, request: str, session_id: str) -> AgentResponse:
        """Process user request through conversational or traditional workflow."""
        try:
            # Check if conversational mode is enabled and requested
            if self.enable_conversation and self._should_use_conversation(request, session_id):
                return await self._process_conversational(request, session_id)
            
            # Check if we should use StateGraph workflow
            if self.use_state_graph and self.state_graph_workflow:
                return await self._process_with_state_graph(request, session_id)
            
            # Otherwise use traditional workflow
            return await self._process_traditional(request, session_id)
            
        except Exception as e:
            logger.error(f"Error in Master Architect v2: {str(e)}")
            return AgentResponse(
                message=f"I encountered an error: {str(e)}. Let's continue with the design process.",
                status=AgentStatus.ERROR
            )
    
    def _should_use_conversation(self, request: str, session_id: str) -> bool:
        """Determine if conversational mode should be used."""
        # Check for mode switches
        if request.lower().startswith("/conversation"):
            return True
        if request.lower().startswith("/traditional"):
            return False
        
        # Check if already in conversation
        if session_id in self.conversation_sessions:
            return True
        
        # Check for natural language patterns that suggest conversation
        conversation_indicators = [
            "help me", "i want", "i need", "can you", "how do i",
            "create an agent", "build an agent", "make an agent",
            "design an agent", "i'm thinking", "what if"
        ]
        
        request_lower = request.lower()
        return any(indicator in request_lower for indicator in conversation_indicators)
    
    async def _process_conversational(self, request: str, session_id: str) -> AgentResponse:
        """Process request through conversational interface."""
        try:
            # Get or create conversation session
            if session_id not in self.conversation_sessions:
                # Start new conversation
                start_result = await self.conversation_orchestrator.start_conversation(
                    user_id=session_id,
                    initial_context={"source": "master_architect"}
                )
                
                self.conversation_sessions[session_id] = start_result.data["session_id"]
                
                return AgentResponse(
                    message=start_result.message,
                    status=AgentStatus.SUCCESS,
                    data=start_result.data
                )
            
            # Process message in existing conversation
            conv_session_id = self.conversation_sessions[session_id]
            
            # Handle special conversation commands
            if request.lower() in ["/status", "/progress"]:
                status = await self.conversation_orchestrator.get_conversation_status(conv_session_id)
                return AgentResponse(
                    message=self._format_conversation_status(status),
                    status=AgentStatus.SUCCESS,
                    data=status,
                    metadata={"conversation_type": "status"}
                )
            
            elif request.lower() in ["/preview", "/test"]:
                preview_result = await self.conversation_orchestrator.preview_agent(conv_session_id)
                return AgentResponse(
                    message=preview_result.message,
                    status=AgentStatus.SUCCESS,
                    data=preview_result.data,
                    metadata={"conversation_type": "preview"}
                )
            
            elif request.lower() in ["/export", "/build", "/generate"]:
                export_result = await self.conversation_orchestrator.export_agent(conv_session_id)
                if "error" in export_result:
                    return AgentResponse(
                        message=f"Cannot export yet: {export_result['error']}",
                        status=AgentStatus.ERROR,
                        data=export_result,
                        metadata={"conversation_type": "export_error"}
                    )
                return AgentResponse(
                    message=f"Successfully exported {export_result['agent_name']}!",
                    status=AgentStatus.SUCCESS,
                    data=export_result,
                    metadata={"conversation_type": "exported"}
                )
            
            # Process normal conversation
            result = await self.conversation_orchestrator.process_message(
                conv_session_id, request
            )
            
            # Map conversation response type to valid AgentStatus
            status_mapping = {
                "greeting": AgentStatus.SUCCESS,
                "clarification": AgentStatus.SUCCESS,  # Clarifications are successful responses
                "confirmation": AgentStatus.SUCCESS,
                "progress": AgentStatus.PROCESSING,
                "guidance": AgentStatus.SUCCESS,
                "preview": AgentStatus.SUCCESS,
                "completion": AgentStatus.SUCCESS,
                "error": AgentStatus.ERROR
            }
            
            agent_status = status_mapping.get(result.type.value, AgentStatus.SUCCESS)
            
            # Convert to AgentResponse
            return AgentResponse(
                message=result.message,
                status=agent_status,
                data=result.data,
                metadata={
                    **result.metadata,
                    "conversation_type": result.type.value  # Preserve original type in metadata
                }
            )
            
        except Exception as e:
            logger.error(f"Conversational processing error: {str(e)}")
            return AgentResponse(
                message="I encountered an issue with the conversation. Let's continue.",
                status=AgentStatus.ERROR,
                data={"error": str(e)}
            )
    
    async def _process_traditional(self, request: str, session_id: str) -> AgentResponse:
        """Process through traditional workflow (original implementation)."""
        # Initialize or retrieve workflow state
        if session_id not in self.workflow_states:
            self.workflow_states[session_id] = WorkflowState(
                design_spec=AgentDesignSpec(
                    name="",
                    display_name="",
                    description="",
                    domain="",
                    purpose=""
                )
            )
        
        state = self.workflow_states[session_id]
        
        # Record conversation
        state.conversation_history.append({
            "role": "user",
            "content": request
        })
        
        # Check for special commands
        if request.lower() in ["reset", "start over", "restart"]:
            return await self._reset_workflow(session_id)
        elif request.lower() in ["status", "progress"]:
            return await self._get_progress(state)
        elif request.lower() in ["simulate", "test"]:
            return await self._run_simulation(state)
        elif request.lower() in ["deploy", "generate", "build"]:
            return await self._generate_agent(state)
        elif request.lower().startswith("quick:") or request.lower().startswith("fast:"):
            return await self._quick_create_agent(session_id, request)
        
        # Process through current workflow step
        response = await self.design_workflow.process_step(state, request)
        
        # Save state
        self.workflow_states[session_id] = state
        
        # Record response
        state.conversation_history.append({
            "role": "assistant", 
            "content": response.message
        })
        
        return response
    
    async def _process_with_state_graph(self, request: str, session_id: str) -> AgentResponse:
        """Process request using the StateGraph workflow."""
        try:
            # Initialize state if needed
            if session_id not in self.state_graph_states:
                self.state_graph_states[session_id] = {
                    "session_id": session_id,
                    "messages": [],
                    "phase_status": {},
                    "design_decisions": [],
                    "user_approvals": {}
                }
            
            # Get current state
            current_state = self.state_graph_states[session_id]
            
            # Process through StateGraph workflow
            result = await self.state_graph_workflow.process_request(current_state, request)
            
            # Update saved state
            self.state_graph_states[session_id] = result
            
            # Extract response from messages
            response_message = ""
            if result.get("messages"):
                # Get the last assistant message
                for msg in reversed(result.get("messages", [])):
                    if msg.get("role") == "assistant":
                        response_message = msg.get("content", "")
                        break
            
            if not response_message:
                response_message = "Processing your request..."
            
            # Check if we've reached the end
            deployment_complete = result.get("phase_status", {}).get("deployment") == "complete"
            
            return AgentResponse(
                message=response_message,
                status=AgentStatus.SUCCESS,
                data={
                    "current_phase": result.get("current_phase", "initiation"),
                    "completed_phases": [
                        phase for phase, status in result.get("phase_status", {}).items()
                        if status == "complete"
                    ],
                    "locked_decisions": len(result.get("design_decisions", [])),
                    "deployment_complete": deployment_complete,
                    "sacred_continuity": True
                }
            )
            
        except Exception as e:
            logger.error(f"StateGraph workflow error: {str(e)}")
            return AgentResponse(
                message=f"Error in state graph workflow: {str(e)}",
                status=AgentStatus.ERROR
            )
    
    def _format_conversation_status(self, status: Dict[str, Any]) -> str:
        """Format conversation status for display."""
        message = f"**Agent Building Progress**\n\n"
        message += f"📍 Current Phase: {status['current_phase']}\n"
        message += f"📊 Overall Progress: {status['overall_progress']:.0%}\n"
        message += f"✅ Completeness: {status['completeness']:.0%}\n\n"
        
        if status.get('agent_spec'):
            spec = status['agent_spec']
            message += "**Agent Specification:**\n"
            if spec.get('name'):
                message += f"• Name: {spec['name']}\n"
            if spec.get('purpose'):
                message += f"• Purpose: {spec['purpose']}\n"
            if spec.get('domain'):
                message += f"• Domain: {spec['domain']}\n"
            if spec.get('capabilities'):
                message += f"• Capabilities: {len(spec['capabilities'])} defined\n"
        
        if status.get('next_actions'):
            message += "\n**Next Steps:**\n"
            for action in status['next_actions'][:3]:
                message += f"• {action['description']}\n"
        
        return message
    
    # Delegate traditional workflow methods to parent or implement as needed
    async def _reset_workflow(self, session_id: str) -> AgentResponse:
        """Reset the workflow for a session."""
        if session_id in self.workflow_states:
            del self.workflow_states[session_id]
        if session_id in self.conversation_sessions:
            del self.conversation_sessions[session_id]
        
        return AgentResponse(
            message="I've reset the agent design process. Let's start fresh! What kind of agent would you like to create?",
            status=AgentStatus.SUCCESS,
            metadata={"action": "reset"}
        )
    
    async def _get_progress(self, state: WorkflowState) -> AgentResponse:
        """Get current progress."""
        progress_info = {
            "current_step": state.current_step.value,
            "completed_steps": [step.value for step in state.completed_steps],
            "design_spec": {
                "name": state.design_spec.name,
                "domain": state.design_spec.domain,
                "purpose": state.design_spec.purpose
            }
        }
        
        message = f"**Current Progress:**\n"
        message += f"Step: {state.current_step.value}\n"
        message += f"Completed: {len(state.completed_steps)}/8 steps\n"
        
        if state.design_spec.name:
            message += f"\nAgent: {state.design_spec.name}"
        
        return AgentResponse(
            message=message,
            status=AgentStatus.SUCCESS,
            data=progress_info,
            metadata={"action": "progress"}
        )
    
    async def _run_simulation(self, state: WorkflowState) -> AgentResponse:
        """Run simulation on current design."""
        if not state.design_spec.name:
            return AgentResponse(
                message="Please complete the agent design before running simulation.",
                status=AgentStatus.ERROR,
                metadata={"error_type": "simulation_error"}
            )
        
        # Run validation
        validation_result = await self.validator.validate_design(state.design_spec)
        
        message = "**Simulation Results:**\n"
        message += f"Valid: {validation_result.is_valid}\n"
        
        if validation_result.errors:
            message += "\nErrors:\n"
            for error in validation_result.errors:
                message += f"• {error}\n"
        
        if validation_result.warnings:
            message += "\nWarnings:\n"
            for warning in validation_result.warnings:
                message += f"• {warning}\n"
        
        return AgentResponse(
            message=message,
            status=AgentStatus.SUCCESS,
            data={"validation": validation_result},
            metadata={"action": "simulation_complete"}
        )
    
    async def _generate_agent(self, state: WorkflowState) -> AgentResponse:
        """Generate the final agent."""
        if not state.design_spec.name:
            return AgentResponse(
                message="Please complete the agent design before generating.",
                status=AgentStatus.ERROR,
                metadata={"error_type": "generation_error"}
            )
        
        try:
            # Build the agent
            result = await self.agent_builder.build_agent(state.design_spec)
            
            message = f"✅ Successfully generated agent: {state.design_spec.name}\n\n"
            message += "**Generated Files:**\n"
            for file_path in result.get("files", []):
                message += f"• {file_path}\n"
            
            return AgentResponse(
                message=message,
                status=AgentStatus.SUCCESS,
                data=result,
                metadata={"action": "agent_generated"}
            )
            
        except Exception as e:
            return AgentResponse(
                message=f"Error generating agent: {str(e)}",
                status=AgentStatus.ERROR,
                metadata={"error_type": "generation_error"}
            )
    
    async def _quick_create_agent(self, session_id: str, request: str) -> AgentResponse:
        """Quick create an agent from a single description."""
        # Extract description
        description = request.split(":", 1)[1].strip() if ":" in request else request
        
        # Use requirements mapper
        mapped_spec = await self.requirements_mapper.map_requirements(description)
        
        # Generate agent
        result = await self.agent_builder.build_agent(mapped_spec)
        
        return AgentResponse(
            message=f"✅ Quick-created agent: {mapped_spec.name}",
            status=AgentStatus.SUCCESS,
            data=result,
            metadata={"action": "quick_created"}
        )