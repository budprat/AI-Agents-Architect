"""Conversation Bridge for Master Architect v2.0

Bridges the conversational interface with existing v2.0 components,
enabling seamless integration without modifying core functionality.
"""

import logging
from typing import Dict, Any, List, Optional
from dataclasses import dataclass

from agents.master_architect.models import (
    AgentDesignSpec, 
    CoreTask,
    InteractionStyle,
    ValidationResult
)
from agents.master_architect.orchestrators.interactive_planner import InteractivePlanner
from agents.master_architect.workflows.first_principles_workflow import FirstPrinciplesWorkflow
from agents.master_architect.sub_agents.domain_analyzer_v2 import DomainAnalyzerV2Agent
from agents.master_architect.modules.module_registry import ModuleRegistry
from agents.master_architect.builders.agent_builder import AgentBuilder

from .state_engine import ConversationalStateEngine, ConversationPhase
from .conversation_orchestrator import ConversationOrchestrator

logger = logging.getLogger(__name__)


@dataclass
class ConversationContext:
    """Context for bridging conversation to v2.0 components"""
    session_id: str
    state: Any
    design_spec: Optional[AgentDesignSpec] = None
    workflow_state: Optional[Dict[str, Any]] = None
    

class ConversationBridge:
    """Bridges conversational interface with existing Master Architect v2.0"""
    
    def __init__(self, architect=None):
        # Existing v2.0 components
        self.interactive_planner = InteractivePlanner()
        # FirstPrinciplesWorkflow needs architect reference, pass None for now
        self.first_principles_workflow = FirstPrinciplesWorkflow(architect) if architect else None
        self.domain_analyzer = DomainAnalyzerV2Agent()
        self.module_registry = ModuleRegistry()
        self.agent_builder = AgentBuilder()
        
        logger.info("ConversationBridge initialized")
    
    async def sync_state_to_planner(self, 
                                   conversation_state: Any,
                                   session_context: Dict[str, Any]) -> Dict[str, Any]:
        """Sync conversation state to interactive planner"""
        # Build planning context from conversation state
        planning_context = {
            "goal": conversation_state.agent_purpose or "Build an AI agent",
            "preferences": conversation_state.user_preferences,
            "requirements": {
                "domain": conversation_state.domain_context,
                "capabilities": conversation_state.design_parameters.get("capabilities", []),
                "personality": conversation_state.personality_traits,
                "ethics": conversation_state.ethical_rules,
                "modules": conversation_state.selected_modules
            },
            "user_expertise": conversation_state.user_expertise_level,
            "conversation_mode": True
        }
        
        # Start or update planning session
        if not hasattr(self.interactive_planner, 'active_session'):
            result = await self.interactive_planner.start_session(
                planning_context["goal"],
                planning_context["preferences"]
            )
        else:
            result = await self.interactive_planner.update_session(
                session_context.get("planner_session_id"),
                planning_context["requirements"]
            )
        
        return result
    
    async def map_conversation_to_design_spec(self, 
                                            conversation_state: Any) -> AgentDesignSpec:
        """Map conversation state to AgentDesignSpec"""
        # Extract core information
        core_purpose = conversation_state.agent_purpose or "General purpose AI assistant"
        
        # Map capabilities to core tasks
        core_tasks = []
        for cap in conversation_state.design_parameters.get("capabilities", []):
            task = CoreTask(
                name=cap.replace(" ", "_").lower(),
                description=cap,
                priority="high" if len(core_tasks) < 3 else "medium"
            )
            core_tasks.append(task)
        
        # Build conversation style
        conversation_style = {
            "tone": conversation_state.personality_traits.get("tone", "professional"),
            "formality_level": conversation_state.personality_traits.get("formality", "balanced"),
            "personality_traits": list(conversation_state.personality_traits.keys())
        }
        
        # Create design spec
        design_spec = AgentDesignSpec(
            name=conversation_state.agent_name or "custom_agent",
            description=core_purpose[:200],  # Limit description length
            version="1.0.0",
            author="Master Architect v2.0 Conversational",
            
            # Core definition
            core_purpose=core_purpose,
            capabilities=conversation_state.design_parameters.get("capabilities", []),
            core_values=self._extract_core_values(conversation_state),
            
            # Domain and audience
            primary_domain=conversation_state.domain_context.get("primary_domain"),
            secondary_domains=conversation_state.domain_context.get("secondary_domains", []),
            target_audience=conversation_state.design_parameters.get("target_users", []),
            
            # Interaction
            interaction_style=InteractionStyle(
                communication_style=conversation_style["tone"],
                response_format=conversation_state.design_parameters.get("output_format", "conversational")
            ),
            conversation_style=conversation_style,
            example_queries=conversation_state.design_parameters.get("example_queries", []),
            
            # Behavior
            behavior_guidelines=self._generate_behavior_guidelines(conversation_state),
            ethical_constraints=[rule.get("constraint", str(rule)) for rule in conversation_state.ethical_rules],
            
            # Knowledge
            knowledge_domains=conversation_state.design_parameters.get("knowledge_domains", []),
            knowledge_sources=self._format_knowledge_sources(conversation_state),
            
            # Technical
            core_tasks=core_tasks,
            required_modules=conversation_state.selected_modules,
            operational_guidelines=self._generate_operational_guidelines(conversation_state)
        )
        
        return design_spec
    
    async def trigger_sub_agent(self, 
                              agent_type: str,
                              conversation_state: Any,
                              specific_query: Optional[str] = None) -> Dict[str, Any]:
        """Trigger a specific sub-agent with conversation context"""
        context = self._build_sub_agent_context(conversation_state)
        
        if agent_type == "domain_analyzer":
            # Use domain analyzer
            domain_info = {
                "description": conversation_state.agent_purpose or "",
                "capabilities": conversation_state.design_parameters.get("capabilities", []),
                "target_audience": conversation_state.design_parameters.get("target_users", [])
            }
            
            result = await self.domain_analyzer.analyze_extended(
                domain_info.get("description", ""),
                {
                    "capabilities": domain_info["capabilities"],
                    "target_audience": domain_info["target_audience"],
                    "existing_domain": conversation_state.domain_context
                }
            )
            
            return {
                "agent": "domain_analyzer",
                "result": result
            }
            
        elif agent_type == "module_selector":
            # Get recommended modules
            design_spec = await self.map_conversation_to_design_spec(conversation_state)
            modules = self.module_registry.get_modules_for_agent(design_spec)
            
            return {
                "agent": "module_selector",
                "result": {
                    "recommended_modules": [m.name for m in modules],
                    "module_details": {m.name: m.description for m in modules}
                }
            }
            
        else:
            return {
                "error": f"Unknown sub-agent type: {agent_type}"
            }
    
    async def generate_from_conversation(self, 
                                       conversation_state: Any,
                                       output_type: str = "full") -> Dict[str, Any]:
        """Generate agent artifacts from conversation state"""
        # Build design spec
        design_spec = await self.map_conversation_to_design_spec(conversation_state)
        
        # Validate design spec
        validation = self._validate_design_spec(design_spec)
        if not validation.is_valid:
            return {
                "error": "Invalid design specification",
                "validation_errors": validation.errors
            }
        
        # Generate based on output type
        if output_type == "preview":
            # Generate preview configuration
            return {
                "type": "preview",
                "config": {
                    "name": design_spec.name,
                    "instruction": self._generate_preview_instruction(design_spec),
                    "capabilities": design_spec.capabilities[:5],  # Limit for preview
                    "personality": design_spec.conversation_style
                }
            }
            
        elif output_type == "full":
            # Generate full agent
            result = await self.agent_builder.build_agent(design_spec)
            
            return {
                "type": "full",
                "agent_name": design_spec.name,
                "files": result["files"],
                "configuration": result["config"],
                "deployment": result["deployment"]
            }
            
        else:
            return {"error": f"Unknown output type: {output_type}"}
    
    def map_phase_to_workflow_step(self, phase: ConversationPhase) -> Optional[str]:
        """Map conversation phase to first principles workflow step"""
        phase_mapping = {
            ConversationPhase.DOMAIN_DISCOVERY: "understand_problem",
            ConversationPhase.CAPABILITY_GATHERING: "define_requirements", 
            ConversationPhase.PERSONALITY_DESIGN: "design_personality",
            ConversationPhase.KNOWLEDGE_CONFIGURATION: "configure_knowledge",
            ConversationPhase.ETHICS_SETUP: "establish_ethics",
            ConversationPhase.MODULE_SELECTION: "select_architecture",
            ConversationPhase.OUTPUT_DESIGN: "design_output",
            ConversationPhase.SIMULATION_TESTING: "validate_design"
        }
        
        return phase_mapping.get(phase)
    
    # Helper methods
    
    def _build_sub_agent_context(self, conversation_state: Any) -> Dict[str, Any]:
        """Build context for sub-agent calls"""
        return {
            "session_id": conversation_state.session_id,
            "current_phase": conversation_state.current_phase.value,
            "user_expertise": conversation_state.user_expertise_level,
            "domain": conversation_state.domain_context,
            "requirements": {
                "purpose": conversation_state.agent_purpose,
                "capabilities": conversation_state.design_parameters.get("capabilities", []),
                "constraints": conversation_state.ethical_rules
            }
        }
    
    def _extract_core_values(self, conversation_state: Any) -> List[str]:
        """Extract core values from conversation state"""
        values = []
        
        # From ethical rules
        for rule in conversation_state.ethical_rules[:3]:
            if isinstance(rule, dict) and "value" in rule:
                values.append(rule["value"])
            elif isinstance(rule, str):
                values.append(rule)
        
        # From personality traits
        if conversation_state.personality_traits.get("helpful"):
            values.append("Helpfulness")
        if conversation_state.personality_traits.get("accurate"):
            values.append("Accuracy")
        if conversation_state.personality_traits.get("ethical"):
            values.append("Ethical behavior")
            
        return values[:5]  # Limit to 5 core values
    
    def _generate_behavior_guidelines(self, conversation_state: Any) -> List[str]:
        """Generate behavior guidelines from conversation state"""
        guidelines = []
        
        # From personality traits
        personality = conversation_state.personality_traits
        if personality.get("tone") == "friendly":
            guidelines.append("Maintain a warm and approachable tone")
        elif personality.get("tone") == "professional":
            guidelines.append("Keep interactions professional and focused")
            
        # From ethical rules
        for rule in conversation_state.ethical_rules:
            if isinstance(rule, dict) and "guideline" in rule:
                guidelines.append(rule["guideline"])
                
        # From capabilities
        if "customer support" in str(conversation_state.design_parameters.get("capabilities", [])).lower():
            guidelines.append("Prioritize customer satisfaction and problem resolution")
            
        return guidelines
    
    def _format_knowledge_sources(self, conversation_state: Any) -> List[Dict[str, Any]]:
        """Format knowledge sources for design spec"""
        formatted = []
        
        for source in conversation_state.knowledge_sources:
            if isinstance(source, dict):
                formatted.append(source)
            elif isinstance(source, str):
                formatted.append({
                    "type": "text",
                    "description": source
                })
                
        return formatted
    
    def _generate_operational_guidelines(self, conversation_state: Any) -> Dict[str, Any]:
        """Generate operational guidelines"""
        return {
            "response_format": conversation_state.design_parameters.get("output_format", "conversational"),
            "response_length": conversation_state.design_parameters.get("response_length", "balanced"),
            "context_handling": "maintain_conversation_state",
            "error_handling": "graceful_degradation",
            "performance_targets": {
                "response_time": "< 2 seconds",
                "accuracy": "> 90%"
            }
        }
    
    def _validate_design_spec(self, design_spec: AgentDesignSpec) -> ValidationResult:
        """Validate generated design spec"""
        errors = []
        warnings = []
        
        # Required fields
        if not design_spec.name:
            errors.append("Agent name is required")
        if not design_spec.core_purpose:
            errors.append("Core purpose is required")
        if not design_spec.capabilities:
            errors.append("At least one capability is required")
            
        # Warnings
        if len(design_spec.capabilities) < 3:
            warnings.append("Consider adding more capabilities for a richer agent")
        if not design_spec.ethical_constraints:
            warnings.append("No ethical constraints defined")
            
        return ValidationResult(
            is_valid=len(errors) == 0,
            errors=errors,
            warnings=warnings
        )
    
    def _generate_preview_instruction(self, design_spec: AgentDesignSpec) -> str:
        """Generate instruction for preview agent"""
        instruction = f"You are {design_spec.name}, "
        
        # Add purpose
        instruction += f"designed to {design_spec.core_purpose}. "
        
        # Add personality
        if design_spec.conversation_style:
            tone = design_spec.conversation_style.get("tone", "professional")
            instruction += f"You communicate in a {tone} manner. "
            
        # Add key capabilities
        if design_spec.capabilities:
            instruction += "Your key capabilities include: "
            instruction += ", ".join(design_spec.capabilities[:3])
            if len(design_spec.capabilities) > 3:
                instruction += f", and {len(design_spec.capabilities) - 3} more"
            instruction += ". "
            
        # Add ethics
        if design_spec.ethical_constraints:
            instruction += "You always operate within ethical boundaries. "
            
        return instruction