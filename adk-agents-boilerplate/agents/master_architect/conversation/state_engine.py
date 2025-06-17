"""Conversational State Engine for Master Architect v2.0

Maintains sacred continuity across conversation sessions, ensuring that no context
is lost and the agent building process flows smoothly from start to finish.
"""

import logging
from typing import Dict, Any, List, Optional, Set
from datetime import datetime
from copy import deepcopy
import json
from enum import Enum
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)


class ConversationPhase(str, Enum):
    """Phases of the agent building conversation"""
    INITIATION = "initiation"
    DOMAIN_DISCOVERY = "domain_discovery"
    CAPABILITY_GATHERING = "capability_gathering"
    PERSONALITY_DESIGN = "personality_design"
    KNOWLEDGE_CONFIGURATION = "knowledge_configuration"
    ETHICS_SETUP = "ethics_setup"
    MODULE_SELECTION = "module_selection"
    OUTPUT_DESIGN = "output_design"
    SIMULATION_TESTING = "simulation_testing"
    DEPLOYMENT_PREPARATION = "deployment_preparation"
    COMPLETED = "completed"


@dataclass
class ConversationState:
    """Represents the complete state of an agent building conversation"""
    
    # Core identification
    session_id: str
    created_at: datetime = field(default_factory=datetime.utcnow)
    last_updated: datetime = field(default_factory=datetime.utcnow)
    
    # Conversation progress
    current_phase: ConversationPhase = ConversationPhase.INITIATION
    completed_phases: Set[ConversationPhase] = field(default_factory=set)
    
    # User context
    user_expertise_level: str = "intermediate"  # beginner, intermediate, advanced
    user_preferences: Dict[str, Any] = field(default_factory=dict)
    
    # Agent specification building
    agent_name: Optional[str] = None
    agent_purpose: Optional[str] = None
    domain_context: Dict[str, Any] = field(default_factory=dict)
    selected_modules: List[str] = field(default_factory=list)
    design_parameters: Dict[str, Any] = field(default_factory=dict)
    ethical_rules: List[Dict[str, Any]] = field(default_factory=list)
    personality_traits: Dict[str, Any] = field(default_factory=dict)
    knowledge_sources: List[Dict[str, Any]] = field(default_factory=list)
    
    # Conversation history
    interaction_history: List[Dict[str, Any]] = field(default_factory=list)
    clarification_history: List[Dict[str, Any]] = field(default_factory=list)
    reasoning_chains: List[Dict[str, Any]] = field(default_factory=list)
    
    # Validation tracking
    validation_results: Dict[str, Any] = field(default_factory=dict)
    missing_requirements: List[str] = field(default_factory=list)
    ambiguity_flags: Dict[str, Any] = field(default_factory=dict)
    
    # Metadata
    total_interactions: int = 0
    total_clarifications: int = 0
    confidence_score: float = 0.0


class ConversationalStateEngine:
    """Maintains sacred continuity across agent building conversations"""
    
    def __init__(self):
        self.active_states: Dict[str, ConversationState] = {}
        self.state_checkpoints: Dict[str, List[ConversationState]] = {}
        self.max_checkpoints = 10
        
        # Phase requirements mapping
        self.phase_requirements = {
            ConversationPhase.DOMAIN_DISCOVERY: ["agent_purpose", "domain_context"],
            ConversationPhase.CAPABILITY_GATHERING: ["core_capabilities", "target_users"],
            ConversationPhase.PERSONALITY_DESIGN: ["personality_traits", "interaction_style"],
            ConversationPhase.KNOWLEDGE_CONFIGURATION: ["knowledge_domains", "data_sources"],
            ConversationPhase.ETHICS_SETUP: ["ethical_constraints", "safety_rules"],
            ConversationPhase.MODULE_SELECTION: ["required_modules", "optional_features"],
            ConversationPhase.OUTPUT_DESIGN: ["output_formats", "integration_needs"],
            ConversationPhase.SIMULATION_TESTING: ["test_scenarios", "validation_criteria"],
            ConversationPhase.DEPLOYMENT_PREPARATION: ["deployment_target", "configuration"]
        }
        
        logger.info("ConversationalStateEngine initialized")
    
    def create_session(self, session_id: str, initial_context: Optional[Dict[str, Any]] = None) -> ConversationState:
        """Create a new conversation session"""
        state = ConversationState(session_id=session_id)
        
        if initial_context:
            if "user_expertise" in initial_context:
                state.user_expertise_level = initial_context["user_expertise"]
            if "preferences" in initial_context:
                state.user_preferences = initial_context["preferences"]
        
        self.active_states[session_id] = state
        self.state_checkpoints[session_id] = []
        
        logger.info(f"Created new conversation session: {session_id}")
        return state
    
    def get_state(self, session_id: str) -> Optional[ConversationState]:
        """Retrieve current state for a session"""
        return self.active_states.get(session_id)
    
    def update_state(self, session_id: str, updates: Dict[str, Any]) -> bool:
        """Update state while maintaining continuity"""
        state = self.get_state(session_id)
        if not state:
            logger.error(f"Session {session_id} not found")
            return False
        
        # Create checkpoint before update
        self._create_checkpoint(session_id)
        
        # Update timestamp
        state.last_updated = datetime.utcnow()
        
        # Apply updates based on type
        for key, value in updates.items():
            if key == "current_phase":
                state.current_phase = ConversationPhase(value)
            elif key == "add_interaction":
                state.interaction_history.append(value)
                state.total_interactions += 1
            elif key == "add_clarification":
                state.clarification_history.append(value)
                state.total_clarifications += 1
            elif key == "add_reasoning":
                state.reasoning_chains.append(value)
            elif key == "agent_name":
                state.agent_name = value
            elif key == "agent_purpose":
                state.agent_purpose = value
            elif key == "domain_context":
                state.domain_context.update(value)
            elif key == "selected_modules":
                if isinstance(value, list):
                    state.selected_modules = value
                else:
                    state.selected_modules.append(value)
            elif key == "design_parameters":
                state.design_parameters.update(value)
            elif key == "ethical_rules":
                if isinstance(value, list):
                    state.ethical_rules.extend(value)
                else:
                    state.ethical_rules.append(value)
            elif key == "personality_traits":
                state.personality_traits.update(value)
            elif key == "knowledge_sources":
                if isinstance(value, list):
                    state.knowledge_sources.extend(value)
                else:
                    state.knowledge_sources.append(value)
            elif key == "validation_results":
                state.validation_results.update(value)
            elif key == "confidence_score":
                state.confidence_score = value
            else:
                logger.warning(f"Unknown update key: {key}")
        
        logger.debug(f"Updated state for session {session_id}")
        return True
    
    def advance_phase(self, session_id: str) -> Optional[ConversationPhase]:
        """Advance to the next conversation phase"""
        state = self.get_state(session_id)
        if not state:
            return None
        
        # Mark current phase as completed
        state.completed_phases.add(state.current_phase)
        
        # Determine next phase
        phase_order = list(ConversationPhase)
        current_index = phase_order.index(state.current_phase)
        
        if current_index < len(phase_order) - 1:
            next_phase = phase_order[current_index + 1]
            self.update_state(session_id, {"current_phase": next_phase})
            logger.info(f"Advanced session {session_id} to phase: {next_phase}")
            return next_phase
        
        return None
    
    def get_missing_requirements(self, session_id: str) -> List[str]:
        """Analyze state for missing requirements"""
        state = self.get_state(session_id)
        if not state:
            return []
        
        missing = []
        current_requirements = self.phase_requirements.get(state.current_phase, [])
        
        for req in current_requirements:
            if req == "agent_purpose" and not state.agent_purpose:
                missing.append("Agent purpose or primary goal")
            elif req == "domain_context" and not state.domain_context:
                missing.append("Domain or industry context")
            elif req == "core_capabilities" and "capabilities" not in state.design_parameters:
                missing.append("Core capabilities and functions")
            elif req == "target_users" and "target_users" not in state.design_parameters:
                missing.append("Target users or audience")
            elif req == "personality_traits" and not state.personality_traits:
                missing.append("Personality traits and characteristics")
            elif req == "interaction_style" and "interaction_style" not in state.design_parameters:
                missing.append("Interaction style and tone")
            elif req == "ethical_constraints" and not state.ethical_rules:
                missing.append("Ethical constraints and boundaries")
            elif req == "knowledge_domains" and not state.knowledge_sources:
                missing.append("Knowledge domains and expertise areas")
        
        state.missing_requirements = missing
        return missing
    
    def calculate_completeness(self, session_id: str) -> float:
        """Calculate how complete the agent specification is"""
        state = self.get_state(session_id)
        if not state:
            return 0.0
        
        total_fields = 0
        filled_fields = 0
        
        # Check core fields
        core_fields = [
            ("agent_name", state.agent_name),
            ("agent_purpose", state.agent_purpose),
            ("domain_context", state.domain_context),
            ("personality_traits", state.personality_traits),
            ("ethical_rules", state.ethical_rules),
            ("selected_modules", state.selected_modules)
        ]
        
        for field_name, field_value in core_fields:
            total_fields += 1
            if field_value:
                filled_fields += 1
        
        # Check design parameters
        expected_params = [
            "capabilities", "target_users", "interaction_style",
            "output_formats", "integration_needs"
        ]
        
        for param in expected_params:
            total_fields += 1
            if param in state.design_parameters:
                filled_fields += 1
        
        completeness = filled_fields / total_fields if total_fields > 0 else 0.0
        state.confidence_score = completeness
        
        return completeness
    
    def _create_checkpoint(self, session_id: str):
        """Create a checkpoint of current state"""
        state = self.get_state(session_id)
        if not state:
            return
        
        checkpoint = deepcopy(state)
        checkpoints = self.state_checkpoints.get(session_id, [])
        checkpoints.append(checkpoint)
        
        # Maintain maximum checkpoint limit
        if len(checkpoints) > self.max_checkpoints:
            checkpoints.pop(0)
        
        self.state_checkpoints[session_id] = checkpoints
    
    def rollback_state(self, session_id: str, steps: int = 1) -> bool:
        """Rollback state to a previous checkpoint"""
        checkpoints = self.state_checkpoints.get(session_id, [])
        
        if len(checkpoints) < steps:
            logger.error(f"Not enough checkpoints to rollback {steps} steps")
            return False
        
        # Restore from checkpoint
        restored_state = checkpoints[-(steps + 1)]
        self.active_states[session_id] = deepcopy(restored_state)
        
        # Remove used checkpoints
        self.state_checkpoints[session_id] = checkpoints[:-(steps)]
        
        logger.info(f"Rolled back session {session_id} by {steps} steps")
        return True
    
    def export_state(self, session_id: str) -> Optional[Dict[str, Any]]:
        """Export state as dictionary for persistence"""
        state = self.get_state(session_id)
        if not state:
            return None
        
        return {
            "session_id": state.session_id,
            "created_at": state.created_at.isoformat(),
            "last_updated": state.last_updated.isoformat(),
            "current_phase": state.current_phase.value,
            "completed_phases": [p.value for p in state.completed_phases],
            "user_expertise_level": state.user_expertise_level,
            "user_preferences": state.user_preferences,
            "agent_specification": {
                "name": state.agent_name,
                "purpose": state.agent_purpose,
                "domain": state.domain_context,
                "personality": state.personality_traits,
                "ethics": state.ethical_rules,
                "modules": state.selected_modules,
                "knowledge": state.knowledge_sources,
                "parameters": state.design_parameters
            },
            "interaction_stats": {
                "total_interactions": state.total_interactions,
                "total_clarifications": state.total_clarifications,
                "confidence_score": state.confidence_score
            },
            "validation": state.validation_results
        }
    
    def import_state(self, state_data: Dict[str, Any]) -> bool:
        """Import state from dictionary"""
        try:
            session_id = state_data["session_id"]
            
            # Create new state
            state = ConversationState(
                session_id=session_id,
                created_at=datetime.fromisoformat(state_data["created_at"]),
                last_updated=datetime.fromisoformat(state_data["last_updated"]),
                current_phase=ConversationPhase(state_data["current_phase"]),
                completed_phases={ConversationPhase(p) for p in state_data["completed_phases"]},
                user_expertise_level=state_data["user_expertise_level"],
                user_preferences=state_data["user_preferences"]
            )
            
            # Import agent specification
            spec = state_data["agent_specification"]
            state.agent_name = spec.get("name")
            state.agent_purpose = spec.get("purpose")
            state.domain_context = spec.get("domain", {})
            state.personality_traits = spec.get("personality", {})
            state.ethical_rules = spec.get("ethics", [])
            state.selected_modules = spec.get("modules", [])
            state.knowledge_sources = spec.get("knowledge", [])
            state.design_parameters = spec.get("parameters", {})
            
            # Import stats
            stats = state_data.get("interaction_stats", {})
            state.total_interactions = stats.get("total_interactions", 0)
            state.total_clarifications = stats.get("total_clarifications", 0)
            state.confidence_score = stats.get("confidence_score", 0.0)
            
            # Import validation
            state.validation_results = state_data.get("validation", {})
            
            self.active_states[session_id] = state
            logger.info(f"Imported state for session {session_id}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to import state: {e}")
            return False
    
    def clear_session(self, session_id: str):
        """Clear a conversation session"""
        if session_id in self.active_states:
            del self.active_states[session_id]
        if session_id in self.state_checkpoints:
            del self.state_checkpoints[session_id]
        logger.info(f"Cleared session {session_id}")