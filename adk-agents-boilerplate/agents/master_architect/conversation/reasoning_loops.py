"""Incremental Reasoning Loops for Master Architect v2.0

Implements iterative reasoning processes that ensure complete understanding
and validation of agent requirements before proceeding to the next phase.
"""

import logging
from typing import Dict, Any, List, Optional, Tuple
from enum import Enum
from dataclasses import dataclass
import asyncio

from .state_engine import ConversationPhase, ConversationalStateEngine
from .clarification_engine import ClarificationEngine, ParsedRequirement, ClarificationRequest

logger = logging.getLogger(__name__)


class ReasoningStatus(str, Enum):
    """Status of reasoning process"""
    INCOMPLETE = "incomplete"
    NEEDS_CLARIFICATION = "needs_clarification"
    VALIDATING = "validating"
    COMPLETE = "complete"
    FAILED = "failed"


class ValidationLevel(str, Enum):
    """Validation strictness levels"""
    BASIC = "basic"          # Minimum requirements
    STANDARD = "standard"    # Recommended requirements
    STRICT = "strict"        # All requirements must be explicit


@dataclass
class ReasoningChain:
    """Represents a chain of reasoning steps"""
    chain_id: str
    phase: ConversationPhase
    steps: List[Dict[str, Any]]
    status: ReasoningStatus
    confidence: float
    validation_results: Dict[str, Any]
    recommendations: List[str]


@dataclass
class ValidationResult:
    """Result of validation check"""
    field: str
    valid: bool
    message: str
    severity: str  # "error", "warning", "info"
    suggestions: List[str] = None


class ReasoningLoops:
    """Manages incremental reasoning and validation loops"""
    
    def __init__(self, 
                 state_engine: ConversationalStateEngine,
                 clarification_engine: ClarificationEngine):
        self.state_engine = state_engine
        self.clarification_engine = clarification_engine
        self.validation_level = ValidationLevel.STANDARD
        
        # Phase-specific validators
        self.phase_validators = {
            ConversationPhase.DOMAIN_DISCOVERY: self._validate_domain_discovery,
            ConversationPhase.CAPABILITY_GATHERING: self._validate_capabilities,
            ConversationPhase.PERSONALITY_DESIGN: self._validate_personality,
            ConversationPhase.KNOWLEDGE_CONFIGURATION: self._validate_knowledge,
            ConversationPhase.ETHICS_SETUP: self._validate_ethics,
            ConversationPhase.MODULE_SELECTION: self._validate_modules,
            ConversationPhase.OUTPUT_DESIGN: self._validate_output,
            ConversationPhase.SIMULATION_TESTING: self._validate_simulation
        }
        
        logger.info("ReasoningLoops initialized")
    
    async def process_input(self, 
                          session_id: str,
                          user_input: str,
                          context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Process user input through reasoning loop"""
        state = self.state_engine.get_state(session_id)
        if not state:
            return {
                "error": "Session not found",
                "status": ReasoningStatus.FAILED
            }
        
        # Create reasoning chain
        chain = ReasoningChain(
            chain_id=f"{session_id}_{state.current_phase.value}_{state.total_interactions}",
            phase=state.current_phase,
            steps=[],
            status=ReasoningStatus.INCOMPLETE,
            confidence=0.0,
            validation_results={},
            recommendations=[]
        )
        
        # Step 1: Parse input
        parsing_step = await self._parse_input_step(user_input, state, context)
        chain.steps.append(parsing_step)
        
        # Step 2: Check for ambiguity
        if parsing_step["parsed"].ambiguity_score > self.clarification_engine.ambiguity_threshold:
            clarification_step = await self._clarification_step(
                parsing_step["parsed"], state
            )
            chain.steps.append(clarification_step)
            chain.status = ReasoningStatus.NEEDS_CLARIFICATION
            
            # Update state with reasoning chain
            self.state_engine.update_state(session_id, {
                "add_reasoning": chain.__dict__
            })
            
            return {
                "status": chain.status,
                "clarifications": clarification_step["clarifications"],
                "parsed": parsing_step["parsed"].__dict__,
                "chain_id": chain.chain_id
            }
        
        # Step 3: Update state with parsed information
        update_step = await self._update_state_step(
            session_id, parsing_step["parsed"], state
        )
        chain.steps.append(update_step)
        
        # Step 4: Validate current phase
        validation_step = await self._validation_step(session_id, state)
        chain.steps.append(validation_step)
        chain.validation_results = validation_step["results"]
        
        # Step 5: Generate recommendations
        recommendation_step = await self._recommendation_step(
            state, validation_step["results"]
        )
        chain.steps.append(recommendation_step)
        chain.recommendations = recommendation_step["recommendations"]
        
        # Determine final status
        if validation_step["all_valid"]:
            chain.status = ReasoningStatus.COMPLETE
            chain.confidence = 0.9
        else:
            chain.status = ReasoningStatus.VALIDATING
            chain.confidence = 0.6
        
        # Update state with reasoning chain
        self.state_engine.update_state(session_id, {
            "add_reasoning": chain.__dict__
        })
        
        return {
            "status": chain.status,
            "confidence": chain.confidence,
            "validation": validation_step["results"],
            "recommendations": chain.recommendations,
            "can_advance": validation_step["can_advance"],
            "chain_id": chain.chain_id
        }
    
    async def validate_phase_completion(self, session_id: str) -> Dict[str, Any]:
        """Validate if current phase is complete and can advance"""
        state = self.state_engine.get_state(session_id)
        if not state:
            return {"error": "Session not found"}
        
        # Get phase validator
        validator = self.phase_validators.get(state.current_phase)
        if not validator:
            return {
                "valid": True,
                "can_advance": True,
                "message": f"No validation required for {state.current_phase.value}"
            }
        
        # Run validation
        validation_results = await validator(state)
        
        # Check if all required validations pass
        errors = [r for r in validation_results if r.severity == "error" and not r.valid]
        warnings = [r for r in validation_results if r.severity == "warning" and not r.valid]
        
        can_advance = len(errors) == 0
        
        return {
            "valid": can_advance,
            "can_advance": can_advance,
            "errors": errors,
            "warnings": warnings,
            "all_results": validation_results,
            "completeness": self.state_engine.calculate_completeness(session_id)
        }
    
    async def get_next_actions(self, session_id: str) -> List[Dict[str, Any]]:
        """Get recommended next actions based on current state"""
        state = self.state_engine.get_state(session_id)
        if not state:
            return []
        
        actions = []
        
        # Check missing requirements
        missing = self.state_engine.get_missing_requirements(session_id)
        for req in missing:
            actions.append({
                "type": "clarification",
                "priority": "high",
                "description": f"Provide {req}",
                "phase": state.current_phase.value
            })
        
        # Check validation results
        if state.validation_results:
            for field, result in state.validation_results.items():
                if not result.get("valid", True):
                    actions.append({
                        "type": "correction",
                        "priority": "medium",
                        "description": f"Correct {field}: {result.get('message', '')}",
                        "suggestions": result.get("suggestions", [])
                    })
        
        # Phase-specific actions
        phase_actions = self._get_phase_specific_actions(state)
        actions.extend(phase_actions)
        
        # Sort by priority
        priority_order = {"high": 0, "medium": 1, "low": 2}
        actions.sort(key=lambda x: priority_order.get(x["priority"], 3))
        
        return actions
    
    # Private step methods
    
    async def _parse_input_step(self, 
                               user_input: str,
                               state: Any,
                               context: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        """Parse user input step"""
        parsed = self.clarification_engine.parse_requirement(user_input, context)
        
        return {
            "step": "parse_input",
            "input": user_input,
            "parsed": parsed,
            "ambiguity_detected": parsed.ambiguity_score > self.clarification_engine.ambiguity_threshold,
            "confidence_scores": parsed.confidence_scores
        }
    
    async def _clarification_step(self,
                                parsed: ParsedRequirement,
                                state: Any) -> Dict[str, Any]:
        """Generate clarifications step"""
        state_dict = {
            "target_users": state.design_parameters.get("target_users"),
            "personality_defined": bool(state.personality_traits)
        }
        
        clarifications = self.clarification_engine.generate_clarifications(
            parsed, state_dict, state.user_expertise_level
        )
        
        return {
            "step": "generate_clarifications",
            "clarification_count": len(clarifications),
            "clarifications": [c.__dict__ for c in clarifications],
            "ambiguity_areas": list(parsed.confidence_scores.keys())
        }
    
    async def _update_state_step(self,
                               session_id: str,
                               parsed: ParsedRequirement,
                               state: Any) -> Dict[str, Any]:
        """Update state with parsed information"""
        updates = {}
        
        if parsed.domain and parsed.confidence_scores.get("domain", 0) > 0.7:
            updates["domain_context"] = {"primary_domain": parsed.domain}
        
        if parsed.purpose and parsed.confidence_scores.get("purpose", 0) > 0.7:
            updates["agent_purpose"] = parsed.purpose
        
        if parsed.functional_components:
            updates["design_parameters"] = {
                "capabilities": parsed.functional_components
            }
        
        if parsed.constraints:
            updates["design_parameters"] = {
                "constraints": parsed.constraints
            }
        
        # Apply updates
        for key, value in updates.items():
            self.state_engine.update_state(session_id, {key: value})
        
        return {
            "step": "update_state",
            "updates_applied": list(updates.keys()),
            "field_count": len(updates)
        }
    
    async def _validation_step(self, session_id: str, state: Any) -> Dict[str, Any]:
        """Validate current state"""
        validator = self.phase_validators.get(state.current_phase)
        
        if not validator:
            return {
                "step": "validation",
                "results": [],
                "all_valid": True,
                "can_advance": True
            }
        
        results = await validator(state)
        
        errors = [r for r in results if r.severity == "error" and not r.valid]
        all_valid = len(errors) == 0
        
        # Update validation results in state
        validation_dict = {r.field: r.__dict__ for r in results}
        self.state_engine.update_state(session_id, {
            "validation_results": validation_dict
        })
        
        return {
            "step": "validation",
            "results": [r.__dict__ for r in results],
            "all_valid": all_valid,
            "can_advance": all_valid,
            "error_count": len(errors)
        }
    
    async def _recommendation_step(self,
                                 state: Any,
                                 validation_results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate recommendations based on validation"""
        recommendations = []
        
        # Based on validation failures
        for result in validation_results:
            if not result["valid"] and result.get("suggestions"):
                recommendations.extend(result["suggestions"])
        
        # Phase-specific recommendations
        if state.current_phase == ConversationPhase.DOMAIN_DISCOVERY:
            if not state.domain_context.get("target_market"):
                recommendations.append("Consider specifying your target market or industry")
                
        elif state.current_phase == ConversationPhase.CAPABILITY_GATHERING:
            if len(state.design_parameters.get("capabilities", [])) < 3:
                recommendations.append("Add more specific capabilities to make your agent more useful")
                
        elif state.current_phase == ConversationPhase.PERSONALITY_DESIGN:
            if not state.personality_traits.get("tone"):
                recommendations.append("Define the conversational tone (formal, casual, friendly, etc.)")
        
        return {
            "step": "generate_recommendations",
            "recommendations": recommendations,
            "recommendation_count": len(recommendations)
        }
    
    # Phase validators
    
    async def _validate_domain_discovery(self, state: Any) -> List[ValidationResult]:
        """Validate domain discovery phase"""
        results = []
        
        # Check agent purpose
        if not state.agent_purpose:
            results.append(ValidationResult(
                field="agent_purpose",
                valid=False,
                message="Agent purpose is required",
                severity="error",
                suggestions=["Describe what your agent will do", "Explain the main goal"]
            ))
        elif len(state.agent_purpose) < 10:
            results.append(ValidationResult(
                field="agent_purpose",
                valid=False,
                message="Agent purpose is too brief",
                severity="warning",
                suggestions=["Provide more detail about the agent's purpose"]
            ))
        else:
            results.append(ValidationResult(
                field="agent_purpose",
                valid=True,
                message="Agent purpose is well defined",
                severity="info"
            ))
        
        # Check domain context
        if not state.domain_context or not state.domain_context.get("primary_domain"):
            results.append(ValidationResult(
                field="domain_context",
                valid=False,
                message="Domain context is required",
                severity="error",
                suggestions=["Specify the industry or field", "Describe the domain"]
            ))
        else:
            results.append(ValidationResult(
                field="domain_context",
                valid=True,
                message="Domain context is defined",
                severity="info"
            ))
        
        return results
    
    async def _validate_capabilities(self, state: Any) -> List[ValidationResult]:
        """Validate capability gathering phase"""
        results = []
        
        capabilities = state.design_parameters.get("capabilities", [])
        
        if not capabilities:
            results.append(ValidationResult(
                field="capabilities",
                valid=False,
                message="No capabilities defined",
                severity="error",
                suggestions=["List specific tasks the agent should perform",
                           "Describe key functions needed"]
            ))
        elif len(capabilities) < 2:
            results.append(ValidationResult(
                field="capabilities",
                valid=False,
                message="Too few capabilities defined",
                severity="warning",
                suggestions=["Add more specific capabilities",
                           "Consider additional use cases"]
            ))
        else:
            results.append(ValidationResult(
                field="capabilities",
                valid=True,
                message=f"{len(capabilities)} capabilities defined",
                severity="info"
            ))
        
        # Check target users
        if not state.design_parameters.get("target_users"):
            results.append(ValidationResult(
                field="target_users",
                valid=False,
                message="Target users not specified",
                severity="error" if self.validation_level == ValidationLevel.STRICT else "warning",
                suggestions=["Identify who will use the agent",
                           "Describe your target audience"]
            ))
        
        return results
    
    async def _validate_personality(self, state: Any) -> List[ValidationResult]:
        """Validate personality design phase"""
        results = []
        
        if not state.personality_traits:
            results.append(ValidationResult(
                field="personality_traits",
                valid=False,
                message="No personality traits defined",
                severity="warning",
                suggestions=["Define the agent's personality",
                           "Specify interaction style"]
            ))
        else:
            # Check key personality aspects
            aspects = ["tone", "formality", "personality_type"]
            missing_aspects = [a for a in aspects if a not in state.personality_traits]
            
            if missing_aspects:
                results.append(ValidationResult(
                    field="personality_completeness",
                    valid=False,
                    message=f"Missing personality aspects: {', '.join(missing_aspects)}",
                    severity="warning",
                    suggestions=[f"Define {aspect}" for aspect in missing_aspects]
                ))
            else:
                results.append(ValidationResult(
                    field="personality_traits",
                    valid=True,
                    message="Personality well defined",
                    severity="info"
                ))
        
        return results
    
    async def _validate_knowledge(self, state: Any) -> List[ValidationResult]:
        """Validate knowledge configuration phase"""
        results = []
        
        if not state.knowledge_sources:
            if state.domain_context.get("requires_specialized_knowledge"):
                results.append(ValidationResult(
                    field="knowledge_sources",
                    valid=False,
                    message="Knowledge sources required for this domain",
                    severity="error",
                    suggestions=["Add domain-specific knowledge sources",
                               "Upload relevant documents or data"]
                ))
            else:
                results.append(ValidationResult(
                    field="knowledge_sources",
                    valid=True,
                    message="General knowledge sufficient",
                    severity="info"
                ))
        else:
            results.append(ValidationResult(
                field="knowledge_sources",
                valid=True,
                message=f"{len(state.knowledge_sources)} knowledge sources configured",
                severity="info"
            ))
        
        return results
    
    async def _validate_ethics(self, state: Any) -> List[ValidationResult]:
        """Validate ethics setup phase"""
        results = []
        
        if not state.ethical_rules:
            results.append(ValidationResult(
                field="ethical_rules",
                valid=False,
                message="No ethical constraints defined",
                severity="error" if self._requires_ethics(state) else "warning",
                suggestions=["Define ethical boundaries",
                           "Specify what the agent should not do"]
            ))
        else:
            results.append(ValidationResult(
                field="ethical_rules",
                valid=True,
                message=f"{len(state.ethical_rules)} ethical rules defined",
                severity="info"
            ))
        
        return results
    
    async def _validate_modules(self, state: Any) -> List[ValidationResult]:
        """Validate module selection phase"""
        results = []
        
        if not state.selected_modules:
            results.append(ValidationResult(
                field="selected_modules",
                valid=False,
                message="No modules selected",
                severity="warning",
                suggestions=["Select required modules",
                           "Choose features needed"]
            ))
        else:
            # Check module compatibility
            incompatible = self._check_module_compatibility(state.selected_modules)
            if incompatible:
                results.append(ValidationResult(
                    field="module_compatibility",
                    valid=False,
                    message=f"Incompatible modules: {', '.join(incompatible)}",
                    severity="error",
                    suggestions=["Remove incompatible modules",
                               "Choose alternative modules"]
                ))
            else:
                results.append(ValidationResult(
                    field="selected_modules",
                    valid=True,
                    message=f"{len(state.selected_modules)} modules selected",
                    severity="info"
                ))
        
        return results
    
    async def _validate_output(self, state: Any) -> List[ValidationResult]:
        """Validate output design phase"""
        results = []
        
        output_format = state.design_parameters.get("output_format")
        
        if not output_format:
            results.append(ValidationResult(
                field="output_format",
                valid=False,
                message="Output format not specified",
                severity="error",
                suggestions=["Specify how the agent should respond",
                           "Choose output format (chat, API, etc.)"]
            ))
        else:
            results.append(ValidationResult(
                field="output_format",
                valid=True,
                message=f"Output format: {output_format}",
                severity="info"
            ))
        
        return results
    
    async def _validate_simulation(self, state: Any) -> List[ValidationResult]:
        """Validate simulation testing phase"""
        results = []
        
        if not state.validation_results.get("simulation_run"):
            results.append(ValidationResult(
                field="simulation",
                valid=False,
                message="Simulation not yet run",
                severity="warning",
                suggestions=["Run simulation to test agent",
                           "Validate agent behavior"]
            ))
        else:
            sim_results = state.validation_results["simulation_run"]
            if sim_results.get("passed"):
                results.append(ValidationResult(
                    field="simulation",
                    valid=True,
                    message="Simulation passed",
                    severity="info"
                ))
            else:
                results.append(ValidationResult(
                    field="simulation",
                    valid=False,
                    message="Simulation failed",
                    severity="error",
                    suggestions=["Review simulation failures",
                               "Adjust agent configuration"]
                ))
        
        return results
    
    # Helper methods
    
    def _requires_ethics(self, state: Any) -> bool:
        """Check if domain requires ethical constraints"""
        high_risk_domains = ["healthcare", "finance", "legal", "education", "mental_health"]
        domain = state.domain_context.get("primary_domain", "").lower()
        return any(risk_domain in domain for risk_domain in high_risk_domains)
    
    def _check_module_compatibility(self, modules: List[str]) -> List[str]:
        """Check for incompatible module combinations"""
        incompatible_pairs = [
            ("strict_mode", "creative_mode"),
            ("minimal_output", "verbose_output"),
            ("sync_processing", "async_processing")
        ]
        
        incompatible = []
        for module1, module2 in incompatible_pairs:
            if module1 in modules and module2 in modules:
                incompatible.extend([module1, module2])
        
        return list(set(incompatible))
    
    def _get_phase_specific_actions(self, state: Any) -> List[Dict[str, Any]]:
        """Get actions specific to current phase"""
        actions = []
        
        if state.current_phase == ConversationPhase.CAPABILITY_GATHERING:
            if len(state.design_parameters.get("capabilities", [])) < 5:
                actions.append({
                    "type": "suggestion",
                    "priority": "low",
                    "description": "Consider adding more capabilities for a richer agent",
                    "phase": state.current_phase.value
                })
                
        elif state.current_phase == ConversationPhase.PERSONALITY_DESIGN:
            if not state.personality_traits.get("backstory"):
                actions.append({
                    "type": "enhancement",
                    "priority": "low",
                    "description": "Add a backstory for more engaging personality",
                    "phase": state.current_phase.value
                })
        
        return actions