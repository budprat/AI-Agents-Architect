"""Pipeline Orchestrator for Master Architect v2.0

Manages the structured multi-step pipeline for agent building, ensuring
proper flow control and phase transitions.
"""

import logging
from typing import Dict, Any, List, Optional, Callable
from enum import Enum
from dataclasses import dataclass, field
from datetime import datetime
import asyncio

from .state_engine import ConversationPhase, ConversationalStateEngine
from .clarification_engine import ClarificationEngine
from .reasoning_loops import ReasoningLoops

logger = logging.getLogger(__name__)


class PipelineStatus(str, Enum):
    """Status of the pipeline execution"""
    NOT_STARTED = "not_started"
    IN_PROGRESS = "in_progress"
    PAUSED = "paused"
    BLOCKED = "blocked"
    COMPLETED = "completed"
    FAILED = "failed"


@dataclass
class PipelineStage:
    """Represents a stage in the pipeline"""
    phase: ConversationPhase
    name: str
    description: str
    required: bool = True
    dependencies: List[ConversationPhase] = field(default_factory=list)
    validation_func: Optional[Callable] = None
    completion_criteria: Dict[str, Any] = field(default_factory=dict)
    
    
@dataclass
class PipelineProgress:
    """Tracks pipeline execution progress"""
    current_stage: ConversationPhase
    completed_stages: List[ConversationPhase]
    stage_progress: Dict[ConversationPhase, float]  # 0.0 to 1.0
    overall_progress: float
    blocked_reasons: List[str]
    start_time: datetime
    last_update: datetime
    estimated_completion: Optional[datetime] = None


class PipelineOrchestrator:
    """Orchestrates the agent building pipeline"""
    
    def __init__(self,
                 state_engine: ConversationalStateEngine,
                 clarification_engine: ClarificationEngine,
                 reasoning_loops: ReasoningLoops):
        self.state_engine = state_engine
        self.clarification_engine = clarification_engine
        self.reasoning_loops = reasoning_loops
        
        # Define pipeline stages
        self.stages = self._define_pipeline_stages()
        self.stage_map = {stage.phase: stage for stage in self.stages}
        
        # Pipeline tracking
        self.active_pipelines: Dict[str, PipelineProgress] = {}
        
        logger.info("PipelineOrchestrator initialized with %d stages", len(self.stages))
    
    def _define_pipeline_stages(self) -> List[PipelineStage]:
        """Define the complete pipeline stages"""
        return [
            PipelineStage(
                phase=ConversationPhase.INITIATION,
                name="Project Initiation",
                description="Capture initial agent concept and requirements",
                completion_criteria={
                    "has_initial_concept": True,
                    "user_profile_captured": True
                }
            ),
            PipelineStage(
                phase=ConversationPhase.DOMAIN_DISCOVERY,
                name="Domain Setup",
                description="Define the agent's domain and primary purpose",
                dependencies=[ConversationPhase.INITIATION],
                completion_criteria={
                    "agent_purpose": True,
                    "domain_context": True,
                    "target_market": True
                }
            ),
            PipelineStage(
                phase=ConversationPhase.CAPABILITY_GATHERING,
                name="Capability Discovery",
                description="Identify required capabilities and features",
                dependencies=[ConversationPhase.DOMAIN_DISCOVERY],
                completion_criteria={
                    "core_capabilities": True,
                    "target_users": True,
                    "use_cases": True
                }
            ),
            PipelineStage(
                phase=ConversationPhase.PERSONALITY_DESIGN,
                name="Personality & Tone Design",
                description="Design agent personality and interaction style",
                dependencies=[ConversationPhase.DOMAIN_DISCOVERY],
                required=False,  # Optional for technical agents
                completion_criteria={
                    "personality_traits": True,
                    "interaction_style": True,
                    "communication_rules": True
                }
            ),
            PipelineStage(
                phase=ConversationPhase.KNOWLEDGE_CONFIGURATION,
                name="Knowledge Configuration",
                description="Configure knowledge sources and expertise",
                dependencies=[ConversationPhase.CAPABILITY_GATHERING],
                completion_criteria={
                    "knowledge_domains": True,
                    "data_sources": False  # Optional
                }
            ),
            PipelineStage(
                phase=ConversationPhase.ETHICS_SETUP,
                name="Ethics & Safety Setup",
                description="Define ethical constraints and safety rules",
                dependencies=[ConversationPhase.DOMAIN_DISCOVERY],
                completion_criteria={
                    "ethical_constraints": True,
                    "safety_rules": True,
                    "compliance_requirements": False
                }
            ),
            PipelineStage(
                phase=ConversationPhase.MODULE_SELECTION,
                name="Module Selection",
                description="Select and configure required modules",
                dependencies=[ConversationPhase.CAPABILITY_GATHERING],
                completion_criteria={
                    "required_modules": True,
                    "module_configuration": True
                }
            ),
            PipelineStage(
                phase=ConversationPhase.OUTPUT_DESIGN,
                name="Output Format Design",
                description="Design output formats and integration points",
                dependencies=[ConversationPhase.CAPABILITY_GATHERING],
                completion_criteria={
                    "output_formats": True,
                    "integration_needs": False,
                    "deployment_target": True
                }
            ),
            PipelineStage(
                phase=ConversationPhase.SIMULATION_TESTING,
                name="Simulation & Validation",
                description="Test agent behavior through simulation",
                dependencies=[
                    ConversationPhase.MODULE_SELECTION,
                    ConversationPhase.OUTPUT_DESIGN
                ],
                completion_criteria={
                    "simulation_scenarios": True,
                    "validation_passed": True
                }
            ),
            PipelineStage(
                phase=ConversationPhase.DEPLOYMENT_PREPARATION,
                name="Deployment Package",
                description="Generate deployment-ready agent package",
                dependencies=[ConversationPhase.SIMULATION_TESTING],
                completion_criteria={
                    "code_generated": True,
                    "configuration_complete": True,
                    "documentation_ready": True
                }
            )
        ]
    
    async def start_pipeline(self, session_id: str) -> Dict[str, Any]:
        """Start a new pipeline for a session"""
        state = self.state_engine.get_state(session_id)
        if not state:
            return {"error": "Session not found"}
        
        # Initialize pipeline progress
        progress = PipelineProgress(
            current_stage=ConversationPhase.INITIATION,
            completed_stages=[],
            stage_progress={phase: 0.0 for phase in ConversationPhase},
            overall_progress=0.0,
            blocked_reasons=[],
            start_time=datetime.utcnow(),
            last_update=datetime.utcnow()
        )
        
        self.active_pipelines[session_id] = progress
        
        # Update state to initiation phase
        self.state_engine.update_state(session_id, {
            "current_phase": ConversationPhase.INITIATION
        })
        
        logger.info(f"Started pipeline for session {session_id}")
        
        return {
            "status": "started",
            "current_stage": progress.current_stage.value,
            "next_actions": await self._get_stage_actions(state, progress.current_stage)
        }
    
    async def advance_pipeline(self, session_id: str) -> Dict[str, Any]:
        """Advance to the next pipeline stage"""
        state = self.state_engine.get_state(session_id)
        progress = self.active_pipelines.get(session_id)
        
        if not state or not progress:
            return {"error": "Pipeline not found"}
        
        # Validate current stage completion
        validation = await self.reasoning_loops.validate_phase_completion(session_id)
        
        if not validation["can_advance"]:
            return {
                "status": "blocked",
                "current_stage": progress.current_stage.value,
                "errors": validation["errors"],
                "warnings": validation["warnings"]
            }
        
        # Mark current stage as completed
        progress.completed_stages.append(progress.current_stage)
        progress.stage_progress[progress.current_stage] = 1.0
        
        # Find next stage
        next_stage = await self._determine_next_stage(progress, state)
        
        if not next_stage:
            # Pipeline completed
            progress.current_stage = ConversationPhase.COMPLETED
            progress.overall_progress = 1.0
            
            return {
                "status": "completed",
                "message": "Agent building pipeline completed successfully",
                "total_stages": len(progress.completed_stages),
                "duration": (datetime.utcnow() - progress.start_time).total_seconds()
            }
        
        # Advance to next stage
        progress.current_stage = next_stage
        progress.last_update = datetime.utcnow()
        
        # Update state
        self.state_engine.advance_phase(session_id)
        
        # Calculate overall progress
        progress.overall_progress = len(progress.completed_stages) / len(self.stages)
        
        logger.info(f"Advanced pipeline {session_id} to {next_stage.value}")
        
        return {
            "status": "advanced",
            "previous_stage": progress.completed_stages[-1].value,
            "current_stage": next_stage.value,
            "overall_progress": progress.overall_progress,
            "next_actions": await self._get_stage_actions(state, next_stage)
        }
    
    async def get_pipeline_status(self, session_id: str) -> Dict[str, Any]:
        """Get current pipeline status and progress"""
        progress = self.active_pipelines.get(session_id)
        state = self.state_engine.get_state(session_id)
        
        if not progress or not state:
            return {"error": "Pipeline not found"}
        
        # Calculate stage-specific progress
        current_stage_progress = await self._calculate_stage_progress(state, progress.current_stage)
        progress.stage_progress[progress.current_stage] = current_stage_progress
        
        # Get blocking reasons if any
        blocking_reasons = await self._check_blocking_conditions(state, progress)
        
        status = PipelineStatus.IN_PROGRESS
        if blocking_reasons:
            status = PipelineStatus.BLOCKED
        elif progress.current_stage == ConversationPhase.COMPLETED:
            status = PipelineStatus.COMPLETED
        
        return {
            "status": status.value,
            "current_stage": {
                "phase": progress.current_stage.value,
                "name": self.stage_map[progress.current_stage].name,
                "description": self.stage_map[progress.current_stage].description,
                "progress": current_stage_progress
            },
            "completed_stages": [s.value for s in progress.completed_stages],
            "overall_progress": progress.overall_progress,
            "blocking_reasons": blocking_reasons,
            "next_stages": await self._get_available_next_stages(progress, state),
            "time_elapsed": (datetime.utcnow() - progress.start_time).total_seconds(),
            "estimated_completion": self._estimate_completion_time(progress)
        }
    
    async def jump_to_stage(self, session_id: str, target_phase: ConversationPhase) -> Dict[str, Any]:
        """Jump to a specific stage (if dependencies are met)"""
        state = self.state_engine.get_state(session_id)
        progress = self.active_pipelines.get(session_id)
        
        if not state or not progress:
            return {"error": "Pipeline not found"}
        
        target_stage = self.stage_map.get(target_phase)
        if not target_stage:
            return {"error": f"Invalid stage: {target_phase}"}
        
        # Check dependencies
        unmet_dependencies = []
        for dep in target_stage.dependencies:
            if dep not in progress.completed_stages:
                unmet_dependencies.append(dep.value)
        
        if unmet_dependencies:
            return {
                "error": "Dependencies not met",
                "unmet_dependencies": unmet_dependencies
            }
        
        # Update progress
        progress.current_stage = target_phase
        progress.last_update = datetime.utcnow()
        
        # Update state
        self.state_engine.update_state(session_id, {
            "current_phase": target_phase
        })
        
        return {
            "status": "jumped",
            "new_stage": target_phase.value,
            "stage_name": target_stage.name
        }
    
    async def get_stage_guidance(self, session_id: str) -> Dict[str, Any]:
        """Get detailed guidance for current stage"""
        progress = self.active_pipelines.get(session_id)
        state = self.state_engine.get_state(session_id)
        
        if not progress or not state:
            return {"error": "Pipeline not found"}
        
        stage = self.stage_map[progress.current_stage]
        
        # Get stage-specific guidance
        guidance = {
            "stage": stage.name,
            "description": stage.description,
            "required": stage.required,
            "objectives": self._get_stage_objectives(stage.phase),
            "questions": await self._get_stage_questions(state, stage.phase),
            "examples": self._get_stage_examples(stage.phase),
            "tips": self._get_stage_tips(stage.phase),
            "common_mistakes": self._get_common_mistakes(stage.phase)
        }
        
        # Add progress indicators
        guidance["progress"] = {
            "completed": await self._get_completed_items(state, stage.phase),
            "remaining": await self._get_remaining_items(state, stage.phase),
            "percentage": progress.stage_progress.get(stage.phase, 0.0)
        }
        
        return guidance
    
    # Private helper methods
    
    async def _determine_next_stage(self, 
                                  progress: PipelineProgress,
                                  state: Any) -> Optional[ConversationPhase]:
        """Determine the next stage based on dependencies and requirements"""
        current_index = next(
            i for i, stage in enumerate(self.stages)
            if stage.phase == progress.current_stage
        )
        
        # Look for next uncompleted stage
        for i in range(current_index + 1, len(self.stages)):
            stage = self.stages[i]
            
            # Skip if already completed
            if stage.phase in progress.completed_stages:
                continue
            
            # Check if dependencies are met
            deps_met = all(dep in progress.completed_stages for dep in stage.dependencies)
            
            if deps_met:
                # Check if stage is required
                if stage.required:
                    return stage.phase
                    
                # For optional stages, check if relevant
                if await self._is_stage_relevant(state, stage):
                    return stage.phase
        
        return None
    
    async def _is_stage_relevant(self, state: Any, stage: PipelineStage) -> bool:
        """Check if an optional stage is relevant for the current agent"""
        if stage.phase == ConversationPhase.PERSONALITY_DESIGN:
            # Relevant for conversational agents
            domain = state.domain_context.get("primary_domain", "")
            conversational_domains = ["assistant", "coach", "tutor", "support", "companion"]
            return any(d in domain.lower() for d in conversational_domains)
            
        return True  # Default to including optional stages
    
    async def _calculate_stage_progress(self, state: Any, phase: ConversationPhase) -> float:
        """Calculate progress for a specific stage"""
        stage = self.stage_map[phase]
        
        if not stage.completion_criteria:
            return 0.5  # Default progress if no criteria
        
        met_criteria = 0
        total_criteria = 0
        
        for criterion, required in stage.completion_criteria.items():
            total_criteria += 1
            
            if criterion == "agent_purpose" and state.agent_purpose:
                met_criteria += 1
            elif criterion == "domain_context" and state.domain_context:
                met_criteria += 1
            elif criterion == "core_capabilities" and state.design_parameters.get("capabilities"):
                met_criteria += 1
            elif criterion == "personality_traits" and state.personality_traits:
                met_criteria += 1
            elif criterion == "ethical_constraints" and state.ethical_rules:
                met_criteria += 1
            elif criterion == "required_modules" and state.selected_modules:
                met_criteria += 1
            elif criterion in state.design_parameters and state.design_parameters[criterion]:
                met_criteria += 1
            elif criterion in state.validation_results and state.validation_results[criterion]:
                met_criteria += 1
        
        return met_criteria / total_criteria if total_criteria > 0 else 0.0
    
    async def _check_blocking_conditions(self, state: Any, progress: PipelineProgress) -> List[str]:
        """Check for conditions blocking pipeline progress"""
        blocking_reasons = []
        
        # Check missing requirements
        missing = self.state_engine.get_missing_requirements(state.session_id)
        if missing:
            blocking_reasons.extend([f"Missing: {req}" for req in missing])
        
        # Check validation errors
        if state.validation_results:
            for field, result in state.validation_results.items():
                if not result.get("valid") and result.get("severity") == "error":
                    blocking_reasons.append(f"Validation error: {field}")
        
        return blocking_reasons
    
    async def _get_available_next_stages(self, 
                                       progress: PipelineProgress,
                                       state: Any) -> List[Dict[str, str]]:
        """Get list of available next stages"""
        available = []
        
        for stage in self.stages:
            # Skip completed stages
            if stage.phase in progress.completed_stages or stage.phase == progress.current_stage:
                continue
            
            # Check dependencies
            deps_met = all(dep in progress.completed_stages for dep in stage.dependencies)
            
            if deps_met:
                available.append({
                    "phase": stage.phase.value,
                    "name": stage.name,
                    "required": stage.required
                })
        
        return available
    
    async def _get_stage_actions(self, state: Any, phase: ConversationPhase) -> List[Dict[str, Any]]:
        """Get recommended actions for a stage"""
        stage = self.stage_map[phase]
        actions = []
        
        # Get stage-specific actions
        if phase == ConversationPhase.INITIATION:
            actions.append({
                "action": "describe_agent",
                "prompt": "Describe your agent idea in a few sentences",
                "required": True
            })
            
        elif phase == ConversationPhase.DOMAIN_DISCOVERY:
            actions.extend([
                {
                    "action": "specify_domain",
                    "prompt": "What industry or field will your agent work in?",
                    "required": True
                },
                {
                    "action": "define_purpose",
                    "prompt": "What is the main purpose of your agent?",
                    "required": True
                }
            ])
            
        elif phase == ConversationPhase.CAPABILITY_GATHERING:
            actions.extend([
                {
                    "action": "list_capabilities",
                    "prompt": "What specific tasks should your agent perform?",
                    "required": True
                },
                {
                    "action": "identify_users",
                    "prompt": "Who will be using this agent?",
                    "required": True
                }
            ])
        
        return actions
    
    def _estimate_completion_time(self, progress: PipelineProgress) -> Optional[datetime]:
        """Estimate pipeline completion time"""
        if progress.overall_progress == 0:
            return None
        
        elapsed = (datetime.utcnow() - progress.start_time).total_seconds()
        rate = progress.overall_progress / elapsed  # Progress per second
        
        if rate > 0:
            remaining_progress = 1.0 - progress.overall_progress
            remaining_seconds = remaining_progress / rate
            
            from datetime import timedelta
            return datetime.utcnow() + timedelta(seconds=remaining_seconds)
        
        return None
    
    def _get_stage_objectives(self, phase: ConversationPhase) -> List[str]:
        """Get objectives for a stage"""
        objectives = {
            ConversationPhase.DOMAIN_DISCOVERY: [
                "Define the agent's primary domain",
                "Clarify the main purpose",
                "Identify target market"
            ],
            ConversationPhase.CAPABILITY_GATHERING: [
                "List all required capabilities",
                "Define target users",
                "Outline key use cases"
            ],
            ConversationPhase.PERSONALITY_DESIGN: [
                "Design conversation style",
                "Define personality traits",
                "Set interaction rules"
            ]
        }
        
        return objectives.get(phase, [])
    
    async def _get_stage_questions(self, state: Any, phase: ConversationPhase) -> List[str]:
        """Get guiding questions for a stage"""
        questions = {
            ConversationPhase.DOMAIN_DISCOVERY: [
                "What problem does your agent solve?",
                "Who are your target users?",
                "What makes your agent unique?"
            ],
            ConversationPhase.CAPABILITY_GATHERING: [
                "What are the must-have features?",
                "What tasks will users perform most often?",
                "What integrations are needed?"
            ]
        }
        
        return questions.get(phase, [])
    
    def _get_stage_examples(self, phase: ConversationPhase) -> List[Dict[str, str]]:
        """Get examples for a stage"""
        examples = {
            ConversationPhase.DOMAIN_DISCOVERY: [
                {
                    "domain": "Customer Support",
                    "purpose": "Automate tier-1 support tickets and FAQs"
                },
                {
                    "domain": "Sales Assistant",
                    "purpose": "Qualify leads and schedule demos"
                }
            ]
        }
        
        return examples.get(phase, [])
    
    def _get_stage_tips(self, phase: ConversationPhase) -> List[str]:
        """Get tips for completing a stage"""
        tips = {
            ConversationPhase.DOMAIN_DISCOVERY: [
                "Be specific about your domain",
                "Focus on a clear problem to solve",
                "Think about your competitive advantage"
            ],
            ConversationPhase.CAPABILITY_GATHERING: [
                "Start with core features",
                "Consider user workflows",
                "Plan for future expansion"
            ]
        }
        
        return tips.get(phase, [])
    
    def _get_common_mistakes(self, phase: ConversationPhase) -> List[str]:
        """Get common mistakes for a stage"""
        mistakes = {
            ConversationPhase.DOMAIN_DISCOVERY: [
                "Being too broad or generic",
                "Not defining clear boundaries",
                "Ignoring competition"
            ],
            ConversationPhase.CAPABILITY_GATHERING: [
                "Adding too many features",
                "Not prioritizing capabilities",
                "Forgetting about user experience"
            ]
        }
        
        return mistakes.get(phase, [])
    
    async def _get_completed_items(self, state: Any, phase: ConversationPhase) -> List[str]:
        """Get completed items for a stage"""
        completed = []
        
        if phase == ConversationPhase.DOMAIN_DISCOVERY:
            if state.agent_purpose:
                completed.append("Agent purpose defined")
            if state.domain_context:
                completed.append("Domain context established")
                
        elif phase == ConversationPhase.CAPABILITY_GATHERING:
            caps = state.design_parameters.get("capabilities", [])
            if caps:
                completed.append(f"{len(caps)} capabilities defined")
            if state.design_parameters.get("target_users"):
                completed.append("Target users identified")
        
        return completed
    
    async def _get_remaining_items(self, state: Any, phase: ConversationPhase) -> List[str]:
        """Get remaining items for a stage"""
        stage = self.stage_map[phase]
        remaining = []
        
        for criterion, required in stage.completion_criteria.items():
            if required:
                # Check if criterion is met
                met = False
                
                if criterion == "agent_purpose" and state.agent_purpose:
                    met = True
                elif criterion in state.design_parameters and state.design_parameters[criterion]:
                    met = True
                elif hasattr(state, criterion) and getattr(state, criterion):
                    met = True
                
                if not met:
                    remaining.append(f"Define {criterion.replace('_', ' ')}")
        
        return remaining