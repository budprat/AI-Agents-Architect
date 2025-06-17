"""First Principles Enhanced StateGraph Workflow

Enhanced with v2.0 features:
- Dynamic question generation
- Identity and cultural requirement capture
- Confidence scoring
- Visual progress tracking
"""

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
    
    # V2.0 enhancements
    confidence_scores: Dict[str, float]
    cultural_requirements: Optional[Dict[str, Any]]
    identity_requirements: Optional[Dict[str, Any]]
    visual_progress: Optional[Dict[str, Any]]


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
        """Enhanced discovery with identity and cultural elements"""
        
        depth = state.get("analysis_depth", "standard")
        phase = "problem_understanding"
        
        # Get questions for current phase
        if phase not in state.get("discovery_questions", {}):
            questions = self._get_discovery_questions(phase, depth)
            
            # Add identity and cultural discovery questions if depth allows
            if depth in ["standard", "deep"]:
                questions.extend(self._get_identity_questions())
            
            state["discovery_questions"][phase] = questions
            
            # Present first question with progress
            progress = self._generate_progress_indicator(state)
            question_prompt = f"""📋 **Use Case Discovery - {phase.replace('_', ' ').title()}**

{progress}

{questions[0]['question']}

{questions[0].get('examples', '')}

💡 **Why this matters**: {questions[0].get('rationale', 'This helps me understand your specific needs')}"""
            
            return Command(
                goto="use_case_discovery",
                update={
                    "messages": [{"role": "assistant", "content": question_prompt}],
                    "discovery_questions": state["discovery_questions"],
                    "visual_progress": {"current": 1, "total": len(questions)}
                }
            )
        
        # Process response and check for cultural/identity indicators
        cultural_reqs = await self._detect_cultural_requirements(state)
        identity_reqs = await self._detect_identity_requirements(state)
        
        # Store discoveries
        state["cultural_requirements"] = cultural_reqs
        state["identity_requirements"] = identity_reqs
        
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
    
    async def output_design(self, state: FirstPrinciplesState) -> Command:
        """Design output format based on use case"""
        
        analysis = state.get("use_case_analysis")
        discoveries = state.get("domain_discoveries", {})
        
        # Import the new designer
        from agents.master_architect.designers.output_format_designer import OutputFormatDesigner
        designer = OutputFormatDesigner()
        
        # Design output from first principles
        output_design = await designer.design_from_first_principles(
            use_case_analysis=analysis,
            domain_requirements=discoveries
        )
        
        output_prompt = f"""📤 **Output Format Design (Derived from Use Case)**

Based on who will use your agent and how, I've designed:

**Primary Format**: {output_design.primary_format}
- Chosen because: {output_design.design_rationale.get('format_decisions', '')}

**Audience-Specific Formats**:
{self._format_audience_formats(output_design.information_architecture)}

**Delivery Patterns**:
{self._format_delivery_patterns(output_design.delivery_patterns)}

**Progressive Disclosure**:
{self._format_progressive_disclosure(output_design.progressive_disclosure)}

**Accessibility Features**:
{self._format_items(output_design.accessibility_features[:5])}

**Example Output**:
```
{list(output_design.example_outputs.values())[0] if output_design.example_outputs else 'No example available'}
```

This output design is specifically tailored to your use case needs.

Ready to proceed with validation?"""
        
        # Lock output design
        design_decision = {
            "phase": "output_design",
            "timestamp": datetime.utcnow().isoformat(),
            "decisions": {
                "primary_format": output_design.primary_format,
                "delivery_patterns": len(output_design.delivery_patterns),
                "accessibility_features": len(output_design.accessibility_features),
                "audience_specific": True
            },
            "locked": True,
            "rationale": "Output format derived from consumer analysis"
        }
        
        return Command(
            goto="continuity_check",
            update={
                "messages": [{"role": "assistant", "content": output_prompt}],
                "design_decisions": state.get("design_decisions", []) + [design_decision],
                "current_phase": "output_design"
            }
        )
    
    async def validation_testing(self, state: FirstPrinciplesState) -> Command:
        """Validate against original use case requirements"""
        
        analysis = state.get("use_case_analysis")
        discoveries = state.get("domain_discoveries", {})
        
        # Build agent spec from state
        spec = await self._build_agent_spec(state)
        
        # Import the new validator
        from agents.master_architect.validators.use_case_validator import UseCaseValidator
        validator = UseCaseValidator()
        
        # Validate against use case
        validation_result = await validator.validate_against_use_case(
            spec=spec,
            use_case_analysis=analysis,
            domain_requirements=discoveries
        )
        
        validation_prompt = f"""🧪 **Use Case Validation Results**

**Overall Compliance**: {validation_result.overall_compliance:.1%}

**Requirement Coverage**:
{self._format_requirement_coverage(validation_result.requirement_coverage)}

**Key Findings**:
{self._format_validation_findings(validation_result)}

**Unmet Requirements** ({len(validation_result.unmet_requirements)}):
{self._format_items(validation_result.unmet_requirements[:5]) if validation_result.unmet_requirements else '✅ All requirements met'}

**Over-Engineering Detected** ({len(validation_result.exceeded_requirements)}):
{self._format_items(validation_result.exceeded_requirements) if validation_result.exceeded_requirements else '✅ No unnecessary complexity'}

**Recommendations**:
{self._format_items(validation_result.recommendations[:5]) if validation_result.recommendations else '✅ Design meets all requirements'}

This validation is based on your specific use case, not generic tests.

{self._get_validation_decision_prompt(validation_result)}"""
        
        return Command(
            goto="continuity_check",
            update={
                "messages": [{"role": "assistant", "content": validation_prompt}],
                "validation_result": validation_result,
                "current_phase": "validation_testing"
            }
        )
    
    async def deployment_prep(self, state: FirstPrinciplesState) -> Command:
        """Prepare deployment package"""
        
        deployment_prompt = f"""📦 **Deployment Package Ready**

Your agent has been designed from first principles:

**Problem Solved**: {state.get('use_case_analysis').problem_statement}

**Key Design Decisions**:
{self._format_design_summary(state.get('design_decisions', []))}

**Validation Status**: {self._get_validation_status(state.get('validation_result'))}

**Unique Aspects** (derived from your use case):
{self._format_unique_aspects(state)}

**Next Steps**:
1. Review the generated code
2. Test with your actual users
3. Monitor against original success criteria
4. Iterate based on real-world feedback

Your agent is optimized specifically for your use case, not generic patterns.

Ready to generate the final package?"""
        
        return Command(
            goto=END,
            update={
                "messages": [{"role": "assistant", "content": deployment_prompt}],
                "workflow_complete": True
            }
        )
    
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
    
    async def continuity_check(self, state: FirstPrinciplesState) -> Command:
        """Check continuity of decisions"""
        return Command(goto="review_checkpoint")
    
    async def review_checkpoint(self, state: FirstPrinciplesState) -> Command:
        """Review and approval checkpoint"""
        return Command(goto=self._route_from_review(state))
    
    # Additional helper methods for output design and validation
    
    def _format_audience_formats(self, info_architecture: Dict[str, Any]) -> str:
        """Format audience-specific output formats"""
        if not info_architecture:
            return "• Standard format for all users"
        
        output = ""
        if "hierarchy" in info_architecture:
            for level, items in info_architecture["hierarchy"].items():
                if items:
                    output += f"• **{level.title()}**: {', '.join(items[:3])}\n"
        
        return output or "• Unified format design"
    
    def _format_delivery_patterns(self, patterns: List[Dict[str, Any]]) -> str:
        """Format delivery patterns"""
        if not patterns:
            return "• Standard request-response delivery"
        
        output = ""
        for pattern in patterns[:3]:
            output += f"• **{pattern.get('type', 'Unknown').title()}**: "
            output += f"{', '.join(pattern.get('outputs', [])[:2])}\n"
        
        return output
    
    def _format_progressive_disclosure(self, progressive: Dict[str, Any]) -> str:
        """Format progressive disclosure strategy"""
        if not progressive or "levels" not in progressive:
            return "• Single-level information display"
        
        output = ""
        for level in progressive["levels"][:3]:
            output += f"• **{level.get('level', 'Level')}**: "
            output += f"{level.get('format', 'standard')} view\n"
        
        return output
    
    def _format_requirement_coverage(self, coverage: Dict[str, bool]) -> str:
        """Format requirement coverage results"""
        total = len(coverage)
        met = sum(1 for v in coverage.values() if v)
        
        output = f"**{met}/{total} requirements met** ({met/total*100:.0f}%)\n\n"
        
        # Group by type
        by_type = {}
        for req, is_met in coverage.items():
            req_type = req.split("_")[0]
            if req_type not in by_type:
                by_type[req_type] = {"met": 0, "total": 0}
            by_type[req_type]["total"] += 1
            if is_met:
                by_type[req_type]["met"] += 1
        
        for req_type, counts in by_type.items():
            emoji = "✅" if counts["met"] == counts["total"] else "⚠️"
            output += f"{emoji} **{req_type.title()}**: {counts['met']}/{counts['total']}\n"
        
        return output
    
    def _format_validation_findings(self, result) -> str:
        """Format key validation findings"""
        findings = []
        
        if hasattr(result, 'scenario_results'):
            passed = sum(1 for r in result.scenario_results if r.get("passed"))
            total = len(result.scenario_results)
            findings.append(f"Scenarios: {passed}/{total} passed")
        
        if hasattr(result, 'detailed_report') and result.detailed_report:
            report = result.detailed_report
            if "summary" in report and "critical_failures" in report["summary"]:
                critical = len(report["summary"]["critical_failures"])
                if critical > 0:
                    findings.append(f"⚠️ {critical} critical failures")
        
        return "\n".join(f"• {finding}" for finding in findings) or "• All validations passed"
    
    def _get_validation_decision_prompt(self, result) -> str:
        """Get appropriate prompt based on validation results"""
        if result.overall_compliance >= 0.9:
            return "\n✅ **Excellent compliance!** Ready to proceed to deployment?"
        elif result.overall_compliance >= 0.7:
            return "\n⚠️ **Good compliance with some gaps.** Would you like to address the recommendations before proceeding?"
        else:
            return "\n❌ **Significant gaps detected.** We should address the critical issues. Would you like me to help fix them?"
    
    def _format_design_summary(self, decisions: List[Dict[str, Any]]) -> str:
        """Format summary of design decisions"""
        if not decisions:
            return "No decisions recorded"
        
        output = ""
        for decision in decisions[:5]:  # Top 5 decisions
            phase = decision.get("phase", "unknown").replace("_", " ").title()
            output += f"• **{phase}**: "
            
            # Extract key decision info
            dec_data = decision.get("decisions", {})
            if isinstance(dec_data, dict):
                key_info = list(dec_data.items())[:2]
                output += ", ".join(f"{k}={v}" for k, v in key_info)
            else:
                output += str(dec_data)[:50]
            
            output += "\n"
        
        return output
    
    def _get_validation_status(self, result) -> str:
        """Get validation status summary"""
        if not result:
            return "Not validated"
        
        compliance = getattr(result, 'overall_compliance', 0)
        if compliance >= 0.9:
            return f"✅ Excellent ({compliance:.0%})"
        elif compliance >= 0.7:
            return f"⚠️ Good ({compliance:.0%})"
        else:
            return f"❌ Needs improvement ({compliance:.0%})"
    
    def _format_unique_aspects(self, state: FirstPrinciplesState) -> str:
        """Format unique aspects derived from use case"""
        aspects = []
        
        # From use case analysis
        if state.get("use_case_analysis"):
            analysis = state["use_case_analysis"]
            if hasattr(analysis, 'hard_constraints') and analysis.hard_constraints:
                aspects.append(f"Optimized for: {', '.join(analysis.hard_constraints[:2])}")
        
        # From domain discoveries
        if state.get("domain_discoveries"):
            discoveries = state["domain_discoveries"]
            if "edge_cases" in discoveries and len(discoveries["edge_cases"]) > 5:
                aspects.append(f"Handles {len(discoveries['edge_cases'])} specific edge cases")
        
        # From pipeline
        if state.get("logical_pipeline"):
            pipeline = state["logical_pipeline"]
            if pipeline.get("pattern") != "sequential":
                aspects.append(f"Custom {pipeline['pattern']} architecture")
        
        return "\n".join(f"• {aspect}" for aspect in aspects) or "• Tailored to your specific requirements"
    
    async def _build_agent_spec(self, state: FirstPrinciplesState) -> Any:
        """Build agent spec from workflow state"""
        from agents.master_architect.models import AgentDesignSpec
        
        analysis = state.get("use_case_analysis")
        
        # Extract decisions
        decisions = state.get("design_decisions", [])
        domain_decision = next((d for d in decisions if d["phase"] == "domain_discovery"), {})
        pipeline_decision = next((d for d in decisions if d["phase"] == "pipeline_construction"), {})
        output_decision = next((d for d in decisions if d["phase"] == "output_design"), {})
        
        spec = AgentDesignSpec(
            name=f"{state.get('domain', 'custom')}_agent",
            domain=state.get("domain", "general"),
            purpose=analysis.problem_statement if analysis else "",
            target_users=analysis.primary_users if analysis else [],
            domain_config=state.get("domain_discoveries", {}),
            pipeline_config={
                "pattern": pipeline_decision.get("decisions", {}).get("pattern", "sequential")
            },
            output_format=output_decision.get("decisions", {}),
            selected_modules=state.get("selected_modules", [])
        )
        
        return spec
    
    # V2.0 Enhancement Methods
    
    def _get_identity_questions(self) -> List[Dict[str, str]]:
        """Get identity and cultural discovery questions"""
        return [
            {
                "question": "Does your agent need a specific personality or cultural identity (like 'AI Jugaad Nomad')?",
                "rationale": "Rich personalities can make agents more engaging and memorable",
                "examples": "Examples: Professional mentor, Creative companion, Cultural philosopher"
            },
            {
                "question": "Should your agent have different operational modes or behavioral styles?",
                "rationale": "Multi-mode agents can adapt to different contexts and user needs",
                "examples": "Examples: Teaching mode vs execution mode, Formal vs casual style"
            }
        ]
    
    def _generate_progress_indicator(self, state: FirstPrinciplesState) -> str:
        """Generate visual progress indicator"""
        progress = state.get("visual_progress", {})
        current = progress.get("current", 0)
        total = progress.get("total", 10)
        
        filled = "█" * current
        empty = "░" * (total - current)
        percentage = (current / total * 100) if total > 0 else 0
        
        return f"Progress: [{filled}{empty}] {percentage:.0f}%"
    
    async def _detect_cultural_requirements(self, state: FirstPrinciplesState) -> Dict[str, Any]:
        """Detect cultural elements in user responses"""
        cultural_indicators = ["philosophy", "culture", "values", "mindset", "jugaad", "kaizen"]
        detected = {"has_cultural_elements": False, "elements": []}
        
        # Search user responses
        for response in state.get("user_responses", {}).values():
            response_lower = response.lower()
            for indicator in cultural_indicators:
                if indicator in response_lower:
                    detected["has_cultural_elements"] = True
                    detected["elements"].append(indicator)
        
        return detected
    
    async def _detect_identity_requirements(self, state: FirstPrinciplesState) -> Dict[str, Any]:
        """Detect identity requirements in user responses"""
        identity_indicators = ["personality", "character", "identity", "persona", "style"]
        detected = {"needs_identity": False, "traits": []}
        
        # Search user responses
        for response in state.get("user_responses", {}).values():
            response_lower = response.lower()
            for indicator in identity_indicators:
                if indicator in response_lower:
                    detected["needs_identity"] = True
                    # Extract mentioned traits
                    if "friendly" in response_lower:
                        detected["traits"].append("friendly")
                    if "professional" in response_lower:
                        detected["traits"].append("professional")
                    if "creative" in response_lower:
                        detected["traits"].append("creative")
        
        return detected
    
    def _calculate_confidence(self, state: FirstPrinciplesState, area: str) -> float:
        """Calculate confidence score for a specific area"""
        base_confidence = 0.7
        
        # Adjust based on information completeness
        if area == "discovery":
            responses = len(state.get("user_responses", {}))
            base_confidence += min(0.3, responses * 0.05)
        elif area == "cultural":
            if state.get("cultural_requirements", {}).get("elements"):
                base_confidence = 0.85
        elif area == "identity":
            if state.get("identity_requirements", {}).get("traits"):
                base_confidence = 0.8
        
        return min(1.0, base_confidence)