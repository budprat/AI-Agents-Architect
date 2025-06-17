"""Main Conversation Orchestrator for Master Architect v2.0

This is the main entry point for the conversational interface, coordinating
all components to provide a seamless agent building experience.
"""

import logging
from typing import Dict, Any, List, Optional, Tuple
from enum import Enum
import asyncio
import uuid
from datetime import datetime
from dataclasses import dataclass, field

from .state_engine import ConversationalStateEngine, ConversationPhase
from .clarification_engine import ClarificationEngine, UserExpertiseLevel
from .reasoning_loops import ReasoningLoops
from .pipeline_orchestrator import PipelineOrchestrator

# Import existing v2.0 components
from agents.master_architect.models import AgentDesignSpec
from agents.master_architect.sub_agents.domain_analyzer_v2 import DomainAnalyzerV2Agent
from agents.master_architect.builders.agent_builder import AgentBuilder
from agents.master_architect.preview.chat_preview_v2 import ChatPreviewV2

logger = logging.getLogger(__name__)


class ConversationMode(str, Enum):
    """Conversation interface modes"""
    GUIDED = "guided"           # Step-by-step guidance
    CONVERSATIONAL = "conversational"  # Natural conversation
    ADVANCED = "advanced"       # Expert mode with more control
    DEVELOPER = "developer"     # Full access mode


class ResponseType(str, Enum):
    """Types of responses from orchestrator"""
    GREETING = "greeting"
    CLARIFICATION = "clarification"
    CONFIRMATION = "confirmation"
    PROGRESS = "progress"
    GUIDANCE = "guidance"
    PREVIEW = "preview"
    COMPLETION = "completion"
    ERROR = "error"


@dataclass
class ConversationResponse:
    """Structured response from conversation"""
    type: ResponseType
    message: str
    data: Dict[str, Any] = field(default_factory=dict)
    actions: List[Dict[str, Any]] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)


class ConversationOrchestrator:
    """Main conversational interface for Master Architect v2.0"""
    
    def __init__(self, mode: ConversationMode = ConversationMode.CONVERSATIONAL):
        # Core components
        self.state_engine = ConversationalStateEngine()
        self.clarification_engine = ClarificationEngine()
        self.reasoning_loops = ReasoningLoops(self.state_engine, self.clarification_engine)
        self.pipeline_orchestrator = PipelineOrchestrator(
            self.state_engine, self.clarification_engine, self.reasoning_loops
        )
        
        # Integration with existing v2.0
        self.domain_analyzer = DomainAnalyzerV2Agent()
        self.agent_builder = AgentBuilder()
        self.chat_preview = ChatPreviewV2()
        
        # Conversation settings
        self.mode = mode
        self.active_sessions: Dict[str, Dict[str, Any]] = {}
        
        logger.info(f"ConversationOrchestrator initialized in {mode} mode")
    
    async def start_conversation(self, 
                               user_id: Optional[str] = None,
                               initial_context: Optional[Dict[str, Any]] = None) -> ConversationResponse:
        """Start a new agent building conversation"""
        session_id = f"conv_{user_id or uuid.uuid4().hex[:8]}_{datetime.utcnow().strftime('%Y%m%d%H%M%S')}"
        
        # Determine user expertise
        expertise = UserExpertiseLevel.INTERMEDIATE
        if initial_context:
            if initial_context.get("expertise"):
                expertise = UserExpertiseLevel(initial_context["expertise"])
            elif self.mode == ConversationMode.GUIDED:
                expertise = UserExpertiseLevel.BEGINNER
            elif self.mode == ConversationMode.DEVELOPER:
                expertise = UserExpertiseLevel.DEVELOPER
        
        # Create session state
        state = self.state_engine.create_session(session_id, {
            "user_expertise": expertise.value,
            "preferences": initial_context or {}
        })
        
        # Start pipeline
        pipeline_result = await self.pipeline_orchestrator.start_pipeline(session_id)
        
        # Track active session
        self.active_sessions[session_id] = {
            "started_at": datetime.utcnow(),
            "mode": self.mode,
            "expertise": expertise
        }
        
        # Generate greeting
        greeting = self._generate_greeting(expertise)
        
        return ConversationResponse(
            type=ResponseType.GREETING,
            message=greeting,
            data={
                "session_id": session_id,
                "mode": self.mode.value,
                "expertise": expertise.value
            },
            actions=pipeline_result.get("next_actions", []),
            metadata={
                "phase": ConversationPhase.INITIATION.value,
                "progress": 0.0
            }
        )
    
    async def process_message(self, 
                            session_id: str,
                            message: str,
                            context: Optional[Dict[str, Any]] = None) -> ConversationResponse:
        """Process a user message in the conversation"""
        state = self.state_engine.get_state(session_id)
        if not state:
            return ConversationResponse(
                type=ResponseType.ERROR,
                message="Session not found. Please start a new conversation.",
                data={"error": "session_not_found"}
            )
        
        # Update interaction history
        self.state_engine.update_state(session_id, {
            "add_interaction": {
                "role": "user",
                "content": message,
                "timestamp": datetime.utcnow().isoformat()
            }
        })
        
        # Process through reasoning loops
        reasoning_result = await self.reasoning_loops.process_input(
            session_id, message, context
        )
        
        # Handle different reasoning statuses
        if reasoning_result["status"] == "needs_clarification":
            return await self._handle_clarification_needed(
                session_id, reasoning_result
            )
        
        elif reasoning_result["status"] == "complete":
            return await self._handle_phase_complete(
                session_id, reasoning_result
            )
        
        elif reasoning_result["status"] == "validating":
            return await self._handle_validation_feedback(
                session_id, reasoning_result
            )
        
        else:
            return await self._handle_progress_update(
                session_id, reasoning_result
            )
    
    async def get_conversation_status(self, session_id: str) -> Dict[str, Any]:
        """Get current conversation status and progress"""
        state = self.state_engine.get_state(session_id)
        if not state:
            return {"error": "Session not found"}
        
        pipeline_status = await self.pipeline_orchestrator.get_pipeline_status(session_id)
        
        return {
            "session_id": session_id,
            "current_phase": state.current_phase.value,
            "overall_progress": pipeline_status["overall_progress"],
            "completeness": self.state_engine.calculate_completeness(session_id),
            "total_interactions": state.total_interactions,
            "total_clarifications": state.total_clarifications,
            "pipeline_status": pipeline_status,
            "agent_spec": self._extract_agent_spec(state),
            "next_actions": await self.reasoning_loops.get_next_actions(session_id)
        }
    
    async def preview_agent(self, session_id: str) -> ConversationResponse:
        """Generate and test a preview of the agent being built"""
        state = self.state_engine.get_state(session_id)
        if not state:
            return ConversationResponse(
                type=ResponseType.ERROR,
                message="Session not found",
                data={"error": "session_not_found"}
            )
        
        # Check if enough information for preview
        completeness = self.state_engine.calculate_completeness(session_id)
        if completeness < 0.4:
            return ConversationResponse(
                type=ResponseType.ERROR,
                message="Please provide more information about your agent before previewing.",
                data={"completeness": completeness, "minimum_required": 0.4}
            )
        
        try:
            # Build agent design spec from state
            design_spec = self._build_design_spec(state)
            
            # Create preview
            preview_result = await self.chat_preview.create_enhanced_preview(
                design_spec, 
                self._extract_context(state)
            )
            
            return ConversationResponse(
                type=ResponseType.PREVIEW,
                message="I've created a preview of your agent. You can test it now!",
                data={
                    "preview_id": preview_result["preview_id"],
                    "features": preview_result["features"],
                    "test_url": preview_result["interactive_url"]
                },
                actions=[
                    {
                        "action": "test_preview",
                        "label": "Test Agent Preview",
                        "url": preview_result["interactive_url"]
                    },
                    {
                        "action": "continue_building",
                        "label": "Continue Building"
                    }
                ]
            )
            
        except Exception as e:
            logger.error(f"Failed to create preview: {e}")
            return ConversationResponse(
                type=ResponseType.ERROR,
                message="Failed to create agent preview. Please try again.",
                data={"error": str(e)}
            )
    
    async def export_agent(self, session_id: str) -> Dict[str, Any]:
        """Export the completed agent specification and code"""
        state = self.state_engine.get_state(session_id)
        if not state:
            return {"error": "Session not found"}
        
        # Validate completion
        if state.current_phase != ConversationPhase.DEPLOYMENT_PREPARATION:
            validation = await self.pipeline_orchestrator.get_pipeline_status(session_id)
            return {
                "error": "Agent not ready for export",
                "current_phase": state.current_phase.value,
                "completion": validation["overall_progress"]
            }
        
        try:
            # Build final design spec
            design_spec = self._build_design_spec(state)
            
            # Generate agent code
            agent_config = await self.agent_builder.build_agent(design_spec)
            
            return {
                "success": True,
                "agent_name": state.agent_name,
                "exports": {
                    "design_spec": design_spec.dict(),
                    "agent_code": agent_config["code"],
                    "configuration": agent_config["config"],
                    "deployment": agent_config["deployment"],
                    "documentation": agent_config["docs"]
                },
                "metadata": {
                    "session_id": session_id,
                    "created_at": datetime.utcnow().isoformat(),
                    "conversation_duration": state.total_interactions,
                    "expertise_level": state.user_expertise_level
                }
            }
            
        except Exception as e:
            logger.error(f"Failed to export agent: {e}")
            return {
                "error": "Failed to export agent",
                "details": str(e)
            }
    
    # Private handler methods
    
    async def _handle_clarification_needed(self, 
                                         session_id: str,
                                         reasoning_result: Dict[str, Any]) -> ConversationResponse:
        """Handle case where clarification is needed"""
        clarifications = reasoning_result.get("clarifications", [])
        
        if not clarifications:
            return ConversationResponse(
                type=ResponseType.ERROR,
                message="I need more information but couldn't generate questions.",
                data=reasoning_result
            )
        
        # Format clarification message
        primary_clarification = clarifications[0]
        message = self._format_clarification_message(primary_clarification)
        
        # Track clarification in state
        self.state_engine.update_state(session_id, {
            "add_clarification": {
                "questions": clarifications,
                "timestamp": datetime.utcnow().isoformat()
            }
        })
        
        return ConversationResponse(
            type=ResponseType.CLARIFICATION,
            message=message,
            data={
                "clarification": primary_clarification,
                "all_clarifications": clarifications,
                "parsed_input": reasoning_result.get("parsed")
            },
            actions=self._create_clarification_actions(primary_clarification)
        )
    
    async def _handle_phase_complete(self,
                                   session_id: str,
                                   reasoning_result: Dict[str, Any]) -> ConversationResponse:
        """Handle phase completion"""
        # Advance pipeline
        advance_result = await self.pipeline_orchestrator.advance_pipeline(session_id)
        
        if advance_result["status"] == "completed":
            return ConversationResponse(
                type=ResponseType.COMPLETION,
                message="🎉 Congratulations! Your agent design is complete and ready for deployment.",
                data={
                    "completion_stats": advance_result,
                    "agent_ready": True
                },
                actions=[
                    {"action": "preview_agent", "label": "Preview Agent"},
                    {"action": "export_agent", "label": "Export Agent"},
                    {"action": "start_new", "label": "Build Another Agent"}
                ]
            )
        
        # Get guidance for next phase
        guidance = await self.pipeline_orchestrator.get_stage_guidance(session_id)
        
        message = f"Great! I've completed the {advance_result['previous_stage']} phase. "
        message += f"Now let's work on {guidance['stage']}. {guidance['description']}"
        
        return ConversationResponse(
            type=ResponseType.PROGRESS,
            message=message,
            data={
                "phase_completed": advance_result["previous_stage"],
                "new_phase": advance_result["current_stage"],
                "guidance": guidance
            },
            actions=guidance["progress"]["remaining"][:3]  # Show top 3 actions
        )
    
    async def _handle_validation_feedback(self,
                                        session_id: str,
                                        reasoning_result: Dict[str, Any]) -> ConversationResponse:
        """Handle validation feedback"""
        validation = reasoning_result.get("validation", {})
        recommendations = reasoning_result.get("recommendations", [])
        
        # Find first error or warning
        issues = []
        for result in validation:
            if not result.get("valid"):
                issues.append({
                    "field": result["field"],
                    "message": result["message"],
                    "severity": result["severity"]
                })
        
        if not issues:
            message = "Good progress! Your inputs look good so far."
        else:
            primary_issue = issues[0]
            message = f"I noticed something about your {primary_issue['field']}: {primary_issue['message']}"
            
            if recommendations:
                message += f"\n\nSuggestion: {recommendations[0]}"
        
        return ConversationResponse(
            type=ResponseType.GUIDANCE,
            message=message,
            data={
                "validation_results": validation,
                "issues": issues,
                "recommendations": recommendations
            },
            actions=await self.reasoning_loops.get_next_actions(session_id)
        )
    
    async def _handle_progress_update(self,
                                    session_id: str,
                                    reasoning_result: Dict[str, Any]) -> ConversationResponse:
        """Handle general progress update"""
        state = self.state_engine.get_state(session_id)
        pipeline_status = await self.pipeline_orchestrator.get_pipeline_status(session_id)
        
        message = "Thank you for that information. "
        
        # Add context about what was captured
        if reasoning_result.get("parsed"):
            parsed = reasoning_result["parsed"]
            if parsed.get("domain"):
                message += f"I understand you're building an agent for {parsed['domain']}. "
            if parsed.get("purpose"):
                message += f"The main purpose is to {parsed['purpose']}. "
        
        # Add next steps
        next_actions = await self.reasoning_loops.get_next_actions(session_id)
        if next_actions:
            message += f"\n\nNext, let's {next_actions[0]['description'].lower()}."
        
        return ConversationResponse(
            type=ResponseType.PROGRESS,
            message=message,
            data={
                "current_phase": state.current_phase.value,
                "progress": pipeline_status["overall_progress"],
                "captured_info": reasoning_result.get("parsed")
            },
            actions=next_actions[:3]
        )
    
    # Helper methods
    
    def _generate_greeting(self, expertise: UserExpertiseLevel) -> str:
        """Generate appropriate greeting based on expertise"""
        greetings = {
            UserExpertiseLevel.BEGINNER: (
                "Welcome! I'm here to help you create your own AI agent. "
                "Don't worry if you're new to this - I'll guide you through each step. "
                "Let's start with the basics: What kind of AI agent would you like to create?"
            ),
            UserExpertiseLevel.INTERMEDIATE: (
                "Hello! I'm Master Architect, and I'll help you design and build a sophisticated AI agent. "
                "We'll go through a structured process to ensure your agent has all the capabilities you need. "
                "To begin, can you describe your agent idea and what problem it will solve?"
            ),
            UserExpertiseLevel.ADVANCED: (
                "Welcome! Let's build your AI agent together. I'll help you define the architecture, "
                "capabilities, and implementation details. Feel free to be as technical as you'd like. "
                "What's your vision for this agent?"
            ),
            UserExpertiseLevel.DEVELOPER: (
                "Hey! Ready to build something powerful? I'll help you architect a production-ready agent "
                "with all the bells and whistles. You can jump between phases as needed. "
                "What are we building today?"
            )
        }
        
        return greetings.get(expertise, greetings[UserExpertiseLevel.INTERMEDIATE])
    
    def _format_clarification_message(self, clarification: Dict[str, Any]) -> str:
        """Format clarification request into natural message"""
        message = clarification["question"]
        
        if clarification.get("context"):
            message += f"\n\n{clarification['context']}"
        
        if clarification.get("options") and len(clarification["options"]) > 0:
            message += "\n\nPlease choose from:"
            for i, option in enumerate(clarification["options"], 1):
                message += f"\n{i}. {option}"
            
            if clarification.get("allow_custom", True):
                message += f"\n{len(clarification['options']) + 1}. Other (please specify)"
        
        return message
    
    def _create_clarification_actions(self, clarification: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Create action buttons for clarification"""
        actions = []
        
        if clarification.get("options"):
            for option in clarification["options"][:5]:  # Limit to 5 options
                actions.append({
                    "action": "select_option",
                    "label": option,
                    "value": option
                })
        
        return actions
    
    def _build_design_spec(self, state: Any) -> AgentDesignSpec:
        """Build AgentDesignSpec from conversation state"""
        return AgentDesignSpec(
            name=state.agent_name or "unnamed_agent",
            description=state.agent_purpose or "",
            version="1.0.0",
            author=f"Master Architect v2.0 ({state.user_expertise_level})",
            core_purpose=state.agent_purpose,
            capabilities=state.design_parameters.get("capabilities", []),
            primary_domain=state.domain_context.get("primary_domain"),
            target_audience=state.design_parameters.get("target_users", []),
            example_queries=state.design_parameters.get("example_queries", []),
            core_values=state.ethical_rules[:3] if state.ethical_rules else [],
            behavior_guidelines=[],
            conversation_style={
                "tone": state.personality_traits.get("tone", "professional"),
                "formality_level": state.personality_traits.get("formality", "balanced"),
                "personality_traits": list(state.personality_traits.keys())
            },
            ethical_constraints=[rule.get("constraint") for rule in state.ethical_rules],
            knowledge_domains=state.design_parameters.get("knowledge_domains", []),
            operational_guidelines={
                "response_format": state.design_parameters.get("output_format", "conversational"),
                "context_handling": "maintain_conversation_flow"
            }
        )
    
    def _extract_context(self, state: Any) -> Dict[str, Any]:
        """Extract context for other components"""
        return {
            "session_id": state.session_id,
            "expertise_level": state.user_expertise_level,
            "preferences": state.user_preferences,
            "domain_context": state.domain_context,
            "personality_traits": state.personality_traits,
            "ethical_rules": state.ethical_rules,
            "selected_modules": state.selected_modules,
            "design_parameters": state.design_parameters
        }
    
    def _extract_agent_spec(self, state: Any) -> Dict[str, Any]:
        """Extract current agent specification"""
        return {
            "name": state.agent_name,
            "purpose": state.agent_purpose,
            "domain": state.domain_context.get("primary_domain"),
            "capabilities": state.design_parameters.get("capabilities", []),
            "personality": state.personality_traits,
            "ethics": len(state.ethical_rules),
            "modules": state.selected_modules,
            "completeness": self.state_engine.calculate_completeness(state.session_id)
        }