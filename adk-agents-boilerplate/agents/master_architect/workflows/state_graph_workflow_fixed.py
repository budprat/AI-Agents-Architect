"""
Fixed StateGraph-based workflow orchestration for Master Architect V2.0
Fixes the conversation loop issue when processing user domain responses
"""

import asyncio
from typing import Dict, List, Optional, Any, Literal
from datetime import datetime
from langgraph.graph import StateGraph, MessagesState, END
from langgraph.types import Command
from langfuse import Langfuse
from opentelemetry import trace
import json
import logging

from agents.master_architect.models import (
    WorkflowStep, WorkflowState as BaseWorkflowState, 
    AgentDesignSpec, ModuleConfig
)
from common.models import AgentResponse
from agents.master_architect.sub_agents.sub_agent_registry import get_sub_agent_registry
from agents.master_architect.visualization.diagram_generator import DiagramGenerator
from config.settings import settings

logger = logging.getLogger(__name__)

# Initialize tracing
tracer = trace.get_tracer("master-architect-workflow")

# Initialize Langfuse with configuration
try:
    if settings.langfuse.enabled and settings.langfuse.public_key:
        langfuse_client = Langfuse(
            public_key=settings.langfuse.public_key,
            secret_key=settings.langfuse.secret_key,
            host=settings.langfuse.host
        )
    else:
        langfuse_client = None
except Exception as e:
    print(f"Warning: Failed to initialize Langfuse: {e}")
    langfuse_client = None


class ArchitectBuildState(MessagesState):
    """Extended state for the architect building process with StateGraph"""
    # Project metadata
    project_id: str = ""
    session_id: str = ""
    
    # Build phases data
    domain: str = ""
    requirements: Dict[str, Any] = {}
    architecture: Dict[str, Any] = {}
    ethical_config: Dict[str, Any] = {}
    selected_modules: List[str] = []
    output_format: Dict[str, Any] = {}
    validation_results: Dict[str, Any] = {}
    deployment_package: Dict[str, Any] = {}
    
    # Sacred continuity memory - immutable decisions
    design_decisions: List[Dict[str, Any]] = []
    locked_constraints: Dict[str, Any] = {}
    
    # Control flow
    current_phase: str = "initiation"
    phase_status: Dict[str, str] = {}
    user_approvals: Dict[str, bool] = {}
    
    # Conversation and context
    conversation_history: List[Dict[str, str]] = []
    context: Dict[str, Any] = {}
    
    # Validation and errors
    validation_errors: List[str] = []
    warnings: List[str] = []


class StateGraphWorkflow:
    """
    Fixed workflow orchestration using LangGraph StateGraph.
    Resolves conversation loop issues with domain responses.
    """
    
    def __init__(self, architect):
        self.architect = architect
        self.langfuse = langfuse_client
        
        # Initialize sub-agent registry
        registry = get_sub_agent_registry()
        registry.initialize()
        
        # Initialize components
        self._initialize_components()
    
    def _trace_phase(self, phase_name: str, metadata: Dict[str, Any] = None):
        """Helper method to trace workflow phases with Langfuse"""
        class NoOpTrace:
            """No-op trace context manager when Langfuse is not available"""
            def __enter__(self):
                return self
            def __exit__(self, exc_type, exc_val, exc_tb):
                pass
            def __setattr__(self, name, value):
                pass
        
        # Temporarily disable Langfuse due to API compatibility issues
        return NoOpTrace()
    
    def _initialize_components(self):
        """Initialize workflow components"""
        self.sub_agents = get_sub_agent_registry()
        
        # Initialize diagram generator
        self.diagram_generator = DiagramGenerator()
        
        self.workflow = self._create_workflow()
        
    def _create_workflow(self) -> StateGraph:
        """Create the main StateGraph workflow with all phases and transitions"""
        workflow = StateGraph(ArchitectBuildState)
        
        # Define all workflow nodes (phases)
        workflow.add_node("initiation", self.phase_1_initiation)
        workflow.add_node("domain_setup", self.phase_2_domain_setup)
        workflow.add_node("pipeline_design", self.phase_3_pipeline_design)
        workflow.add_node("ethics_safety", self.phase_4_ethics_safety)
        workflow.add_node("module_selection", self.phase_5_module_selection)
        workflow.add_node("output_design", self.phase_6_output_design)
        workflow.add_node("simulation", self.phase_7_simulation)
        workflow.add_node("deployment", self.phase_8_deployment)
        
        # Add review and continuity check nodes
        workflow.add_node("review_checkpoint", self.review_checkpoint)
        workflow.add_node("continuity_check", self.continuity_check)
        workflow.add_node("error_handler", self.error_handler)
        
        # Set entry point
        workflow.set_entry_point("initiation")
        
        # Add conditional edges based on user approval and continuity
        def route_from_initiation(x):
            if x.get("phase_status", {}).get("initiation") == "complete":
                return "review_checkpoint"
            elif x.get("awaiting_response"):
                return END
            else:
                # Prevent infinite loops - if we're here without awaiting_response or completion, go to END
                return END
        
        workflow.add_conditional_edges(
            "initiation",
            route_from_initiation,
            {
                "review_checkpoint": "review_checkpoint",
                END: END
            }
        )
        
        # Review checkpoint routing
        workflow.add_conditional_edges(
            "review_checkpoint",
            self._route_from_review,
            {
                "domain_setup": "domain_setup",
                "pipeline_design": "pipeline_design",
                "ethics_safety": "ethics_safety",
                "module_selection": "module_selection",
                "output_design": "output_design",
                "simulation": "simulation",
                "deployment": "deployment",
                "error_handler": "error_handler",
                END: END
            }
        )
        
        # Add edges from each phase back to continuity check
        for phase in ["domain_setup", "pipeline_design", "ethics_safety", 
                     "module_selection", "output_design", "simulation"]:
            workflow.add_edge(phase, "continuity_check")
        
        # Continuity check routing
        workflow.add_conditional_edges(
            "continuity_check",
            lambda x: "review_checkpoint" if x.get("validation_errors", []) == [] else "error_handler",
            {
                "review_checkpoint": "review_checkpoint",
                "error_handler": "error_handler"
            }
        )
        
        # Error handler can route back to any phase for correction
        workflow.add_conditional_edges(
            "error_handler",
            lambda x: x.get("return_to_phase", "initiation"),
            {phase: phase for phase in ["initiation", "domain_setup", "pipeline_design", 
                                       "ethics_safety", "module_selection", "output_design", 
                                       "simulation", "deployment"]}
        )
        
        # Deployment leads to END
        workflow.add_edge("deployment", END)
        
        # Compile the workflow
        return workflow.compile()
    
    def _route_from_review(self, state: ArchitectBuildState) -> str:
        """Determine next phase based on approvals and completion status"""
        # Check if user approved current phase
        current_phase = state.get("current_phase", "initiation")
        
        if not state.get("user_approvals", {}).get(current_phase, False):
            # User didn't approve, stay in current phase for revision
            return current_phase
        
        # Determine next phase based on what's not yet complete
        phase_order = [
            "initiation", "domain_setup", "pipeline_design", 
            "ethics_safety", "module_selection", "output_design",
            "simulation", "deployment"
        ]
        
        phase_status = state.get("phase_status", {})
        
        for phase in phase_order:
            if phase_status.get(phase) != "complete":
                return phase
        
        # All phases complete
        return END
    
    @tracer.start_as_current_span("phase_1_initiation")
    async def phase_1_initiation(self, state: ArchitectBuildState) -> Command:
        """Phase 1: Project Initiation - Gather core requirements"""
        span = trace.get_current_span()
        span.set_attribute("phase", "initiation")
        
        with self._trace_phase("project_initiation", {"session_id": state.get("session_id")}) as lf_trace:
            lf_trace.input = {"current_state": state.get("current_phase")}
            
            # Create initiation prompt
            initiation_prompt = """
🚀 **Master Architect V2.0 - Project Initiation**

Welcome! I'll guide you through creating a professional-grade AI agent using our enhanced 8-step process.

Let's start with understanding your vision:

1. **Domain**: What field or industry is your agent for?
   (e.g., healthcare, finance, education, customer service)

2. **Core Purpose**: What primary problem will your agent solve?
   (Be specific about the main objective)

3. **Target Users**: Who will use this agent?
   (e.g., developers, business analysts, general public)

4. **Expected Scale**: How many users/requests do you anticipate?
   (This helps us design for the right performance level)

5. **Compliance Needs**: Any regulatory requirements?
   (e.g., HIPAA, GDPR, financial regulations)

Please provide your answers, and I'll help refine them into a professional specification.
"""
            
            # Check if this is a continuation or new session
            messages = state.get("messages", [])
            
            # Check if we need to show the initiation prompt
            has_shown_prompt = any(
                (hasattr(msg, 'role') and msg.role == "assistant" or 
                 isinstance(msg, dict) and msg.get("role") == "assistant") and 
                "Master Architect V2.0" in (msg.content if hasattr(msg, 'content') else msg.get("content", ""))
                for msg in messages
            )
            
            # Also check phase_status for a more reliable indicator
            if not has_shown_prompt:
                has_shown_prompt = state.get("phase_status", {}).get("initiation_prompt_shown", False)
            
            # Check if we have already extracted requirements that need confirmation
            has_extracted_requirements = state.get("phase_status", {}).get("initiation_requirements_extracted", False)
            
            if not state.get("requirements") and not has_shown_prompt:
                # First time - show the prompt
                return Command(
                    goto=END,  # End to wait for user response
                    update={
                        "messages": state.get("messages", []) + [{"role": "assistant", "content": initiation_prompt}],
                        "current_phase": "initiation",
                        "awaiting_response": True,
                        "phase_status": {**state.get("phase_status", {}), "initiation_prompt_shown": True}
                    }
                )
            elif not state.get("requirements") and has_shown_prompt and not has_extracted_requirements:
                # Parse user response and extract requirements
                user_message = self._get_last_user_message(state)
                
                # Check if we have valid input to process
                if not user_message.strip():
                    # Empty input - ask for clarification
                    clarification_prompt = """
I notice you haven't provided any information yet. To help you create your AI agent, I need some basic details.

Please tell me:
- What domain or field is your agent for?
- What problem should it solve?

For example: "I need a customer service agent for e-commerce" or "I want to build a medical assistant for patient triage"
"""
                    return Command(
                        goto=END,
                        update={
                            "messages": state.get("messages", []) + [{"role": "assistant", "content": clarification_prompt}],
                            "current_phase": "initiation",
                            "awaiting_response": True,
                            "phase_status": {**state.get("phase_status", {}), "initiation_prompt_shown": True}
                        }
                    )
                
                # Extract requirements from user input
                requirements = await self._extract_initiation_requirements(user_message)
                
                # Check if extraction was successful
                if self._is_placeholder_extraction(requirements):
                    # Extraction failed - ask for specific clarification
                    specific_prompt = self._generate_specific_clarification(user_message)
                    return Command(
                        goto=END,
                        update={
                            "messages": state.get("messages", []) + [{"role": "assistant", "content": specific_prompt}],
                            "current_phase": "initiation",
                            "awaiting_response": True,
                            "phase_status": {**state.get("phase_status", {}), "initiation_prompt_shown": True}
                        }
                    )
                
                # Generate confirmation message
                response_content = self._format_requirements_confirmation(requirements)
                
                lf_trace.output = {"requirements": requirements}
                
                # Store requirements but don't mark phase complete yet
                return Command(
                    goto=END,
                    update={
                        "requirements": requirements,
                        "messages": state.get("messages", []) + [{"role": "assistant", "content": response_content}],
                        "current_phase": "initiation",
                        "awaiting_response": True,
                        "phase_status": {
                            **state.get("phase_status", {}), 
                            "initiation_requirements_extracted": True
                            # Don't set "initiation": "complete" yet
                        }
                    }
                )
            elif state.get("requirements") and has_extracted_requirements and state.get("phase_status", {}).get("initiation") != "complete":
                # We have extracted requirements, check for user confirmation or corrections
                user_message = self._get_last_user_message(state)
                
                if self._is_approval(user_message):
                    # User approved - create immutable design decision
                    design_decision = {
                        "phase": "initiation",
                        "timestamp": datetime.utcnow().isoformat(),
                        "decisions": state.get("requirements"),
                        "locked": True,
                        "rationale": "Core requirements form the foundation of the agent design"
                    }
                    
                    # NOW mark phase as complete
                    return Command(
                        goto="continuity_check",
                        update={
                            "design_decisions": state.get("design_decisions", []) + [design_decision],
                            "phase_status": {**state.get("phase_status", {}), "initiation": "complete"},
                            "current_phase": "initiation"
                        }
                    )
                else:
                    # User might be providing corrections or additional info
                    updated_requirements = await self._update_requirements_from_input(
                        state.get("requirements"), user_message
                    )
                    
                    # Generate updated confirmation
                    response_content = self._format_requirements_confirmation(updated_requirements)
                    
                    return Command(
                        goto=END,
                        update={
                            "requirements": updated_requirements,
                            "messages": state.get("messages", []) + [{"role": "assistant", "content": response_content}],
                            "current_phase": "initiation",
                            "awaiting_response": True
                        }
                    )
            
            # This should not happen in normal flow, but provide a safe fallback
            return Command(
                goto=END,
                update={
                    "messages": state.get("messages", []) + [{"role": "assistant", "content": initiation_prompt}],
                    "current_phase": "initiation",
                    "awaiting_response": True,
                    "phase_status": {**state.get("phase_status", {}), "initiation_prompt_shown": True}
                }
            )
    
    # Helper methods for the fixed initiation phase
    def _get_last_user_message(self, state: ArchitectBuildState) -> str:
        """Extract the last user message from state"""
        for msg in reversed(state.get("messages", [])):
            if hasattr(msg, 'role'):
                role = msg.role
                content = msg.content
            elif isinstance(msg, dict):
                role = msg.get("role")
                content = msg.get("content", "")
            else:
                continue
            
            if role == "user":
                return content or ""
        return ""
    
    def _is_approval(self, message: str) -> bool:
        """Check if message indicates approval"""
        approval_words = ["yes", "approve", "confirmed", "proceed", "correct", "looks good", 
                         "that's right", "exactly", "perfect", "great", "sounds good"]
        return any(word in message.lower() for word in approval_words)
    
    def _is_placeholder_extraction(self, requirements: Dict[str, Any]) -> bool:
        """Check if extraction resulted in placeholder values"""
        placeholders = ["extracted from user input", "general", "Not specified", ""]
        
        # Check key fields
        if requirements.get("domain") in placeholders:
            return True
        if requirements.get("purpose") in placeholders:
            return True
        
        return False
    
    def _generate_specific_clarification(self, user_input: str) -> str:
        """Generate specific clarification based on what was provided"""
        user_input_lower = user_input.lower()
        
        # Check what information might be missing
        if any(word in user_input_lower for word in ["education", "tutor", "teach", "learn"]):
            return """
I see you're interested in the education domain! To better understand your needs:

1. **Specific Focus**: What type of educational tutoring?
   - Subject-specific (math, science, languages)?
   - General academic support?
   - Test preparation?
   - Professional skills?

2. **Target Audience**: Who will use this tutor?
   - K-12 students?
   - College students?
   - Adult learners?
   - Professional development?

3. **Key Features**: What should the tutor do?
   - Answer questions?
   - Create lesson plans?
   - Track progress?
   - Provide exercises?

Please provide more details about your educational tutoring agent.
"""
        
        # Generic clarification
        return """
I need a bit more information to understand your requirements:

1. What specific domain or industry is your agent for?
2. What main problem will it solve?
3. Who are the intended users?

For example: "I need a financial advisor agent for personal investment planning" or 
"I want a healthcare agent to help with patient symptom assessment"

Please provide more details about your agent idea.
"""
    
    def _format_requirements_confirmation(self, requirements: Dict[str, Any]) -> str:
        """Format requirements for user confirmation"""
        # Make the domain more readable
        domain_display = requirements.get('domain', 'Not specified')
        if domain_display == 'education':
            domain_display = 'Education/Tutoring'
        elif domain_display == 'health_fitness':
            domain_display = 'Healthcare/Fitness'
        
        return f"""
✅ **Project Requirements Captured**

Based on your input, here's what I understand:

**Domain**: {domain_display}
**Purpose**: {requirements.get('purpose', 'Not specified')}
**Target Users**: {', '.join(requirements.get('target_users', ['Not specified'])) if isinstance(requirements.get('target_users'), list) else requirements.get('target_users', 'Not specified')}
**Scale**: {requirements.get('scale', 'Medium').title()}
**Compliance**: {', '.join(requirements.get('compliance', [])) if requirements.get('compliance') else 'None specified'}

These requirements will form the foundation of your agent design.

Is this correct? Please type "yes" to proceed, or provide any corrections.
"""
    
    async def _update_requirements_from_input(self, 
                                            current_requirements: Dict[str, Any], 
                                            user_input: str) -> Dict[str, Any]:
        """Update requirements based on user corrections"""
        # Start with current requirements
        updated = current_requirements.copy()
        
        # Re-extract to see if user provided new information
        new_extraction = await self._extract_initiation_requirements(user_input)
        
        # Merge new information if it's not placeholder
        if not self._is_placeholder_extraction(new_extraction):
            if new_extraction.get("domain") not in ["extracted from user input", "general"]:
                updated["domain"] = new_extraction["domain"]
            if new_extraction.get("purpose") not in ["extracted from user input", ""]:
                updated["purpose"] = new_extraction["purpose"]
            if new_extraction.get("target_users") and new_extraction["target_users"] != ["general users"]:
                updated["target_users"] = new_extraction["target_users"]
        
        # Also check for specific corrections in natural language
        if "not" in user_input.lower() or "actually" in user_input.lower() or "meant" in user_input.lower():
            # User is correcting something
            if "domain" in user_input.lower() or "field" in user_input.lower():
                # Try to extract the corrected domain
                domain_correction = await self._extract_domain_correction(user_input)
                if domain_correction:
                    updated["domain"] = domain_correction
        
        return updated
    
    async def _extract_domain_correction(self, user_input: str) -> Optional[str]:
        """Extract domain correction from user input"""
        # Simple pattern matching for corrections
        corrections = {
            "healthcare": ["health", "medical", "patient", "clinical"],
            "education": ["education", "teaching", "tutoring", "learning"],
            "finance": ["finance", "banking", "investment", "trading"],
            "retail": ["retail", "shopping", "ecommerce", "store"],
            "customer_service": ["customer", "support", "help desk"],
        }
        
        user_input_lower = user_input.lower()
        for domain, keywords in corrections.items():
            if any(keyword in user_input_lower for keyword in keywords):
                return domain
        
        return None
    
    async def _extract_initiation_requirements(self, user_input: str) -> Dict[str, Any]:
        """Extract structured requirements from user input"""
        # Use the requirements mapper for better extraction
        if hasattr(self.architect, 'requirements_mapper'):
            mapped = await self.architect.requirements_mapper.map_requirements(user_input)
            
            # Extract domain from metadata or intents
            domain = mapped.metadata.get("domain", "general")
            if not domain or domain == "general":
                # Try to infer from intents and user input
                if any(word in user_input.lower() for word in ["tutor", "education", "teaching", "learning", "student"]):
                    domain = "education"
                elif any(word in user_input.lower() for word in ["health", "medical", "patient", "doctor"]):
                    domain = "healthcare"
                elif any(word in user_input.lower() for word in ["finance", "banking", "investment", "trading"]):
                    domain = "finance"
                elif any(word in user_input.lower() for word in ["customer", "support", "service", "help"]):
                    domain = "customer_service"
            
            # Extract purpose
            purpose = mapped.metadata.get("purpose", "")
            if not purpose and domain:
                # Infer purpose from domain and input
                if domain == "education":
                    purpose = "Provide personalized tutoring and educational support"
                elif domain == "healthcare":
                    purpose = "Assist with healthcare-related queries and guidance"
                elif domain == "finance":
                    purpose = "Provide financial analysis and advice"
                else:
                    purpose = f"Assist users in the {domain} domain"
            
            return {
                "domain": domain,
                "purpose": purpose,
                "target_users": mapped.metadata.get("target_users", ["general users"]),
                "scale": mapped.constraints.get("scale", "medium"),
                "compliance": mapped.constraints.get("compliance", [])
            }
        
        # Fallback to simple extraction
        return {
            "domain": "extracted from user input",
            "purpose": "extracted from user input",
            "target_users": "extracted from user input",
            "scale": "extracted from user input",
            "compliance": "extracted from user input"
        }
    
    # ... rest of the workflow methods remain the same ...
    
    async def process_request(self, state: Dict[str, Any], user_input: str) -> Dict[str, Any]:
        """Process a user request through the StateGraph workflow"""
        # Convert to ArchitectBuildState
        build_state = ArchitectBuildState(**state)
        
        # Only add user message if there's actual input
        if user_input.strip():
            build_state["messages"] = build_state.get("messages", []) + [
                {"role": "user", "content": user_input}
            ]
        
        # Run the workflow with increased recursion limit
        result = await self.workflow.ainvoke(
            build_state,
            config={"recursion_limit": 100}
        )
        
        return result