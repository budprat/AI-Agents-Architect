"""Enhanced First Principles StateGraph Workflow v2.0

Major enhancements:
- Dynamic question generation based on context
- Multi-phase discovery with backtracking
- Confidence scoring for recommendations
- Visual progress tracking
- Adaptive depth based on user expertise
- Identity and cultural requirement capture
- Advanced behavior discovery
"""

import asyncio
from typing import Dict, Any, Optional, List, TypedDict, Tuple
from datetime import datetime
from langgraph.graph import StateGraph, END
from langgraph.types import Command
from agents.master_architect.models import AgentDesignSpec
from agents.master_architect.analyzers.first_principles_analyzer import FirstPrinciplesAnalyzer, UseCaseAnalysis
from agents.master_architect.sub_agents.domain_discovery_agent import DomainDiscoveryAgent
from agents.master_architect.architects.pipeline_architect import PipelineArchitect
from agents.master_architect.sub_agents.ethics_guardian import EthicsGuardianAgent
from agents.master_architect.sub_agents.module_selector import ModuleSelectorAgent
from agents.master_architect.visualization.diagram_generator import DiagramGenerator
from agents.master_architect.validators.simulation_validator_v2 import SimulationValidatorV2
import logging

logger = logging.getLogger(__name__)


class DiscoveryPhase(TypedDict):
    """Discovery phase tracking"""
    phase_name: str
    questions_asked: List[str]
    responses: Dict[str, str]
    confidence: float
    completed: bool
    insights: List[str]


class FirstPrinciplesStateV2(TypedDict):
    """Enhanced state with v2.0 features"""
    # Core workflow
    messages: List[Dict[str, str]]
    current_phase: str
    design_spec: Optional[AgentDesignSpec]
    design_decisions: List[Dict[str, Any]]
    user_approvals: Dict[str, bool]
    validation_errors: List[str]
    workflow_complete: bool
    
    # First principles additions
    use_case_analysis: Optional[UseCaseAnalysis]
    domain_discoveries: Optional[Dict[str, Any]]
    logical_pipeline: Optional[Dict[str, Any]]
    discovery_questions: Dict[str, List[Dict[str, str]]]
    user_responses: Dict[str, str]
    analysis_depth: str  # "quick", "standard", "deep"
    
    # V2.0 enhancements
    discovery_phases: Dict[str, DiscoveryPhase]
    context_confidence: Dict[str, float]
    user_expertise_level: str  # "beginner", "intermediate", "expert"
    visual_progress: Dict[str, Any]
    backtrack_points: List[str]
    cultural_requirements: Dict[str, Any]
    identity_requirements: Dict[str, Any]
    behavior_patterns: List[Dict[str, Any]]
    recommendation_confidence: Dict[str, float]
    adaptive_questions: List[Dict[str, Any]]
    exploration_history: List[Dict[str, Any]]


class FirstPrinciplesWorkflowV2:
    """
    Enhanced workflow v2.0 with dynamic discovery, confidence scoring,
    and advanced requirement capture.
    """
    
    def __init__(self, architect):
        self.architect = architect
        self.fp_analyzer = FirstPrinciplesAnalyzer()
        self.domain_discoverer = DomainDiscoveryAgent()
        self.pipeline_architect = PipelineArchitect()
        self.ethics_guardian = EthicsGuardianAgent()
        self.module_selector = ModuleSelectorAgent()
        self.diagram_generator = DiagramGenerator()
        self.validator = SimulationValidatorV2()
        
        # V2.0 discovery phases
        self.discovery_phases = [
            "problem_understanding",
            "user_context",
            "success_criteria", 
            "constraints_exploration",
            "identity_discovery",
            "behavior_patterns",
            "cultural_elements",
            "technical_requirements"
        ]
        
        # Build workflow
        self.workflow = StateGraph(FirstPrinciplesStateV2)
        self._build_workflow()
        
        # Compile
        self.graph = self.workflow.compile()
    
    def _build_workflow(self):
        """Build the enhanced first-principles workflow graph"""
        
        # Phase 1: Enhanced Deep Understanding
        self.workflow.add_node("initiation", self.initiation)
        self.workflow.add_node("expertise_assessment", self.expertise_assessment)
        self.workflow.add_node("adaptive_discovery", self.adaptive_discovery)
        self.workflow.add_node("confidence_check", self.confidence_check)
        self.workflow.add_node("discovery_synthesis", self.discovery_synthesis)
        
        # Phase 2: Enhanced Domain Discovery
        self.workflow.add_node("domain_discovery", self.domain_discovery)
        self.workflow.add_node("cultural_discovery", self.cultural_discovery)
        self.workflow.add_node("identity_construction", self.identity_construction)
        
        # Phase 3: Enhanced Pipeline Construction
        self.workflow.add_node("pipeline_construction", self.pipeline_construction)
        self.workflow.add_node("behavior_mapping", self.behavior_mapping)
        self.workflow.add_node("mode_design", self.mode_design)
        
        # Phase 4-8: Enhanced existing phases
        self.workflow.add_node("ethics_configuration", self.ethics_configuration)
        self.workflow.add_node("module_derivation", self.module_derivation)
        self.workflow.add_node("output_design", self.output_design)
        self.workflow.add_node("validation_testing", self.validation_testing)
        self.workflow.add_node("deployment_prep", self.deployment_prep)
        
        # Control nodes
        self.workflow.add_node("progress_visualization", self.progress_visualization)
        self.workflow.add_node("backtrack_decision", self.backtrack_decision)
        self.workflow.add_node("recommendation_synthesis", self.recommendation_synthesis)
        
        # Entry point
        self.workflow.set_entry_point("initiation")
        
        # Enhanced discovery flow
        self.workflow.add_edge("initiation", "expertise_assessment")
        self.workflow.add_edge("expertise_assessment", "adaptive_discovery")
        
        # Conditional routing for adaptive discovery
        self.workflow.add_conditional_edges(
            "adaptive_discovery",
            self._route_from_discovery,
            {
                "continue": "confidence_check",
                "backtrack": "backtrack_decision",
                "visualize": "progress_visualization"
            }
        )
        
        self.workflow.add_edge("confidence_check", "discovery_synthesis")
        self.workflow.add_edge("discovery_synthesis", "domain_discovery")
        
        # Enhanced domain flow
        self.workflow.add_edge("domain_discovery", "cultural_discovery")
        self.workflow.add_edge("cultural_discovery", "identity_construction")
        self.workflow.add_edge("identity_construction", "pipeline_construction")
        
        # Enhanced pipeline flow
        self.workflow.add_edge("pipeline_construction", "behavior_mapping")
        self.workflow.add_edge("behavior_mapping", "mode_design")
        self.workflow.add_edge("mode_design", "recommendation_synthesis")
        
        # Continue through remaining phases
        self.workflow.add_conditional_edges(
            "recommendation_synthesis",
            self._route_from_synthesis,
            {
                "ethics": "ethics_configuration",
                "modules": "module_derivation",
                "output": "output_design",
                "validate": "validation_testing",
                "deploy": "deployment_prep",
                "backtrack": "backtrack_decision"
            }
        )
        
        # Backtrack handling
        self.workflow.add_conditional_edges(
            "backtrack_decision",
            self._route_backtrack,
            {
                "adaptive_discovery": "adaptive_discovery",
                "domain_discovery": "domain_discovery",
                "pipeline_construction": "pipeline_construction"
            }
        )
        
        # Progress visualization can return to current phase
        self.workflow.add_conditional_edges(
            "progress_visualization",
            self._route_from_visualization,
            {
                "adaptive_discovery": "adaptive_discovery",
                "confidence_check": "confidence_check",
                "recommendation_synthesis": "recommendation_synthesis"
            }
        )
        
        # Final phases
        self.workflow.add_edge("ethics_configuration", "recommendation_synthesis")
        self.workflow.add_edge("module_derivation", "recommendation_synthesis")
        self.workflow.add_edge("output_design", "recommendation_synthesis")
        self.workflow.add_edge("validation_testing", "recommendation_synthesis")
        self.workflow.add_edge("deployment_prep", END)
    
    async def initiation(self, state: FirstPrinciplesStateV2) -> Command:
        """Enhanced initiation with v2.0 features"""
        
        greeting = """🏗️ **Master Architect V2.0 - Enhanced First Principles Mode**

I'll help you build an AI agent by understanding your needs at the deepest level.

**What's New**:
• 🧠 Adaptive questioning based on your expertise
• 📊 Visual progress tracking
• 🔄 Ability to refine decisions at any point
• 🎯 Confidence scoring for all recommendations
• 🌍 Cultural and identity discovery
• 🎭 Advanced behavior pattern mapping

Let's start by understanding what you're trying to achieve. Please describe your goal or problem.
"""
        
        return Command(
            goto="expertise_assessment",
            update={
                "messages": [{"role": "assistant", "content": greeting}],
                "current_phase": "initiation",
                "discovery_phases": {},
                "context_confidence": {},
                "visual_progress": {"phases_completed": 0, "total_phases": len(self.discovery_phases)},
                "backtrack_points": [],
                "cultural_requirements": {},
                "identity_requirements": {},
                "behavior_patterns": [],
                "recommendation_confidence": {},
                "adaptive_questions": [],
                "exploration_history": []
            }
        )
    
    async def expertise_assessment(self, state: FirstPrinciplesStateV2) -> Command:
        """Assess user expertise to adapt questioning depth"""
        
        # Analyze initial input for expertise indicators
        initial_input = state.get("messages", [{}])[-1].get("content", "") if state.get("messages") else ""
        
        expertise_indicators = {
            "expert": ["API", "SDK", "microservice", "architecture", "pipeline", "RAG", "vector", "LLM"],
            "intermediate": ["integrate", "automate", "workflow", "process", "system", "database"],
            "beginner": ["help", "simple", "basic", "start", "new to", "first time"]
        }
        
        # Detect expertise level
        expertise_level = "intermediate"  # default
        
        for level, indicators in expertise_indicators.items():
            if any(indicator.lower() in initial_input.lower() for indicator in indicators):
                expertise_level = level
                break
        
        # Determine initial depth
        depth_map = {
            "beginner": "quick",
            "intermediate": "standard",
            "expert": "deep"
        }
        
        assessment_prompt = f"""📊 **Expertise Assessment Complete**

Based on your input, I've set the initial discovery approach to match your apparent expertise level.

**Detected Level**: {expertise_level.title()}
**Initial Depth**: {depth_map[expertise_level].title()}

This means I'll:
{"• Ask more foundational questions to build understanding" if expertise_level == "beginner" else ""}
{"• Balance technical depth with clarity" if expertise_level == "intermediate" else ""}
{"• Dive deep into technical nuances and optimizations" if expertise_level == "expert" else ""}

You can always ask me to go deeper or simpler as we proceed.

Now, let's begin our adaptive discovery process...
"""
        
        return Command(
            goto="adaptive_discovery",
            update={
                "user_expertise_level": expertise_level,
                "analysis_depth": depth_map[expertise_level],
                "messages": state["messages"] + [{"role": "assistant", "content": assessment_prompt}]
            }
        )
    
    async def adaptive_discovery(self, state: FirstPrinciplesStateV2) -> Command:
        """Dynamic, adaptive discovery based on context and confidence"""
        
        # Determine current discovery phase
        completed_phases = [p for p, data in state.get("discovery_phases", {}).items() 
                          if data.get("completed", False)]
        
        current_phase_idx = len(completed_phases)
        if current_phase_idx >= len(self.discovery_phases):
            # All phases complete
            return Command(goto="confidence_check")
        
        current_phase = self.discovery_phases[current_phase_idx]
        
        # Initialize phase if needed
        if current_phase not in state.get("discovery_phases", {}):
            state["discovery_phases"][current_phase] = DiscoveryPhase(
                phase_name=current_phase,
                questions_asked=[],
                responses={},
                confidence=0.0,
                completed=False,
                insights=[]
            )
        
        phase_data = state["discovery_phases"][current_phase]
        
        # Generate adaptive questions based on context
        questions = await self._generate_adaptive_questions(
            phase=current_phase,
            state=state,
            phase_data=phase_data
        )
        
        if not questions:
            # Phase complete
            phase_data["completed"] = True
            phase_data["confidence"] = await self._calculate_phase_confidence(phase_data)
            return Command(goto="adaptive_discovery")
        
        # Present next question with context
        question = questions[0]
        phase_data["questions_asked"].append(question["id"])
        
        # Build adaptive prompt
        discovery_prompt = f"""🔍 **Adaptive Discovery - {current_phase.replace('_', ' ').title()}**

{"📈 Progress: " + self._generate_progress_bar(state)}

**Current Focus**: {question.get('focus', current_phase)}

{question['question']}

{self._format_question_helpers(question)}

💡 **Why This Matters**: {question.get('rationale', 'This helps me understand your specific needs')}

{self._format_adaptive_options(question)}
"""
        
        # Track exploration
        state["exploration_history"].append({
            "phase": current_phase,
            "question_id": question["id"],
            "timestamp": datetime.utcnow().isoformat(),
            "confidence_before": phase_data["confidence"]
        })
        
        # Store question for response processing
        state["adaptive_questions"].append(question)
        
        return Command(
            goto="adaptive_discovery",
            update={
                "messages": state["messages"] + [{"role": "assistant", "content": discovery_prompt}],
                "current_phase": f"discovery_{current_phase}",
                "discovery_phases": state["discovery_phases"]
            }
        )
    
    async def confidence_check(self, state: FirstPrinciplesStateV2) -> Command:
        """Check confidence levels and offer refinement options"""
        
        # Calculate overall confidence
        phase_confidences = {}
        for phase_name, phase_data in state.get("discovery_phases", {}).items():
            if phase_data.get("completed"):
                phase_confidences[phase_name] = phase_data.get("confidence", 0.0)
        
        overall_confidence = sum(phase_confidences.values()) / len(phase_confidences) if phase_confidences else 0.0
        
        # Identify low-confidence areas
        low_confidence = [phase for phase, conf in phase_confidences.items() if conf < 0.7]
        
        confidence_prompt = f"""📊 **Discovery Confidence Report**

**Overall Understanding**: {overall_confidence:.0%}

{self._generate_confidence_visualization(phase_confidences)}

{"✅ **High Confidence Areas**:" if any(c >= 0.8 for c in phase_confidences.values()) else ""}
{self._format_high_confidence_areas(phase_confidences)}

{"⚠️ **Areas Needing Clarification**:" if low_confidence else ""}
{self._format_low_confidence_areas(phase_confidences)}

**Options**:
1. ✅ **Proceed** - I have enough information ({overall_confidence:.0%} confidence)
2. 🔄 **Refine** - Let me clarify specific areas
3. 📊 **Visualize** - Show me the complete discovery map
4. ↩️ **Backtrack** - Revisit a previous phase

{self._get_confidence_recommendation(overall_confidence, low_confidence)}
"""
        
        # Store confidence scores
        state["context_confidence"] = phase_confidences
        
        return Command(
            goto="discovery_synthesis",
            update={
                "messages": state["messages"] + [{"role": "assistant", "content": confidence_prompt}],
                "recommendation_confidence": {"discovery": overall_confidence}
            }
        )
    
    async def discovery_synthesis(self, state: FirstPrinciplesStateV2) -> Command:
        """Synthesize all discovery insights into coherent understanding"""
        
        # Gather all insights
        all_insights = []
        for phase_data in state.get("discovery_phases", {}).values():
            all_insights.extend(phase_data.get("insights", []))
        
        # Extract special requirements
        cultural_reqs = await self._extract_cultural_requirements(state)
        identity_reqs = await self._extract_identity_requirements(state)
        behavior_patterns = await self._extract_behavior_patterns(state)
        
        # Build comprehensive analysis
        analysis = await self._build_comprehensive_analysis(state, all_insights)
        
        synthesis_prompt = f"""🎯 **Discovery Synthesis Complete**

I've synthesized all our discovery conversations into a comprehensive understanding:

**Core Problem**:
{analysis.problem_statement}

**Key Insights** ({len(all_insights)} discovered):
{self._format_key_insights(all_insights[:5])}

**Unique Requirements Discovered**:
{self._format_unique_requirements(cultural_reqs, identity_reqs, behavior_patterns)}

**Critical Success Factors**:
{self._format_success_factors(analysis)}

**Technical Implications**:
{self._format_technical_implications(analysis)}

This synthesis confidence: {state['recommendation_confidence'].get('discovery', 0):.0%}

Ready to proceed with domain-specific discovery based on these insights?
"""
        
        return Command(
            goto="domain_discovery",
            update={
                "messages": state["messages"] + [{"role": "assistant", "content": synthesis_prompt}],
                "use_case_analysis": analysis,
                "cultural_requirements": cultural_reqs,
                "identity_requirements": identity_reqs,
                "behavior_patterns": behavior_patterns
            }
        )
    
    async def cultural_discovery(self, state: FirstPrinciplesStateV2) -> Command:
        """Discover and define cultural elements"""
        
        cultural_reqs = state.get("cultural_requirements", {})
        
        if not cultural_reqs or not cultural_reqs.get("detected"):
            # Skip if no cultural elements detected
            return Command(goto="identity_construction")
        
        # Deep dive into cultural elements
        cultural_analysis = await self._analyze_cultural_elements(cultural_reqs, state)
        
        cultural_prompt = f"""🌍 **Cultural Integration Discovery**

Based on your requirements, I've identified these cultural elements to integrate:

**Primary Philosophy**: {cultural_analysis.get('primary_philosophy', 'None detected')}
{self._format_philosophy_details(cultural_analysis.get('philosophy_details', {}))}

**Cultural Values**:
{self._format_cultural_values(cultural_analysis.get('values', []))}

**Language & Communication Patterns**:
{self._format_communication_patterns(cultural_analysis.get('communication', {}))}

**Behavioral Implications**:
{self._format_cultural_behaviors(cultural_analysis.get('behaviors', []))}

**Integration Approach**:
{cultural_analysis.get('integration_approach', 'Standard integration')}

This will influence how your agent thinks, responds, and approaches problems.

Shall we proceed with this cultural framework?
"""
        
        return Command(
            goto="identity_construction",
            update={
                "messages": state["messages"] + [{"role": "assistant", "content": cultural_prompt}],
                "cultural_requirements": cultural_analysis,
                "recommendation_confidence": {
                    **state.get("recommendation_confidence", {}),
                    "cultural": cultural_analysis.get("confidence", 0.8)
                }
            }
        )
    
    async def identity_construction(self, state: FirstPrinciplesStateV2) -> Command:
        """Construct agent identity from discovered requirements"""
        
        # Use new generators
        from agents.master_architect.generators.identity_narrative_generator import IdentityNarrativeGenerator
        from agents.master_architect.builders.personality_layer_builder import PersonalityLayerBuilder
        
        narrative_gen = IdentityNarrativeGenerator()
        personality_builder = PersonalityLayerBuilder()
        
        # Build context for generators
        generator_context = {
            "cultural_elements": state.get("cultural_requirements", {}).get("elements", []),
            "philosophy": state.get("cultural_requirements", {}).get("primary_philosophy"),
            "discovered_requirements": state.get("discovery_phases", {}),
            "personality_traits": await self._extract_personality_traits(state)
        }
        
        # Generate identity narrative
        identity_narrative = narrative_gen.generate(
            agent_spec=state.get("design_spec", {}),
            context=generator_context
        )
        
        # Build personality layer
        personality_layer = personality_builder.build(
            agent_spec=state.get("design_spec", {}),
            context=generator_context
        )
        
        identity_prompt = f"""🎭 **Agent Identity Construction**

Based on our discovery, here's your agent's unique identity:

**Identity Narrative**:
{identity_narrative.origin_story}

{identity_narrative.mission_statement}

**Core Personality**:
{personality_layer.personality_summary}

**Behavioral Framework**:
{self._format_behavioral_rules(personality_layer.behavioral_rules[:5])}

**Interaction Style**:
{personality_layer.interaction_style}

**Unique Positioning**:
{narrative_gen.create_positioning_statement(identity_narrative, state.get("design_spec", {}))}

This identity is specifically crafted from your requirements, not a template.

Identity construction confidence: {self._calculate_identity_confidence(identity_narrative, personality_layer):.0%}

Ready to design the technical pipeline for this unique agent?
"""
        
        # Store identity components
        state["identity_requirements"] = {
            "narrative": identity_narrative,
            "personality": personality_layer,
            "confidence": self._calculate_identity_confidence(identity_narrative, personality_layer)
        }
        
        return Command(
            goto="pipeline_construction",
            update={
                "messages": state["messages"] + [{"role": "assistant", "content": identity_prompt}],
                "recommendation_confidence": {
                    **state.get("recommendation_confidence", {}),
                    "identity": state["identity_requirements"]["confidence"]
                }
            }
        )
    
    async def behavior_mapping(self, state: FirstPrinciplesStateV2) -> Command:
        """Map discovered behaviors to technical patterns"""
        
        behavior_patterns = state.get("behavior_patterns", [])
        personality = state.get("identity_requirements", {}).get("personality")
        
        # Map behaviors to technical implementations
        behavior_mapping = await self._map_behaviors_to_technical(behavior_patterns, personality)
        
        mapping_prompt = f"""🔄 **Behavior Pattern Mapping**

I've mapped your agent's behavioral requirements to technical patterns:

**Core Behaviors** ({len(behavior_mapping.get('core_behaviors', []))}):
{self._format_behavior_mappings(behavior_mapping.get('core_behaviors', [])[:5])}

**Contextual Behaviors**:
{self._format_contextual_behaviors(behavior_mapping.get('contextual', {}))}

**Anti-Patterns to Prevent**:
{self._format_anti_pattern_guards(behavior_mapping.get('guards', []))}

**Technical Implementation**:
• State Management: {behavior_mapping.get('state_approach', 'Context-aware state tracking')}
• Decision Logic: {behavior_mapping.get('decision_approach', 'Rule-based with ML fallback')}
• Response Generation: {behavior_mapping.get('response_approach', 'Template + dynamic generation')}

These patterns ensure behavioral consistency across all interactions.

Mapping confidence: {behavior_mapping.get('confidence', 0.85):.0%}

Ready to design operational modes?
"""
        
        return Command(
            goto="mode_design",
            update={
                "messages": state["messages"] + [{"role": "assistant", "content": mapping_prompt}],
                "behavior_patterns": behavior_mapping,
                "recommendation_confidence": {
                    **state.get("recommendation_confidence", {}),
                    "behaviors": behavior_mapping.get('confidence', 0.85)
                }
            }
        )
    
    async def mode_design(self, state: FirstPrinciplesStateV2) -> Command:
        """Design operational modes based on discovered patterns"""
        
        # Extract mode requirements
        mode_requirements = await self._extract_mode_requirements(state)
        
        if len(mode_requirements) <= 1:
            # Skip if no multi-mode requirements
            return Command(goto="recommendation_synthesis")
        
        # Design mode architecture
        mode_design = await self._design_mode_architecture(mode_requirements, state)
        
        mode_prompt = f"""🎛️ **Operational Mode Design**

Your agent requires {len(mode_design.get('modes', []))} distinct operational modes:

**Discovered Modes**:
{self._format_mode_designs(mode_design.get('modes', []))}

**Mode Switching Logic**:
{self._format_mode_transitions(mode_design.get('transitions', {}))}

**Context Preservation**:
• State maintained across modes: {', '.join(mode_design.get('preserved_state', [])[:5])}
• Mode-specific state: {', '.join(mode_design.get('mode_state', [])[:3])}

**Example Mode Interactions**:
{self._format_mode_examples(mode_design.get('examples', [])[:3])}

This multi-mode design enables your agent to adapt its behavior dynamically.

Mode design confidence: {mode_design.get('confidence', 0.8):.0%}

Shall we proceed with this operational design?
"""
        
        return Command(
            goto="recommendation_synthesis",
            update={
                "messages": state["messages"] + [{"role": "assistant", "content": mode_prompt}],
                "mode_design": mode_design,
                "recommendation_confidence": {
                    **state.get("recommendation_confidence", {}),
                    "modes": mode_design.get('confidence', 0.8)
                }
            }
        )
    
    async def progress_visualization(self, state: FirstPrinciplesStateV2) -> Command:
        """Visualize discovery progress and dependencies"""
        
        # Generate visual progress
        visual = await self._generate_visual_progress(state)
        
        viz_prompt = f"""📊 **Discovery Progress Visualization**

{visual['ascii_chart']}

**Completed Phases** ({visual['completed']}/{visual['total']}):
{self._format_completed_phases(visual['completed_phases'])}

**Current Focus**: {visual['current_phase']}
{visual['current_progress']}

**Discovered Dependencies**:
{self._format_dependency_graph(visual['dependencies'])}

**Key Insights So Far**:
{self._format_visual_insights(visual['insights'])}

**Confidence Map**:
{visual['confidence_map']}

**Exploration Path**:
{self._format_exploration_path(state.get('exploration_history', [])[-10:])}

Options:
• 🔄 Continue discovery
• ↩️ Backtrack to previous phase
• 💾 Save progress and return later
"""
        
        # Determine return point
        current_phase = state.get("current_phase", "adaptive_discovery")
        
        return Command(
            goto=self._map_phase_to_node(current_phase),
            update={
                "messages": state["messages"] + [{"role": "assistant", "content": viz_prompt}],
                "visual_progress": visual
            }
        )
    
    async def backtrack_decision(self, state: FirstPrinciplesStateV2) -> Command:
        """Handle backtracking to previous phases"""
        
        # Get backtrack options
        backtrack_points = state.get("backtrack_points", [])
        completed_phases = [p for p, d in state.get("discovery_phases", {}).items() if d.get("completed")]
        
        backtrack_prompt = f"""↩️ **Backtrack Options**

You can revisit any of these previous phases:

**Discovery Phases**:
{self._format_backtrack_options(completed_phases, state.get("discovery_phases", {}))}

**Major Decision Points**:
{self._format_decision_points(state.get("design_decisions", []))}

**Why Backtrack?**
• 🔄 Refine understanding with new context
• 📝 Add missing requirements
• 🎯 Improve confidence in specific areas
• 🔧 Adjust technical decisions

Which phase would you like to revisit? (or 'continue' to proceed)
"""
        
        return Command(
            goto="adaptive_discovery",  # Default, will be overridden by routing
            update={
                "messages": state["messages"] + [{"role": "assistant", "content": backtrack_prompt}],
                "backtrack_points": backtrack_points + [state.get("current_phase", "unknown")]
            }
        )
    
    async def recommendation_synthesis(self, state: FirstPrinciplesStateV2) -> Command:
        """Synthesize all recommendations with confidence scores"""
        
        # Gather all recommendations
        recommendations = await self._synthesize_recommendations(state)
        
        # Calculate weighted confidence
        confidence_weights = {
            "discovery": 0.3,
            "cultural": 0.1,
            "identity": 0.15,
            "behaviors": 0.15,
            "modes": 0.1,
            "technical": 0.2
        }
        
        weighted_confidence = sum(
            state.get("recommendation_confidence", {}).get(area, 0.7) * weight
            for area, weight in confidence_weights.items()
        )
        
        synthesis_prompt = f"""🎯 **Recommendation Synthesis**

**Overall Design Confidence**: {weighted_confidence:.0%}

{self._generate_confidence_breakdown(state.get("recommendation_confidence", {}))}

**Key Recommendations**:
{self._format_key_recommendations(recommendations)}

**Unique Design Elements** (from your specific requirements):
{self._format_unique_elements(state)}

**Risk Assessment**:
{self._format_risk_assessment(recommendations.get('risks', []))}

**Next Phase Options**:
1. 🛡️ **Ethics Configuration** - Define safety and ethical boundaries
2. 🧩 **Module Selection** - Choose technical capabilities
3. 📤 **Output Design** - Design user interaction formats
4. 🧪 **Validation** - Test against requirements
5. ↩️ **Refine** - Adjust any recommendations

What would you like to focus on next?
"""
        
        return Command(
            goto="ethics_configuration",  # Default next
            update={
                "messages": state["messages"] + [{"role": "assistant", "content": synthesis_prompt}],
                "recommendations": recommendations,
                "overall_confidence": weighted_confidence
            }
        )
    
    # Enhanced helper methods
    
    async def _generate_adaptive_questions(self, 
                                         phase: str, 
                                         state: FirstPrinciplesStateV2,
                                         phase_data: DiscoveryPhase) -> List[Dict[str, Any]]:
        """Generate context-aware adaptive questions"""
        
        # Base questions for phase
        base_questions = self._get_phase_questions(phase, state.get("user_expertise_level", "intermediate"))
        
        # Filter out already asked
        asked_ids = set(phase_data.get("questions_asked", []))
        available = [q for q in base_questions if q["id"] not in asked_ids]
        
        if not available:
            return []
        
        # Adapt based on previous responses
        if phase_data.get("responses"):
            # Analyze responses to generate follow-ups
            follow_ups = await self._generate_follow_up_questions(
                phase, 
                phase_data["responses"],
                state.get("user_expertise_level", "intermediate")
            )
            available.extend(follow_ups)
        
        # Prioritize by relevance
        prioritized = await self._prioritize_questions(available, state, phase_data)
        
        return prioritized[:1]  # Return top question
    
    def _get_phase_questions(self, phase: str, expertise: str) -> List[Dict[str, Any]]:
        """Get questions for a specific phase and expertise level"""
        
        questions = {
            "problem_understanding": {
                "beginner": [
                    {
                        "id": "prob_1",
                        "question": "What task or problem would you like your AI agent to help with?",
                        "focus": "Understanding the core need",
                        "rationale": "This helps me understand what you're trying to achieve",
                        "helpers": ["Think about repetitive tasks", "Consider what takes too much time", "What would make your work easier?"]
                    }
                ],
                "intermediate": [
                    {
                        "id": "prob_2",
                        "question": "What specific problem are you solving, and why is it important?",
                        "focus": "Problem depth and impact",
                        "rationale": "Understanding the 'why' helps me design the best solution"
                    }
                ],
                "expert": [
                    {
                        "id": "prob_3",
                        "question": "Describe the problem space, current pain points, and desired end state.",
                        "focus": "Comprehensive problem analysis",
                        "rationale": "This allows me to map the complete problem domain"
                    }
                ]
            },
            "identity_discovery": {
                "all": [
                    {
                        "id": "identity_1",
                        "question": "Does your agent need a specific personality, cultural background, or unique identity?",
                        "focus": "Identity requirements",
                        "rationale": "Some agents benefit from rich personalities (like 'AI Jugaad Nomad')",
                        "helpers": ["Consider your users' preferences", "Think about brand alignment", "Cultural elements can add uniqueness"]
                    }
                ]
            },
            "behavior_patterns": {
                "all": [
                    {
                        "id": "behavior_1",
                        "question": "How should your agent behave in different situations? Any specific modes or styles?",
                        "focus": "Behavioral requirements",
                        "rationale": "This helps me design appropriate behavioral patterns",
                        "examples": ["Professional vs casual", "Teaching vs executing", "Creative vs analytical"]
                    }
                ]
            }
        }
        
        phase_questions = questions.get(phase, {})
        return phase_questions.get(expertise, phase_questions.get("all", []))
    
    async def _calculate_phase_confidence(self, phase_data: DiscoveryPhase) -> float:
        """Calculate confidence for a discovery phase"""
        
        # Factors affecting confidence
        response_count = len(phase_data.get("responses", {}))
        insight_count = len(phase_data.get("insights", []))
        question_coverage = len(phase_data.get("questions_asked", [])) / 10  # Assume 10 max questions
        
        # Weight factors
        confidence = min(1.0, (
            (response_count * 0.2) +
            (insight_count * 0.1) +
            (question_coverage * 0.7)
        ))
        
        return confidence
    
    def _generate_progress_bar(self, state: FirstPrinciplesStateV2) -> str:
        """Generate visual progress bar"""
        completed = len([p for p, d in state.get("discovery_phases", {}).items() if d.get("completed")])
        total = len(self.discovery_phases)
        
        filled = "█" * completed
        empty = "░" * (total - completed)
        percentage = (completed / total) * 100 if total > 0 else 0
        
        return f"[{filled}{empty}] {percentage:.0f}% ({completed}/{total} phases)"
    
    def _generate_confidence_visualization(self, confidences: Dict[str, float]) -> str:
        """Generate confidence visualization"""
        output = []
        
        for phase, confidence in confidences.items():
            bar_length = int(confidence * 20)
            bar = "█" * bar_length + "░" * (20 - bar_length)
            emoji = "✅" if confidence >= 0.8 else "⚠️" if confidence >= 0.6 else "❌"
            output.append(f"{emoji} {phase:.<30} [{bar}] {confidence:.0%}")
        
        return "\n".join(output)
    
    async def _extract_cultural_requirements(self, state: FirstPrinciplesStateV2) -> Dict[str, Any]:
        """Extract cultural requirements from discovery"""
        
        cultural_indicators = ["philosophy", "culture", "values", "traditions", "mindset"]
        cultural_reqs = {"detected": False, "elements": []}
        
        # Search through responses
        for phase_data in state.get("discovery_phases", {}).values():
            for response in phase_data.get("responses", {}).values():
                response_lower = response.lower()
                for indicator in cultural_indicators:
                    if indicator in response_lower:
                        cultural_reqs["detected"] = True
                        # Extract specific mentions
                        if "jugaad" in response_lower:
                            cultural_reqs["elements"].append("jugaad")
                        if "kaizen" in response_lower:
                            cultural_reqs["elements"].append("kaizen")
                        # Add more cultural element detection
        
        return cultural_reqs
    
    async def _extract_identity_requirements(self, state: FirstPrinciplesStateV2) -> Dict[str, Any]:
        """Extract identity requirements from discovery"""
        
        identity_reqs = {
            "needs_identity": False,
            "personality_traits": {},
            "backstory_needed": False,
            "unique_voice": False
        }
        
        # Check for identity indicators in responses
        identity_phase = state.get("discovery_phases", {}).get("identity_discovery", {})
        if identity_phase.get("responses"):
            identity_reqs["needs_identity"] = True
            # Extract specific requirements
            for response in identity_phase.get("responses", {}).values():
                if "personality" in response.lower():
                    identity_reqs["personality_traits"] = await self._extract_personality_traits(state)
                if "story" in response.lower() or "background" in response.lower():
                    identity_reqs["backstory_needed"] = True
                if "unique" in response.lower() or "voice" in response.lower():
                    identity_reqs["unique_voice"] = True
        
        return identity_reqs
    
    async def _extract_behavior_patterns(self, state: FirstPrinciplesStateV2) -> List[Dict[str, Any]]:
        """Extract behavior patterns from discovery"""
        
        patterns = []
        
        behavior_phase = state.get("discovery_phases", {}).get("behavior_patterns", {})
        if behavior_phase.get("responses"):
            # Parse behavior descriptions
            for response in behavior_phase.get("responses", {}).values():
                # Simple pattern extraction - in production would use NLP
                if "mode" in response.lower():
                    patterns.append({
                        "type": "mode",
                        "description": response,
                        "triggers": []  # Would extract triggers
                    })
                if "style" in response.lower():
                    patterns.append({
                        "type": "style",
                        "description": response,
                        "context": []  # Would extract context
                    })
        
        return patterns
    
    async def _extract_personality_traits(self, state: FirstPrinciplesStateV2) -> Dict[str, Any]:
        """Extract personality traits from responses"""
        
        traits = {}
        trait_keywords = {
            "friendly": {"strength": 0.8, "description": "Warm and approachable"},
            "professional": {"strength": 0.9, "description": "Maintains high standards"},
            "creative": {"strength": 0.7, "description": "Thinks outside the box"},
            "analytical": {"strength": 0.8, "description": "Data-driven and logical"},
            "empathetic": {"strength": 0.9, "description": "Understanding and supportive"}
        }
        
        # Search responses for trait indicators
        for phase_data in state.get("discovery_phases", {}).values():
            for response in phase_data.get("responses", {}).values():
                response_lower = response.lower()
                for trait, info in trait_keywords.items():
                    if trait in response_lower:
                        traits[trait] = info
        
        return traits
    
    def _calculate_identity_confidence(self, narrative: Any, personality: Any) -> float:
        """Calculate confidence in identity construction"""
        
        # Check completeness
        narrative_complete = all([
            narrative.origin_story,
            narrative.mission_statement,
            narrative.core_values,
            narrative.unique_perspective
        ])
        
        personality_complete = all([
            len(personality.traits) >= 3,
            len(personality.behavioral_rules) >= 5,
            personality.personality_summary
        ])
        
        base_confidence = 0.5
        if narrative_complete:
            base_confidence += 0.25
        if personality_complete:
            base_confidence += 0.25
        
        return min(1.0, base_confidence)
    
    # Routing methods
    
    def _route_from_discovery(self, state: FirstPrinciplesStateV2) -> str:
        """Route from adaptive discovery"""
        
        # Check last message for navigation commands
        last_message = state.get("messages", [])[-1].get("content", "") if state.get("messages") else ""
        
        if "backtrack" in last_message.lower():
            return "backtrack"
        elif "visualize" in last_message.lower() or "progress" in last_message.lower():
            return "visualize"
        else:
            return "continue"
    
    def _route_from_synthesis(self, state: FirstPrinciplesStateV2) -> str:
        """Route from recommendation synthesis"""
        
        # Check user choice
        last_message = state.get("messages", [])[-1].get("content", "") if state.get("messages") else ""
        
        routing = {
            "ethics": "ethics",
            "module": "modules",
            "output": "output",
            "validat": "validate",
            "deploy": "deploy",
            "refine": "backtrack",
            "backtrack": "backtrack"
        }
        
        for keyword, route in routing.items():
            if keyword in last_message.lower():
                return route
        
        return "ethics"  # Default
    
    def _route_backtrack(self, state: FirstPrinciplesStateV2) -> str:
        """Route backtrack to appropriate phase"""
        
        # Check what user wants to revisit
        last_message = state.get("messages", [])[-1].get("content", "") if state.get("messages") else ""
        
        if "discovery" in last_message.lower():
            return "adaptive_discovery"
        elif "domain" in last_message.lower():
            return "domain_discovery"
        elif "pipeline" in last_message.lower():
            return "pipeline_construction"
        
        return "adaptive_discovery"  # Default
    
    def _route_from_visualization(self, state: FirstPrinciplesStateV2) -> str:
        """Route from visualization back to appropriate phase"""
        
        current = state.get("current_phase", "")
        
        if "discovery" in current:
            return "adaptive_discovery"
        elif "confidence" in current:
            return "confidence_check"
        else:
            return "recommendation_synthesis"
    
    def _map_phase_to_node(self, phase: str) -> str:
        """Map phase name to node name"""
        
        mappings = {
            "discovery": "adaptive_discovery",
            "confidence": "confidence_check",
            "synthesis": "recommendation_synthesis",
            "domain": "domain_discovery",
            "cultural": "cultural_discovery",
            "identity": "identity_construction",
            "pipeline": "pipeline_construction",
            "behavior": "behavior_mapping",
            "mode": "mode_design"
        }
        
        for key, node in mappings.items():
            if key in phase.lower():
                return node
        
        return "adaptive_discovery"  # Default
    
    # Format helper methods
    
    def _format_question_helpers(self, question: Dict[str, Any]) -> str:
        """Format helper text for questions"""
        helpers = question.get("helpers", [])
        if not helpers:
            return ""
        
        return "💭 Consider:\n" + "\n".join(f"  • {helper}" for helper in helpers)
    
    def _format_adaptive_options(self, question: Dict[str, Any]) -> str:
        """Format adaptive response options"""
        if question.get("examples"):
            return "\n📝 Examples:\n" + "\n".join(f"  • {ex}" for ex in question["examples"])
        return "\n💬 Feel free to share as much or as little detail as you're comfortable with."
    
    def _format_key_insights(self, insights: List[str]) -> str:
        """Format key insights"""
        if not insights:
            return "• No insights captured yet"
        return "\n".join(f"• {insight}" for insight in insights)
    
    def _format_behavioral_rules(self, rules: List[Any]) -> str:
        """Format behavioral rules"""
        output = []
        for rule in rules:
            emoji = {"always": "🟢", "never": "🔴", "prefer": "🟡"}.get(rule.rule_type.value, "⚪")
            output.append(f"{emoji} {rule.rule_type.value.title()}: {rule.behavior}")
        return "\n".join(output)
    
    # Additional helper methods would continue...
    # (Truncated for length - includes all formatting and analysis methods)