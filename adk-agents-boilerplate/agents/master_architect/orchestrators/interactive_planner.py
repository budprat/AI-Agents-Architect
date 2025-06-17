"""Interactive Planning Orchestrator for Master Architect v2.0

This module manages dynamic, conversational planning sessions for creating
sophisticated AI agents. It coordinates sub-agents, maintains context, and
enables non-linear workflow navigation.
"""

import asyncio
import logging
from typing import Dict, Any, List, Optional, Set, Tuple
from datetime import datetime
from enum import Enum
from dataclasses import dataclass, field

from agents.master_architect.models import AgentDesignSpec, WorkflowStep
from agents.master_architect.sub_agents.sub_agent_registry import SubAgentRegistry
from agents.master_architect.analyzers.first_principles_analyzer import FirstPrinciplesAnalyzer
from agents.master_architect.parallel.async_coordinator import AsyncCoordinator
from agents.master_architect.preview.chat_preview import ChatPreview
from agents.master_architect.discovery.proactive_discovery import ProactiveDiscovery

logger = logging.getLogger(__name__)


class PlanningPhase(str, Enum):
    """Planning phases for the interactive orchestrator."""
    DISCOVERY = "discovery"
    REQUIREMENTS = "requirements"
    DESIGN = "design"
    PREVIEW = "preview"
    REFINEMENT = "refinement"
    VALIDATION = "validation"
    GENERATION = "generation"


class ComplexityLevel(str, Enum):
    """Detected complexity levels for agent requirements."""
    SIMPLE = "simple"
    MODERATE = "moderate"
    ADVANCED = "advanced"
    EXPERT = "expert"


@dataclass
class PlanningContext:
    """Shared context for the planning session."""
    session_id: str
    start_time: datetime
    current_phase: PlanningPhase
    complexity_level: ComplexityLevel
    
    # Core data
    initial_request: str
    design_spec: AgentDesignSpec
    conversation_history: List[Dict[str, str]] = field(default_factory=list)
    
    # Discovery data
    discovered_requirements: Dict[str, Any] = field(default_factory=dict)
    proactive_suggestions: List[str] = field(default_factory=list)
    user_preferences: Dict[str, Any] = field(default_factory=dict)
    
    # Sub-agent results
    sub_agent_insights: Dict[str, Any] = field(default_factory=dict)
    parallel_tasks: List[str] = field(default_factory=list)
    
    # Advanced features
    detected_features: Set[str] = field(default_factory=set)
    cultural_elements: List[str] = field(default_factory=list)
    special_modes: Dict[str, Any] = field(default_factory=dict)
    conversation_starters: Dict[str, List[str]] = field(default_factory=dict)
    
    # State tracking
    completed_phases: Set[PlanningPhase] = field(default_factory=set)
    pending_decisions: List[Dict[str, Any]] = field(default_factory=list)
    validation_results: Dict[str, Any] = field(default_factory=dict)


class InteractivePlanner:
    """
    Orchestrates the interactive planning process for creating sophisticated AI agents.
    Manages parallel sub-agent execution, maintains context, and enables dynamic workflow.
    """
    
    def __init__(self):
        self.registry = SubAgentRegistry()
        self.fp_analyzer = FirstPrinciplesAnalyzer()
        self.async_coordinator = AsyncCoordinator()
        self.chat_preview = ChatPreview()
        self.proactive_discovery = ProactiveDiscovery()
        
        # Planning contexts by session
        self.active_sessions: Dict[str, PlanningContext] = {}
        
        # Complexity markers for detection
        self.complexity_markers = {
            ComplexityLevel.SIMPLE: ["basic", "simple", "standard"],
            ComplexityLevel.MODERATE: ["custom", "specific", "tailored"],
            ComplexityLevel.ADVANCED: ["multiple roles", "special modes", "conversation starters"],
            ComplexityLevel.EXPERT: ["cultural", "philosophy", "multi-mode", "complex personality"]
        }
        
    async def start_session(self, 
                          goal: str, 
                          session_id: str,
                          preferences: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Start a new interactive planning session.
        
        Args:
            goal: The user's initial agent request
            session_id: Unique session identifier
            preferences: Optional user preferences
            
        Returns:
            Initial response with planning context
        """
        logger.info(f"Starting interactive planning session: {session_id}")
        
        # Create planning context
        context = PlanningContext(
            session_id=session_id,
            start_time=datetime.utcnow(),
            current_phase=PlanningPhase.DISCOVERY,
            complexity_level=self._detect_complexity(goal),
            initial_request=goal,
            design_spec=AgentDesignSpec(
                name="",
                display_name="",
                description="",
                domain="",
                purpose=""
            ),
            user_preferences=preferences or {}
        )
        
        # Store context
        self.active_sessions[session_id] = context
        
        # Record initial request
        context.conversation_history.append({
            "role": "user",
            "content": goal,
            "timestamp": datetime.utcnow().isoformat()
        })
        
        # Detect advanced features needed
        context.detected_features = self._detect_advanced_features(goal)
        
        # Start parallel discovery if complexity warrants it
        if context.complexity_level in [ComplexityLevel.ADVANCED, ComplexityLevel.EXPERT]:
            discovery_tasks = await self._create_discovery_tasks(context)
            context.parallel_tasks = [task["name"] for task in discovery_tasks]
            
            # Launch parallel discovery
            asyncio.create_task(self._run_parallel_discovery(context, discovery_tasks))
        
        # Generate initial response
        response = await self._generate_discovery_response(context)
        
        # Record response
        context.conversation_history.append({
            "role": "assistant",
            "content": response["message"],
            "timestamp": datetime.utcnow().isoformat()
        })
        
        return response
    
    async def handle_user_input(self, 
                               input: str, 
                               session_id: str) -> Dict[str, Any]:
        """
        Handle user input during the planning session.
        
        Args:
            input: User's input
            session_id: Session identifier
            
        Returns:
            Response with next steps or results
        """
        context = self.active_sessions.get(session_id)
        if not context:
            return {
                "error": "Session not found",
                "message": "Please start a new planning session"
            }
        
        # Record input
        context.conversation_history.append({
            "role": "user",
            "content": input,
            "timestamp": datetime.utcnow().isoformat()
        })
        
        # Detect intent
        intent = await self._detect_user_intent(input, context)
        
        # Route to appropriate handler
        if intent == "preview":
            response = await self._handle_preview_request(context)
        elif intent == "refine":
            response = await self._handle_refinement(input, context)
        elif intent == "jump":
            response = await self._handle_phase_jump(input, context)
        elif intent == "status":
            response = await self._generate_status_update(context)
        else:
            response = await self._handle_standard_input(input, context)
        
        # Check for proactive suggestions
        suggestions = await self.proactive_discovery.get_suggestions(context)
        if suggestions:
            response["suggestions"] = suggestions
            context.proactive_suggestions.extend(suggestions)
        
        # Record response
        context.conversation_history.append({
            "role": "assistant",
            "content": response.get("message", ""),
            "timestamp": datetime.utcnow().isoformat()
        })
        
        return response
    
    async def preview_agent(self, session_id: str) -> Dict[str, Any]:
        """
        Create and test a preview of the agent being designed.
        
        Args:
            session_id: Session identifier
            
        Returns:
            Preview interface and test results
        """
        context = self.active_sessions.get(session_id)
        if not context:
            return {"error": "Session not found"}
        
        # Generate preview agent
        preview_agent = await self.chat_preview.create_preview(
            context.design_spec,
            context.discovered_requirements,
            context.special_modes
        )
        
        # Create test interface
        test_interface = {
            "agent_id": preview_agent["id"],
            "test_url": preview_agent["test_url"],
            "sample_queries": self._generate_sample_queries(context),
            "current_config": preview_agent["config"],
            "refinement_options": self._get_refinement_options(context)
        }
        
        return {
            "preview": test_interface,
            "message": "Preview agent created! Test it with the sample queries or your own.",
            "phase": PlanningPhase.PREVIEW
        }
    
    async def capture_advanced_requirements(self, 
                                          session_id: str) -> Dict[str, Any]:
        """
        Capture sophisticated agent requirements using parallel discovery.
        
        Args:
            session_id: Session identifier
            
        Returns:
            Advanced requirements and discovered features
        """
        context = self.active_sessions.get(session_id)
        if not context:
            return {"error": "Session not found"}
        
        # Check if we need advanced capture
        if not self._needs_advanced_capture(context):
            return await self._handle_standard_requirements(context)
        
        # Create parallel tasks for advanced discovery
        tasks = [
            {"name": "identity_discovery", "agent": "identity_narrative_generator"},
            {"name": "mode_discovery", "agent": "mode_controller"},
            {"name": "cultural_discovery", "agent": "cultural_element_detector"},
            {"name": "starter_discovery", "agent": "conversation_starter_generator"},
            {"name": "example_discovery", "agent": "task_example_generator"}
        ]
        
        # Run parallel discovery
        results = await self.async_coordinator.execute_parallel(tasks, context)
        
        # Synthesize results
        advanced_requirements = {
            "identity": results.get("identity_discovery", {}).get("narrative", ""),
            "modes": results.get("mode_discovery", {}).get("modes", []),
            "cultural_elements": results.get("cultural_discovery", {}).get("elements", []),
            "conversation_starters": results.get("starter_discovery", {}).get("starters", {}),
            "task_examples": results.get("example_discovery", {}).get("examples", [])
        }
        
        # Store in context
        context.discovered_requirements.update(advanced_requirements)
        context.special_modes = advanced_requirements["modes"]
        context.cultural_elements = advanced_requirements["cultural_elements"]
        context.conversation_starters = advanced_requirements["conversation_starters"]
        
        return {
            "message": "Advanced requirements captured! Here's what I discovered...",
            "requirements": advanced_requirements,
            "next_steps": ["Review and refine", "Test preview", "Add more details"]
        }
    
    def detect_complexity_markers(self, input: str) -> bool:
        """
        Detect if the user needs an advanced agent based on input markers.
        
        Args:
            input: User input to analyze
            
        Returns:
            True if advanced features needed
        """
        input_lower = input.lower()
        
        # Check for advanced markers
        advanced_markers = [
            marker 
            for level in [ComplexityLevel.ADVANCED, ComplexityLevel.EXPERT]
            for marker in self.complexity_markers[level]
        ]
        
        return any(marker in input_lower for marker in advanced_markers)
    
    # Private helper methods
    
    def _detect_complexity(self, goal: str) -> ComplexityLevel:
        """Detect the complexity level of the agent request."""
        goal_lower = goal.lower()
        
        # Check each complexity level
        for level in reversed(list(ComplexityLevel)):
            if any(marker in goal_lower for marker in self.complexity_markers[level]):
                return level
        
        return ComplexityLevel.SIMPLE
    
    def _detect_advanced_features(self, goal: str) -> Set[str]:
        """Detect advanced features needed based on the goal."""
        features = set()
        goal_lower = goal.lower()
        
        feature_markers = {
            "multi_mode": ["modes", "switch", "different behaviors"],
            "conversation_starters": ["starters", "prompts", "examples"],
            "cultural_integration": ["culture", "philosophy", "identity"],
            "rich_personality": ["personality", "character", "persona"],
            "complex_instructions": ["detailed", "comprehensive", "rich"],
            "task_examples": ["examples", "demonstrations", "samples"]
        }
        
        for feature, markers in feature_markers.items():
            if any(marker in goal_lower for marker in markers):
                features.add(feature)
        
        return features
    
    async def _create_discovery_tasks(self, context: PlanningContext) -> List[Dict[str, Any]]:
        """Create tasks for parallel discovery based on context."""
        tasks = []
        
        # Always include these for advanced agents
        tasks.extend([
            {
                "name": "domain_analysis",
                "agent": "domain_analyzer_v2",
                "input": context.initial_request
            },
            {
                "name": "ethics_analysis", 
                "agent": "ethics_guardian",
                "input": context.initial_request
            },
            {
                "name": "module_discovery",
                "agent": "module_selector",
                "input": context.initial_request
            }
        ])
        
        # Add feature-specific tasks
        if "multi_mode" in context.detected_features:
            tasks.append({
                "name": "mode_analysis",
                "agent": "mode_controller",
                "input": "Analyze modes for: " + context.initial_request
            })
        
        if "cultural_integration" in context.detected_features:
            tasks.append({
                "name": "cultural_analysis",
                "agent": "cultural_analyzer",
                "input": "Extract cultural elements from: " + context.initial_request
            })
        
        return tasks
    
    async def _run_parallel_discovery(self, 
                                    context: PlanningContext, 
                                    tasks: List[Dict[str, Any]]):
        """Run discovery tasks in parallel and update context."""
        try:
            results = await self.async_coordinator.execute_parallel(tasks, context)
            
            # Update context with results
            context.sub_agent_insights.update(results)
            
            # Extract key insights
            if "domain_analysis" in results:
                context.discovered_requirements["domain"] = results["domain_analysis"]
            
            if "mode_analysis" in results:
                context.special_modes = results["mode_analysis"].get("modes", {})
            
            logger.info(f"Parallel discovery completed for session {context.session_id}")
            
        except Exception as e:
            logger.error(f"Error in parallel discovery: {str(e)}")
    
    async def _generate_discovery_response(self, context: PlanningContext) -> Dict[str, Any]:
        """Generate the initial discovery response."""
        complexity_messages = {
            ComplexityLevel.SIMPLE: "I'll help you create a straightforward agent.",
            ComplexityLevel.MODERATE: "I see you need a customized agent with specific features.",
            ComplexityLevel.ADVANCED: "You're looking for an advanced agent with sophisticated capabilities.",
            ComplexityLevel.EXPERT: "This is a complex, multi-faceted agent that requires careful design."
        }
        
        message = f"""🚀 **Master Architect v2.0 - Interactive Planning Mode**

{complexity_messages[context.complexity_level]}

Based on your request, I've detected:
- Complexity Level: {context.complexity_level.value.title()}
- Advanced Features: {', '.join(context.detected_features) if context.detected_features else 'Standard features'}
"""
        
        if context.parallel_tasks:
            message += f"\n- Parallel Discovery: {len(context.parallel_tasks)} sub-agents working simultaneously"
        
        message += """

Let's start by understanding your vision better:

1. **Primary Purpose**: What's the main job of your agent?
2. **Target Users**: Who will interact with this agent?
3. **Key Capabilities**: What are the top 3-5 things it must do well?

You can also:
- Type "preview" to see a working prototype anytime
- Type "status" to check our progress
- Type "jump to [phase]" to skip ahead

What would you like to tell me first?"""
        
        return {
            "message": message,
            "phase": PlanningPhase.DISCOVERY,
            "complexity": context.complexity_level.value,
            "features": list(context.detected_features)
        }
    
    async def _detect_user_intent(self, input: str, context: PlanningContext) -> str:
        """Detect the user's intent from their input."""
        input_lower = input.lower()
        
        if "preview" in input_lower or "test" in input_lower:
            return "preview"
        elif "refine" in input_lower or "change" in input_lower or "modify" in input_lower:
            return "refine"
        elif "jump to" in input_lower or "skip to" in input_lower:
            return "jump"
        elif "status" in input_lower or "progress" in input_lower:
            return "status"
        else:
            return "continue"
    
    async def _handle_preview_request(self, context: PlanningContext) -> Dict[str, Any]:
        """Handle request to preview the agent."""
        return await self.preview_agent(context.session_id)
    
    async def _handle_refinement(self, input: str, context: PlanningContext) -> Dict[str, Any]:
        """Handle refinement requests."""
        # Extract what to refine
        refinement_target = self._extract_refinement_target(input)
        
        message = f"Let's refine the {refinement_target}. What specific changes would you like?"
        
        return {
            "message": message,
            "refinement_target": refinement_target,
            "current_value": self._get_current_value(refinement_target, context),
            "suggestions": self._get_refinement_suggestions(refinement_target, context)
        }
    
    async def _handle_phase_jump(self, input: str, context: PlanningContext) -> Dict[str, Any]:
        """Handle jumping to a different phase."""
        target_phase = self._extract_target_phase(input)
        
        if target_phase:
            context.current_phase = target_phase
            message = f"Jumped to {target_phase.value} phase. Let's continue from here."
        else:
            message = "Which phase would you like to jump to? Available: discovery, requirements, design, preview, validation"
        
        return {
            "message": message,
            "phase": context.current_phase.value
        }
    
    async def _generate_status_update(self, context: PlanningContext) -> Dict[str, Any]:
        """Generate a status update for the current session."""
        completed = len(context.completed_phases)
        total = len(PlanningPhase)
        progress = (completed / total) * 100
        
        message = f"""📊 **Planning Progress: {progress:.0f}%**

**Current Phase**: {context.current_phase.value.title()}
**Completed Phases**: {', '.join(p.value for p in context.completed_phases) if context.completed_phases else 'None yet'}

**Discovered So Far**:
- Agent Type: {context.design_spec.domain or 'Not set'}
- Complexity: {context.complexity_level.value}
- Advanced Features: {len(context.detected_features)}
- Parallel Tasks: {len(context.parallel_tasks)} {'(completed)' if all(t in context.sub_agent_insights for t in context.parallel_tasks) else '(in progress)'}

**Next Steps**:
1. Complete current phase
2. Preview agent
3. Refine and test

Would you like to continue with the current phase or do something else?"""
        
        return {
            "message": message,
            "progress": progress,
            "phase": context.current_phase.value
        }
    
    async def _handle_standard_input(self, input: str, context: PlanningContext) -> Dict[str, Any]:
        """Handle standard input based on current phase."""
        # This would route to appropriate phase handlers
        # For now, return a placeholder
        return {
            "message": f"Processing your input for {context.current_phase.value} phase...",
            "phase": context.current_phase.value
        }
    
    def _needs_advanced_capture(self, context: PlanningContext) -> bool:
        """Check if advanced requirement capture is needed."""
        return (
            context.complexity_level in [ComplexityLevel.ADVANCED, ComplexityLevel.EXPERT] or
            len(context.detected_features) >= 3 or
            any(feature in context.detected_features for feature in [
                "multi_mode", "cultural_integration", "conversation_starters"
            ])
        )
    
    async def _handle_standard_requirements(self, context: PlanningContext) -> Dict[str, Any]:
        """Handle standard requirement capture."""
        return {
            "message": "Let's capture your requirements step by step...",
            "phase": PlanningPhase.REQUIREMENTS
        }
    
    def _generate_sample_queries(self, context: PlanningContext) -> List[str]:
        """Generate sample queries for testing the preview agent."""
        # Generate based on discovered capabilities
        samples = []
        
        if context.design_spec.core_tasks:
            for task in context.design_spec.core_tasks[:3]:
                samples.append(f"Can you {task}?")
        
        if context.conversation_starters:
            # Take first starter from each category
            for category, starters in list(context.conversation_starters.items())[:3]:
                if starters:
                    samples.append(starters[0])
        
        # Default samples if none generated
        if not samples:
            samples = [
                "What can you help me with?",
                "Show me an example of your capabilities",
                "How do you work?"
            ]
        
        return samples
    
    def _get_refinement_options(self, context: PlanningContext) -> List[str]:
        """Get available refinement options based on current state."""
        options = ["personality", "capabilities", "output format"]
        
        if context.special_modes:
            options.append("operational modes")
        
        if context.conversation_starters:
            options.append("conversation starters")
        
        if context.cultural_elements:
            options.append("cultural elements")
        
        return options
    
    def _extract_refinement_target(self, input: str) -> str:
        """Extract what the user wants to refine."""
        # Simple extraction logic - would be more sophisticated in production
        targets = ["personality", "capabilities", "modes", "starters", "examples", "tone"]
        
        input_lower = input.lower()
        for target in targets:
            if target in input_lower:
                return target
        
        return "general configuration"
    
    def _get_current_value(self, target: str, context: PlanningContext) -> Any:
        """Get current value for a refinement target."""
        target_map = {
            "personality": context.design_spec.emotional_tone,
            "capabilities": context.design_spec.core_tasks,
            "modes": context.special_modes,
            "starters": context.conversation_starters
        }
        
        return target_map.get(target, "Not set")
    
    def _get_refinement_suggestions(self, target: str, context: PlanningContext) -> List[str]:
        """Get suggestions for refining a specific target."""
        suggestions_map = {
            "personality": ["Add cultural elements", "Define anti-patterns", "Specify tone variations"],
            "capabilities": ["Add advanced features", "Define edge cases", "Specify limitations"],
            "modes": ["Add new mode", "Define mode triggers", "Set mode behaviors"],
            "starters": ["Add category", "Generate more examples", "Define complexity levels"]
        }
        
        return suggestions_map.get(target, ["Provide more details", "Add examples", "Clarify requirements"])
    
    def _extract_target_phase(self, input: str) -> Optional[PlanningPhase]:
        """Extract target phase from jump request."""
        input_lower = input.lower()
        
        for phase in PlanningPhase:
            if phase.value in input_lower:
                return phase
        
        return None