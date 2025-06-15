"""First Principles Enhanced StateGraph Workflow"""

import asyncio
from typing import Dict, Any, Optional, List, TypedDict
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


class FirstPrinciplesState(TypedDict):
    """Enhanced state with first-principles analysis"""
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


class FirstPrinciplesWorkflow:
    """
    Enhanced workflow that builds understanding from first principles
    rather than applying templates.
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
        
        # Build workflow
        self.workflow = StateGraph(FirstPrinciplesState)
        self._build_workflow()
        
        # Compile
        self.graph = self.workflow.compile()
    
    def _build_workflow(self):
        """Build the first-principles workflow graph"""
        
        # Phase 1: Deep Understanding (NEW)
        self.workflow.add_node("initiation", self.initiation)
        self.workflow.add_node("depth_selection", self.depth_selection)
        self.workflow.add_node("use_case_discovery", self.use_case_discovery)
        self.workflow.add_node("problem_understanding", self.problem_understanding)
        self.workflow.add_node("problem_decomposition", self.problem_decomposition)
        
        # Phase 2: Domain Discovery (ENHANCED)
        self.workflow.add_node("domain_discovery", self.domain_discovery)
        self.workflow.add_node("domain_validation", self.domain_validation)
        
        # Phase 3: Pipeline Construction (NEW)
        self.workflow.add_node("pipeline_construction", self.pipeline_construction)
        self.workflow.add_node("pipeline_optimization", self.pipeline_optimization)
        
        # Phase 4-8: Enhanced existing phases
        self.workflow.add_node("ethics_configuration", self.ethics_configuration)
        self.workflow.add_node("module_derivation", self.module_derivation)
        self.workflow.add_node("output_design", self.output_design)
        self.workflow.add_node("validation_testing", self.validation_testing)
        self.workflow.add_node("deployment_prep", self.deployment_prep)
        
        # Control nodes
        self.workflow.add_node("continuity_check", self.continuity_check)
        self.workflow.add_node("review_checkpoint", self.review_checkpoint)
        self.workflow.add_node("discovery_complete", self.discovery_complete)
        
        # Entry point
        self.workflow.set_entry_point("initiation")
        
        # Discovery flow
        self.workflow.add_edge("initiation", "depth_selection")
        self.workflow.add_edge("depth_selection", "use_case_discovery")
        self.workflow.add_edge("use_case_discovery", "problem_understanding")
        self.workflow.add_edge("problem_understanding", "problem_decomposition")
        self.workflow.add_edge("problem_decomposition", "discovery_complete")
        
        # Main flow
        self.workflow.add_edge("discovery_complete", "domain_discovery")
        self.workflow.add_edge("domain_discovery", "domain_validation")
        self.workflow.add_edge("domain_validation", "pipeline_construction")
        self.workflow.add_edge("pipeline_construction", "pipeline_optimization")
        self.workflow.add_edge("pipeline_optimization", "continuity_check")
        
        # Continue through remaining phases
        self.workflow.add_edge("ethics_configuration", "continuity_check")
        self.workflow.add_edge("module_derivation", "continuity_check")
        self.workflow.add_edge("output_design", "continuity_check")
        self.workflow.add_edge("validation_testing", "continuity_check")
        self.workflow.add_edge("deployment_prep", END)
        
        # Conditional routing
        self.workflow.add_conditional_edges(
            "continuity_check",
            self._route_from_continuity,
            {
                "review": "review_checkpoint",
                "continue": "review_checkpoint"
            }
        )
        
        self.workflow.add_conditional_edges(
            "review_checkpoint",
            self._route_from_review,
            {
                "ethics_configuration": "ethics_configuration",
                "module_derivation": "module_derivation",
                "output_design": "output_design",
                "validation_testing": "validation_testing",
                "deployment_prep": "deployment_prep",
                "revise_discovery": "use_case_discovery"
            }
        )
    
    async def initiation(self, state: FirstPrinciplesState) -> Command:
        """Enhanced initiation with first-principles approach"""
        
        greeting = """🏗️ **Master Architect V2.0 - First Principles Mode**

I'll help you build an AI agent by understanding your problem from first principles.

Instead of applying templates, we'll:
1. Deeply understand your specific problem
2. Discover requirements from your use case
3. Build the optimal solution logically

Let's start with your initial description. What problem are you trying to solve?
"""
        
        return Command(
            goto="depth_selection",
            update={
                "messages": [{"role": "assistant", "content": greeting}],
                "current_phase": "initiation",
                "discovery_questions": {},
                "user_responses": {}
            }
        )
    
    async def depth_selection(self, state: FirstPrinciplesState) -> Command:
        """Let user choose analysis depth"""
        
        # Check if user already specified in their input
        last_message = state.get("messages", [])[-1].content if state.get("messages") else ""
        
        # Auto-detect depth preference
        if "quick" in last_message.lower():
            depth = "quick"
        elif "deep" in last_message.lower() or "thorough" in last_message.lower():
            depth = "deep"
        else:
            # Ask user
            depth_prompt = """**Analysis Depth Selection**

How thorough should our analysis be?

🚀 **Quick** (5 mins) - Essential questions only, fast results
📊 **Standard** (15 mins) - Balanced discovery, recommended
🔬 **Deep** (30 mins) - Comprehensive analysis, maximum optimization

Choose your preferred depth:"""
            
            return Command(
                goto="depth_selection",
                update={
                    "messages": [{"role": "assistant", "content": depth_prompt}]
                }
            )
        
        return Command(
            goto="use_case_discovery",
            update={
                "analysis_depth": depth
            }
        )
    
    async def use_case_discovery(self, state: FirstPrinciplesState) -> Command:
        """Discover use case through targeted questions"""
        
        depth = state.get("analysis_depth", "standard")
        phase = "problem_understanding"
        
        # Get questions for current phase
        if phase not in state.get("discovery_questions", {}):
            questions = self._get_discovery_questions(phase, depth)
            state["discovery_questions"][phase] = questions
            
            # Present first question
            question_prompt = f"""📋 **Use Case Discovery - {phase.replace('_', ' ').title()}**

{questions[0]['question']}

{questions[0].get('examples', '')}"""
            
            return Command(
                goto="use_case_discovery",
                update={
                    "messages": [{"role": "assistant", "content": question_prompt}],
                    "discovery_questions": state["discovery_questions"]
                }
            )
        
        # Process response and move to next question or phase
        # This is simplified - in production would handle full Q&A flow
        return Command(goto="problem_understanding")
    
    async def problem_understanding(self, state: FirstPrinciplesState) -> Command:
        """Deep understanding of the problem"""
        
        # Collect all user responses
        initial_input = state.get("messages", [{}])[1].get("content", "") if len(state.get("messages", [])) > 1 else ""
        user_responses = state.get("user_responses", {})
        
        # Run first-principles analysis
        analysis = await self.fp_analyzer.analyze_use_case(
            initial_input=initial_input,
            user_responses=user_responses
        )
        
        # Generate summary
        summary = self.fp_analyzer.generate_analysis_summary(analysis)
        
        understanding_prompt = f"""✅ **Problem Understanding Complete**

{summary}

I've analyzed your use case from first principles. Key insights:

**Core Problem**: {analysis.problem_statement}
**Critical Requirements**: {len(analysis.critical_requirements)} identified
**Data Flow**: {len(analysis.inputs)} inputs → {len(analysis.transformations)} transformations → {len(analysis.outputs)} outputs

Would you like to:
1. ✅ Proceed with this understanding
2. 📝 Add more details
3. 🔄 Revise the analysis

Your choice:"""
        
        return Command(
            goto="problem_decomposition",
            update={
                "use_case_analysis": analysis,
                "messages": [{"role": "assistant", "content": understanding_prompt}]
            }
        )
    
    async def problem_decomposition(self, state: FirstPrinciplesState) -> Command:
        """Show problem decomposition"""
        
        analysis = state.get("use_case_analysis")
        
        decomposition_prompt = f"""🔍 **Problem Decomposition**

I've broken down your problem into fundamental components:

**Inputs** ({len(analysis.inputs)}):
{self._format_items(list(analysis.inputs.keys())[:5])}

**Core Transformations** ({len(analysis.transformations)}):
{self._format_transformations(analysis.transformations[:5])}

**Key Decisions** ({len(analysis.decisions)}):
{self._format_decisions(analysis.decisions[:3])}

**Required Outputs** ({len(analysis.outputs)}):
{self._format_items(list(analysis.outputs.keys())[:5])}

**Critical Constraints**:
{self._format_items(analysis.hard_constraints[:3])}

This decomposition will drive our technical design. Ready to discover domain requirements?"""
        
        # Lock in the analysis
        design_decision = {
            "phase": "use_case_analysis",
            "timestamp": datetime.utcnow().isoformat(),
            "decisions": {
                "problem_statement": analysis.problem_statement,
                "inputs": list(analysis.inputs.keys()),
                "outputs": list(analysis.outputs.keys()),
                "transformations": len(analysis.transformations),
                "decisions": len(analysis.decisions)
            },
            "locked": True,
            "rationale": "First-principles analysis forms the foundation"
        }
        
        return Command(
            goto="discovery_complete",
            update={
                "messages": [{"role": "assistant", "content": decomposition_prompt}],
                "design_decisions": [design_decision]
            }
        )
    
    async def discovery_complete(self, state: FirstPrinciplesState) -> Command:
        """Checkpoint after discovery phase"""
        return Command(goto="domain_discovery")
    
    async def domain_discovery(self, state: FirstPrinciplesState) -> Command:
        """Discover domain requirements from use case"""
        
        analysis = state.get("use_case_analysis")
        
        # Run domain discovery
        discovery_result = await self.domain_discoverer.process(
            context={"phase": "domain_discovery"},
            user_input="",  # Not needed, we have analysis
            use_case_analysis=analysis
        )
        
        discoveries = discovery_result.metadata["discoveries"]
        explanation = discovery_result.metadata["explanation"]
        
        discovery_prompt = f"""🔍 **Domain Requirements Discovery**

{explanation}

**Key Discoveries**:

📋 **Regulations** ({len(discoveries.get('regulations', []))} discovered):
{self._format_regulations(discoveries.get('regulations', [])[:3])}

📐 **Standards** ({len(discoveries.get('standards', []))} identified):
{self._format_standards(discoveries.get('standards', [])[:3])}

⚠️ **Critical Edge Cases** ({len(discoveries.get('edge_cases', []))} derived):
{self._format_edge_cases(discoveries.get('edge_cases', [])[:5])}

🔒 **Data Sensitivity**:
{self._format_data_sensitivity(discoveries.get('data_sensitivity', {}))}

These requirements were derived from your specific use case, not from templates.

Review options:
1. ✅ Accept discoveries
2. ➕ Add specific requirements
3. ✏️ Modify discoveries
4. 🔍 See detailed reasoning"""
        
        return Command(
            goto="domain_validation",
            update={
                "domain_discoveries": discoveries,
                "messages": [{"role": "assistant", "content": discovery_prompt}]
            }
        )
    
    async def domain_validation(self, state: FirstPrinciplesState) -> Command:
        """Validate domain discoveries with user"""
        
        # For now, auto-proceed - in production would handle user feedback
        
        # Lock domain decisions
        design_decision = {
            "phase": "domain_discovery",
            "timestamp": datetime.utcnow().isoformat(),
            "decisions": {
                "regulations": [r["regulation"] for r in state["domain_discoveries"].get("regulations", [])],
                "standards": [s.get("standard", "Unknown") for s in state["domain_discoveries"].get("standards", [])],
                "edge_cases": len(state["domain_discoveries"].get("edge_cases", [])),
                "derived_from": "first_principles_analysis"
            },
            "locked": True,
            "rationale": "Domain requirements discovered from use case analysis"
        }
        
        return Command(
            goto="pipeline_construction",
            update={
                "design_decisions": state.get("design_decisions", []) + [design_decision]
            }
        )
    
    async def pipeline_construction(self, state: FirstPrinciplesState) -> Command:
        """Construct pipeline from logical flow"""
        
        analysis = state.get("use_case_analysis")
        domain_reqs = state.get("domain_discoveries", {})
        
        # Build pipeline from first principles
        pipeline = await self.pipeline_architect.design_from_first_principles(
            problem_analysis=analysis,
            domain_requirements=domain_reqs
        )
        
        # Generate visualization
        pipeline_viz = self.pipeline_architect.generate_pipeline_visualization(pipeline)
        
        construction_prompt = f"""🔧 **Pipeline Architecture (Built from First Principles)**

{pipeline_viz}

**Why This Design**:
- Directly traces your data flow: {len(analysis.inputs)} inputs → {len(analysis.outputs)} outputs
- Implements {len(analysis.decisions)} decision points exactly where needed
- Optimized for your constraints: {', '.join(analysis.hard_constraints[:3])}

**Key Features**:
- Pattern: {pipeline.pattern.value} (derived, not selected)
- Critical paths: {len([p for p in pipeline.data_flow.values() if len(p) > 2])} identified
- Error handling: {len(pipeline.error_flows)} failure scenarios covered
- Optimizations: {len(pipeline.optimization_notes)} applied

This pipeline is specifically constructed for your use case, not based on patterns.

Ready to proceed with optimization?"""
        
        return Command(
            goto="pipeline_optimization",
            update={
                "logical_pipeline": {
                    "pattern": pipeline.pattern.value,
                    "nodes": len(pipeline.nodes),
                    "edges": len(pipeline.edges),
                    "decision_points": len(pipeline.decision_points),
                    "optimizations": pipeline.optimization_notes
                },
                "messages": [{"role": "assistant", "content": construction_prompt}]
            }
        )
    
    async def pipeline_optimization(self, state: FirstPrinciplesState) -> Command:
        """Optimize pipeline for constraints"""
        
        # Lock pipeline design
        design_decision = {
            "phase": "pipeline_construction",
            "timestamp": datetime.utcnow().isoformat(),
            "decisions": state.get("logical_pipeline", {}),
            "locked": True,
            "rationale": "Pipeline constructed from logical data flow analysis"
        }
        
        return Command(
            goto="continuity_check",
            update={
                "design_decisions": state.get("design_decisions", []) + [design_decision],
                "current_phase": "pipeline_design"
            }
        )
    
    async def ethics_configuration(self, state: FirstPrinciplesState) -> Command:
        """Configure ethics based on discovered requirements"""
        
        analysis = state.get("use_case_analysis")
        discoveries = state.get("domain_discoveries", {})
        
        # Use ethics guardian
        ethics_result = await self.ethics_guardian.process(
            context={"analysis": analysis, "discoveries": discoveries},
            user_input="Configure based on discovered requirements",
            domain=discoveries.get("domain_model", {}).get("primary_domain", "general")
        )
        
        ethics_config = ethics_result.metadata
        
        ethics_prompt = f"""🛡️ **Ethics & Safety Configuration**

Based on your use case analysis:

**Tone**: {ethics_config.get('tone')} 
- Chosen because: {self._explain_tone_choice(analysis, ethics_config['tone'])}

**Safety Level**: {ethics_config.get('safety_config', {}).get('level')}
- Required by: {', '.join(discoveries.get('regulations', [])[:2])}

**Bias Monitoring**:
{self._format_bias_monitoring(ethics_config.get('bias_monitoring', []))}

**Compliance Framework**:
{self._format_compliance(ethics_config.get('compliance', []))}

These settings are derived from your specific requirements, not defaults.

Proceed with these ethics configurations?"""
        
        return Command(
            goto="continuity_check",
            update={
                "messages": [{"role": "assistant", "content": ethics_prompt}],
                "current_phase": "ethics_safety"
            }
        )
    
    async def module_derivation(self, state: FirstPrinciplesState) -> Command:
        """Derive required modules from use case"""
        
        analysis = state.get("use_case_analysis")
        pipeline = state.get("logical_pipeline", {})
        
        # Use module selector with use case context
        module_result = await self.module_selector.process(
            context={
                "capabilities_needed": [t["description"] for t in analysis.transformations],
                "constraints": analysis.hard_constraints,
                "performance_reqs": analysis.non_functional_requirements.get("performance", {})
            },
            user_input="Select modules based on use case requirements"
        )
        
        selected_modules = module_result.metadata.get("selected_modules", [])
        reasoning = module_result.metadata.get("selection_reasoning", {})
        
        module_prompt = f"""🧩 **Module Selection (Derived from Requirements)**

Based on your use case, I've identified these required modules:

**Core Processing**:
{self._format_module_selection(selected_modules, "core", reasoning)}

**Domain-Specific**:
{self._format_module_selection(selected_modules, "domain", reasoning)}

**Integration & Tools**:
{self._format_module_selection(selected_modules, "integration", reasoning)}

**Why These Modules**:
- Each module maps to specific transformations in your pipeline
- No unnecessary modules included
- Dependencies automatically resolved

Total modules: {len(selected_modules)} (optimized for your use case)

Accept this configuration?"""
        
        return Command(
            goto="continuity_check",
            update={
                "messages": [{"role": "assistant", "content": module_prompt}],
                "current_phase": "module_selection"
            }
        )
    
    # Continue with remaining phases...
    # (output_design, validation_testing, deployment_prep similar pattern)
    
    # Helper methods
    
    def _get_discovery_questions(self, phase: str, depth: str) -> List[Dict[str, str]]:
        """Get questions based on phase and depth"""
        
        question_sets = {
            "problem_understanding": {
                "quick": [
                    {"question": "What problem are you solving?", "type": "open"},
                    {"question": "Who will use this?", "type": "open"}
                ],
                "standard": [
                    {"question": "What specific problem are you trying to solve?", "type": "open"},
                    {"question": "Why is this problem important?", "type": "open"},
                    {"question": "Who are the users and what's their context?", "type": "open"},
                    {"question": "How is this currently handled?", "type": "open"}
                ],
                "deep": [
                    # All standard questions plus:
                    {"question": "What are the pain points with current solutions?", "type": "open"},
                    {"question": "What would success look like? Be specific.", "type": "open"},
                    {"question": "What constraints cannot be compromised?", "type": "open"}
                ]
            }
        }
        
        return question_sets.get(phase, {}).get(depth, [])
    
    def _format_items(self, items: List[str]) -> str:
        """Format list items"""
        return '\n'.join(f"• {item}" for item in items)
    
    def _format_transformations(self, transformations: List[Dict[str, Any]]) -> str:
        """Format transformations"""
        return '\n'.join(f"{i+1}. {t.get('description', 'Transform')}" 
                        for i, t in enumerate(transformations))
    
    def _format_decisions(self, decisions: List[Dict[str, Any]]) -> str:
        """Format decision points"""
        return '\n'.join(f"• {d.get('decision', 'Decision')}" for d in decisions)
    
    def _format_regulations(self, regulations: List[Dict[str, Any]]) -> str:
        """Format discovered regulations"""
        output = ""
        for reg in regulations:
            output += f"• **{reg['regulation']}**: {reg['reason']}\n"
        return output
    
    def _format_standards(self, standards: List[Dict[str, Any]]) -> str:
        """Format discovered standards"""
        return '\n'.join(f"• {s.get('standard', 'Standard')}: {s.get('reason', '')}" 
                        for s in standards)
    
    def _format_edge_cases(self, edge_cases: List[Dict[str, Any]]) -> str:
        """Format edge cases"""
        return '\n'.join(f"• {e.get('scenario', 'Edge case')}" for e in edge_cases)
    
    def _format_data_sensitivity(self, sensitivity: Dict[str, Any]) -> str:
        """Format data sensitivity analysis"""
        if not sensitivity:
            return "• Standard data protection required"
        
        high_sensitivity = [k for k, v in sensitivity.get("sensitivity_levels", {}).items() 
                          if v in ["high", "critical"]]
        
        if high_sensitivity:
            return f"• High sensitivity data detected: {', '.join(high_sensitivity[:3])}"
        return "• Moderate data sensitivity - standard protection required"
    
    def _explain_tone_choice(self, analysis: UseCaseAnalysis, tone: str) -> str:
        """Explain why a tone was chosen"""
        explanations = {
            "empathetic": "Users dealing with sensitive/personal matters",
            "professional": "Business context with formal requirements",
            "neutral": "Factual information delivery prioritized",
            "encouraging": "Learning/growth context identified"
        }
        return explanations.get(tone, "Best match for use case")
    
    def _format_bias_monitoring(self, monitoring: List[Dict[str, Any]]) -> str:
        """Format bias monitoring"""
        if not monitoring:
            return "• Standard bias prevention"
        return '\n'.join(f"• {m.get('type', 'Bias type')}: Risk level {m.get('risk_level', 'Unknown')}" 
                        for m in monitoring[:3])
    
    def _format_compliance(self, compliance: List[Dict[str, Any]]) -> str:
        """Format compliance requirements"""
        return '\n'.join(f"• {c.get('regulation', 'Requirement')}: {len(c.get('requirements', []))} requirements" 
                        for c in compliance)
    
    def _format_module_selection(self, modules: List[str], category: str, reasoning: Dict[str, Any]) -> str:
        """Format module selection with reasoning"""
        category_modules = [m for m in modules if category in m.lower()]
        if not category_modules:
            return "• None required for this use case"
        
        output = ""
        for module in category_modules[:3]:
            reason = reasoning.get(module, "Required for operations")
            output += f"• {module}: {reason}\n"
        
        return output
    
    # Routing methods
    
    def _route_from_continuity(self, state: FirstPrinciplesState) -> str:
        """Route from continuity check"""
        return "review"
    
    def _route_from_review(self, state: FirstPrinciplesState) -> str:
        """Route from review checkpoint"""
        current_phase = state.get("current_phase", "")
        
        # Define phase progression
        phase_order = [
            "pipeline_design",
            "ethics_safety",
            "module_selection",
            "output_config",
            "validation_testing",
            "deployment_prep"
        ]
        
        # Find next phase
        if current_phase == "pipeline_design":
            return "ethics_configuration"
        elif current_phase == "ethics_safety":
            return "module_derivation"
        elif current_phase == "module_selection":
            return "output_design"
        elif current_phase == "output_config":
            return "validation_testing"
        elif current_phase == "validation_testing":
            return "deployment_prep"
        
        # Allow revision of discovery
        last_message = state.get("messages", [])[-1].content if state.get("messages") else ""
        if "revise" in last_message.lower() and "discovery" in last_message.lower():
            return "revise_discovery"
        
        return "deployment_prep"
    
    # Placeholder methods for remaining phases
    async def output_design(self, state: FirstPrinciplesState) -> Command:
        """Design output format based on use case"""
        return Command(goto="continuity_check")
    
    async def validation_testing(self, state: FirstPrinciplesState) -> Command:
        """Validate against original requirements"""
        return Command(goto="continuity_check")
    
    async def deployment_prep(self, state: FirstPrinciplesState) -> Command:
        """Prepare deployment package"""
        return Command(goto=END)
    
    async def continuity_check(self, state: FirstPrinciplesState) -> Command:
        """Check continuity of decisions"""
        return Command(goto="review_checkpoint")
    
    async def review_checkpoint(self, state: FirstPrinciplesState) -> Command:
        """Review and approval checkpoint"""
        return Command(goto=self._route_from_review(state))