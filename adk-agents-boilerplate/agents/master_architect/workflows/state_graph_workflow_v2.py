"""Enhanced StateGraph Workflow with User Control over Auto-filled Decisions"""

import asyncio
from typing import Dict, Any, Optional, List, TypedDict, Literal
from datetime import datetime
from langgraph.graph import StateGraph, END
from langgraph.graph.state import CompiledGraph
from langgraph.checkpoint import MemorySaver
from langgraph.types import Command
from agents.master_architect.models import AgentDesignSpec
from agents.master_architect.sub_agents.sub_agent_registry import SubAgentRegistry
from agents.master_architect.visualization.diagram_generator import DiagramGenerator
from agents.master_architect.validators.simulation_validator_v2 import SimulationValidatorV2
from agents.master_architect.generators.test_generator import TestGenerator
from agents.master_architect.generators.prompt_generator import PromptGenerator
from agents.master_architect.generators.code_generator import CodeGenerator
from agents.master_architect.generators.deployment_generator import DeploymentGenerator
import logging

logger = logging.getLogger(__name__)


class ArchitectBuildState(TypedDict):
    """Enhanced state for the architect build workflow with user control"""
    messages: List[Dict[str, str]]
    current_phase: str
    design_spec: Optional[AgentDesignSpec]
    design_decisions: List[Dict[str, Any]]  # Sacred continuity tracking
    user_approvals: Dict[str, bool]  # Track user approvals
    validation_errors: List[str]
    workflow_complete: bool
    sub_agent_results: Dict[str, Any]  # Store sub-agent outputs
    user_preferences: Dict[str, Any]  # User preferences for auto-fill
    auto_fill_proposals: Dict[str, Any]  # Proposed auto-filled values
    user_edits: Dict[str, Any]  # User's edits to proposals


class EnhancedStateGraphWorkflow:
    """Enhanced workflow with user control over auto-filled decisions"""
    
    def __init__(self):
        self.registry = SubAgentRegistry()
        self.validator = SimulationValidatorV2()
        self.diagram_generator = DiagramGenerator()
        self.test_generator = TestGenerator()
        self.prompt_generator = PromptGenerator()
        self.code_generator = CodeGenerator()
        self.deployment_generator = DeploymentGenerator()
        
        # Initialize workflow
        self.workflow = StateGraph(ArchitectBuildState)
        self._build_workflow()
        
        # Compile with memory
        memory = MemorySaver()
        self.graph = self.workflow.compile(checkpointer=memory)
    
    def _build_workflow(self):
        """Build the enhanced workflow graph"""
        
        # Add all nodes
        self.workflow.add_node("initiation", self.initiation)
        self.workflow.add_node("auto_fill_preference", self.auto_fill_preference)
        self.workflow.add_node("domain_setup", self.domain_setup)
        self.workflow.add_node("domain_review", self.domain_review)
        self.workflow.add_node("pipeline_design", self.pipeline_design)
        self.workflow.add_node("pipeline_review", self.pipeline_review)
        self.workflow.add_node("ethics_safety", self.ethics_safety)
        self.workflow.add_node("ethics_review", self.ethics_review)
        self.workflow.add_node("module_selection", self.module_selection)
        self.workflow.add_node("module_review", self.module_review)
        self.workflow.add_node("output_config", self.output_config)
        self.workflow.add_node("output_review", self.output_review)
        self.workflow.add_node("validation_testing", self.validation_testing)
        self.workflow.add_node("deployment_prep", self.deployment_prep)
        self.workflow.add_node("final_review", self.final_review)
        self.workflow.add_node("continuity_check", self.continuity_check)
        self.workflow.add_node("review_checkpoint", self.review_checkpoint)
        self.workflow.add_node("error_handler", self.error_handler)
        
        # Set entry point
        self.workflow.set_entry_point("initiation")
        
        # Add edges with enhanced control flow
        self.workflow.add_edge("initiation", "auto_fill_preference")
        self.workflow.add_edge("auto_fill_preference", "domain_setup")
        self.workflow.add_edge("domain_setup", "domain_review")
        self.workflow.add_edge("domain_review", "continuity_check")
        
        self.workflow.add_edge("pipeline_design", "pipeline_review")
        self.workflow.add_edge("pipeline_review", "continuity_check")
        
        self.workflow.add_edge("ethics_safety", "ethics_review")
        self.workflow.add_edge("ethics_review", "continuity_check")
        
        self.workflow.add_edge("module_selection", "module_review")
        self.workflow.add_edge("module_review", "continuity_check")
        
        self.workflow.add_edge("output_config", "output_review")
        self.workflow.add_edge("output_review", "continuity_check")
        
        self.workflow.add_edge("validation_testing", "continuity_check")
        self.workflow.add_edge("deployment_prep", "final_review")
        self.workflow.add_edge("final_review", END)
        
        # Add conditional routing from continuity check
        self.workflow.add_conditional_edges(
            "continuity_check",
            self._route_from_continuity,
            {
                "review": "review_checkpoint",
                "error": "error_handler"
            }
        )
        
        # Add conditional routing from review checkpoint
        self.workflow.add_conditional_edges(
            "review_checkpoint",
            self._route_from_review,
            {
                "domain_setup": "domain_setup",
                "pipeline_design": "pipeline_design",
                "ethics_safety": "ethics_safety",
                "module_selection": "module_selection",
                "output_config": "output_config",
                "validation_testing": "validation_testing",
                "deployment_prep": "deployment_prep",
                "error": "error_handler"
            }
        )
        
        # Error handler can route back to any phase
        self.workflow.add_conditional_edges(
            "error_handler",
            self._route_from_error,
            {
                "initiation": "initiation",
                "domain_setup": "domain_setup",
                "pipeline_design": "pipeline_design",
                "ethics_safety": "ethics_safety",
                "module_selection": "module_selection",
                "output_config": "output_config",
                "validation_testing": "validation_testing",
                "deployment_prep": "deployment_prep"
            }
        )
    
    async def auto_fill_preference(self, state: ArchitectBuildState) -> Command:
        """Ask user about auto-fill preferences"""
        
        preference_prompt = """🤖 **Auto-fill Preference**

I can help speed up the process by automatically analyzing and filling in domain-specific information.

**Would you like me to:**

1. 🚀 **Auto-fill with review** - I'll analyze and suggest values, then show you everything for review/editing
2. 📝 **Manual mode** - You'll provide all information yourself
3. 🔄 **Hybrid mode** - I'll suggest some values, you fill others

**For auto-fill, I can help with:**
- Domain-specific regulations and standards
- Common edge cases and failure scenarios
- Industry best practices
- Success metrics
- Recommended modules

Please choose your preference (1, 2, or 3):"""
        
        return Command(
            goto="domain_setup",
            update={
                "messages": [{"role": "assistant", "content": preference_prompt}],
                "user_preferences": {
                    "auto_fill_mode": "pending"  # Will be set based on user response
                }
            }
        )
    
    async def domain_setup(self, state: ArchitectBuildState) -> Command:
        """Enhanced domain setup with auto-fill control"""
        # Check user preference from last message
        last_message = state.get("messages", [])[-1].content if state.get("messages") else ""
        user_prefs = state.get("user_preferences", {})
        
        # Determine auto-fill mode if not set
        if user_prefs.get("auto_fill_mode") == "pending":
            if "1" in last_message or "auto-fill" in last_message.lower():
                user_prefs["auto_fill_mode"] = "auto_with_review"
            elif "2" in last_message or "manual" in last_message.lower():
                user_prefs["auto_fill_mode"] = "manual"
            elif "3" in last_message or "hybrid" in last_message.lower():
                user_prefs["auto_fill_mode"] = "hybrid"
        
        # Get user input for domain
        if not state.get("design_spec"):
            # Initialize design spec
            state["design_spec"] = AgentDesignSpec()
        
        # If auto-fill mode, use DomainAnalyzer
        if user_prefs.get("auto_fill_mode") in ["auto_with_review", "hybrid"]:
            domain_analyzer = self.registry.get_agent("domain_analyzer")
            
            # Run domain analysis
            analysis_result = await domain_analyzer.process(
                context={"phase": "domain_setup"},
                user_input=last_message,
                domain=state["design_spec"].domain
            )
            
            # Store auto-filled proposals
            state["auto_fill_proposals"] = {
                "domain_analysis": analysis_result.metadata,
                "regulations": analysis_result.metadata.get("regulations", []),
                "standards": analysis_result.metadata.get("standards", []),
                "edge_cases": analysis_result.metadata.get("edge_cases", []),
                "success_metrics": analysis_result.metadata.get("success_metrics", {})
            }
            
            # Move to review
            return Command(goto="domain_review", update=state)
        else:
            # Manual mode - ask questions
            manual_prompt = """📋 **Domain Setup - Manual Mode**

Please provide the following information:

1. **Domain**: What industry/domain is your agent for?
2. **Regulations**: What laws or regulations must it comply with?
3. **Standards**: What industry standards should it follow?
4. **Edge Cases**: What failure scenarios should it handle?
5. **Success Metrics**: How will you measure success?

Please provide your answers:"""
            
            return Command(
                goto="domain_setup",
                update={
                    "messages": [{"role": "assistant", "content": manual_prompt}]
                }
            )
    
    async def domain_review(self, state: ArchitectBuildState) -> Command:
        """Review and edit auto-filled domain information"""
        proposals = state.get("auto_fill_proposals", {})
        
        if not proposals:
            # No proposals to review, proceed
            return Command(goto="continuity_check")
        
        review_prompt = f"""📋 **Domain Analysis Review**

I've analyzed your requirements and auto-filled the following information. Please review and edit as needed:

**1. Domain**: {proposals.get('domain_analysis', {}).get('domain', 'Not specified')}

**2. Regulations**: 
{self._format_list(proposals.get('regulations', []))}

**3. Standards**:
{self._format_list(proposals.get('standards', []))}

**4. Edge Cases**:
{self._format_list(proposals.get('edge_cases', []))}

**5. Success Metrics**:
{self._format_dict(proposals.get('success_metrics', {}))}

**Would you like to:**
- ✅ **Accept all** - Use these values as-is
- ✏️ **Edit specific items** - Tell me what to change (e.g., "Change domain to healthcare")
- 🔄 **Replace all** - Provide your own values
- ➕ **Add more** - Keep these and add additional items

Please choose an option or provide specific edits:"""
        
        return Command(
            goto="domain_review",
            update={
                "messages": [{"role": "assistant", "content": review_prompt}],
                "current_phase": "domain_setup"
            }
        )
    
    async def pipeline_review(self, state: ArchitectBuildState) -> Command:
        """Review auto-filled pipeline design"""
        proposals = state.get("auto_fill_proposals", {}).get("pipeline", {})
        
        review_prompt = f"""🔧 **Pipeline Design Review**

Based on your domain and requirements, I've designed the following pipeline:

**Pattern**: {proposals.get('pattern', 'sequential')}
**State Management**: {proposals.get('state_management', 'stateful')}

**Pipeline Flow**:
{self._format_pipeline_flow(proposals.get('flow', []))}

**Error Handling**: {proposals.get('error_handling', 'standard')}

**Would you like to:**
- ✅ Accept this design
- ✏️ Modify specific aspects
- 🔄 Design from scratch
- 📊 See a visual diagram

Your choice:"""
        
        return Command(
            goto="pipeline_review",
            update={
                "messages": [{"role": "assistant", "content": review_prompt}]
            }
        )
    
    async def ethics_review(self, state: ArchitectBuildState) -> Command:
        """Review auto-filled ethical guidelines"""
        proposals = state.get("auto_fill_proposals", {}).get("ethics", {})
        
        review_prompt = f"""🛡️ **Ethical Framework Review**

I've configured the following ethical guidelines based on your domain:

**Tone**: {proposals.get('tone', 'professional')}
**Safety Level**: {proposals.get('safety_level', 'moderate')}

**Bias Monitoring**:
{self._format_list(proposals.get('bias_monitoring', []))}

**Compliance**:
{self._format_list(proposals.get('compliance', []))}

**Human Oversight**: {proposals.get('oversight', 'Daily reviews')}

**Would you like to:**
- ✅ Accept these settings
- ✏️ Adjust specific items
- 🔒 Make safety stricter
- 🔓 Make safety more relaxed

Your choice:"""
        
        return Command(
            goto="ethics_review",
            update={
                "messages": [{"role": "assistant", "content": review_prompt}]
            }
        )
    
    async def module_review(self, state: ArchitectBuildState) -> Command:
        """Review auto-selected modules"""
        proposals = state.get("auto_fill_proposals", {}).get("modules", [])
        
        review_prompt = f"""🧩 **Module Selection Review**

Based on your requirements, I've selected these modules:

**Core Modules**:
{self._format_module_list(proposals, 'core')}

**Specialized Modules**:
{self._format_module_list(proposals, 'specialized')}

**Performance Impact**: {self._calculate_performance_impact(proposals)}

**Would you like to:**
- ✅ Accept these modules
- ➕ Add more modules
- ➖ Remove some modules
- 🔄 See alternative recommendations

Your choice:"""
        
        return Command(
            goto="module_review",
            update={
                "messages": [{"role": "assistant", "content": review_prompt}]
            }
        )
    
    async def output_review(self, state: ArchitectBuildState) -> Command:
        """Review auto-configured output format"""
        proposals = state.get("auto_fill_proposals", {}).get("output", {})
        
        review_prompt = f"""📤 **Output Configuration Review**

I've configured the following output format:

**Format**: {proposals.get('format', 'conversational')}
**Features**: {', '.join(proposals.get('features', []))}
**Information Density**: {proposals.get('density', 'balanced')}

**Example Output**:
```
{proposals.get('example', 'Sample output will appear here')}
```

**Would you like to:**
- ✅ Accept this format
- ✏️ Modify the style
- 👁️ See more examples
- 🔄 Try a different format

Your choice:"""
        
        return Command(
            goto="output_review",
            update={
                "messages": [{"role": "assistant", "content": review_prompt}]
            }
        )
    
    async def final_review(self, state: ArchitectBuildState) -> Command:
        """Final review with option to edit any section"""
        spec = state.get("design_spec")
        
        final_summary = f"""🎯 **Final Agent Design Review**

Here's your complete agent design:

**1. Basic Information**
- Name: {spec.display_name}
- Domain: {spec.domain}
- Purpose: {spec.purpose}

**2. Pipeline**
- Pattern: {spec.pipeline_config.get('pattern')}
- Modules: {len(spec.selected_modules)}

**3. Ethics & Safety**
- Tone: {spec.ethical_guidelines.get('tone')}
- Safety: {spec.ethical_guidelines.get('safety_config', {}).get('level')}
- Bias Prevention: {"Enabled" if spec.selected_modules and 'bias_detector' in spec.selected_modules else "Standard"}

**4. Validation Results**
- Overall Score: {getattr(spec, 'validation_score', 'Pending')}
- Status: {"✅ PASSED" if spec.simulation_passed else "⚠️ Needs Review"}

**Options**:
1. 🚀 **Deploy** - Generate the complete agent package
2. ✏️ **Edit Section** - Modify any part (e.g., "Edit ethics")
3. 🔄 **Start Over** - Begin a new design
4. 💾 **Save Draft** - Save for later

Your choice:"""
        
        return Command(
            goto="deployment_prep",
            update={
                "messages": [{"role": "assistant", "content": final_summary}]
            }
        )
    
    # Helper methods
    def _format_list(self, items: List[str]) -> str:
        """Format a list for display"""
        if not items:
            return "- None specified"
        return "\n".join(f"- {item}" for item in items)
    
    def _format_dict(self, data: Dict[str, Any]) -> str:
        """Format a dictionary for display"""
        if not data:
            return "- None specified"
        return "\n".join(f"- {k}: {v}" for k, v in data.items())
    
    def _format_module_list(self, modules: List[Any], category: str) -> str:
        """Format module list by category"""
        filtered = [m for m in modules if m.get('category') == category]
        if not filtered:
            return "- None selected"
        return "\n".join(f"- {m['name']}: {m.get('description', '')}" for m in filtered)
    
    def _format_pipeline_flow(self, flow: List[str]) -> str:
        """Format pipeline flow visually"""
        if not flow:
            return "No flow defined"
        return " → ".join(flow)
    
    def _calculate_performance_impact(self, modules: List[Any]) -> str:
        """Calculate estimated performance impact"""
        total_latency = sum(m.get('latency', 0) for m in modules)
        if total_latency < 100:
            return "✅ Minimal (<100ms)"
        elif total_latency < 500:
            return "⚠️ Moderate (100-500ms)"
        else:
            return "❌ High (>500ms)"
    
    # Existing methods remain the same...
    async def initiation(self, state: ArchitectBuildState) -> Command:
        """Phase 1: Project initiation"""
        greeting = """🏗️ **Welcome to Master Architect V2.0**

I'll help you design a production-ready AI agent with built-in safety measures and best practices.

Let's start with the basics:
1. What type of agent would you like to create?
2. What primary problem will it solve?
3. Who are the target users?

You can also use quick mode: "quick: create a [type] agent for [purpose]"
"""
        
        return Command(
            goto="auto_fill_preference",
            update={
                "messages": [{"role": "assistant", "content": greeting}],
                "current_phase": "initiation",
                "design_spec": AgentDesignSpec()
            }
        )
    
    # Route methods
    def _route_from_continuity(self, state: ArchitectBuildState) -> str:
        """Route from continuity check"""
        if state.get("validation_errors"):
            return "error"
        return "review"
    
    def _route_from_review(self, state: ArchitectBuildState) -> str:
        """Enhanced routing from review checkpoint"""
        current = state.get("current_phase", "initiation")
        
        # Check if user wants to edit a specific section
        last_message = state.get("messages", [])[-1].content if state.get("messages") else ""
        
        # Handle edit requests
        if "edit" in last_message.lower():
            if "domain" in last_message.lower():
                return "domain_setup"
            elif "pipeline" in last_message.lower():
                return "pipeline_design"
            elif "ethics" in last_message.lower() or "safety" in last_message.lower():
                return "ethics_safety"
            elif "module" in last_message.lower():
                return "module_selection"
            elif "output" in last_message.lower():
                return "output_config"
        
        # Normal progression
        phase_order = [
            "initiation",
            "domain_setup", 
            "pipeline_design",
            "ethics_safety",
            "module_selection",
            "output_config",
            "validation_testing",
            "deployment_prep"
        ]
        
        try:
            current_idx = phase_order.index(current)
            if current_idx < len(phase_order) - 1:
                return phase_order[current_idx + 1]
        except ValueError:
            pass
        
        return "error"
    
    def _route_from_error(self, state: ArchitectBuildState) -> str:
        """Route from error handler"""
        return state.get("current_phase", "initiation")
    
    # Remaining phases with similar review capabilities...
    async def pipeline_design(self, state: ArchitectBuildState) -> Command:
        """Phase 3: Pipeline design with auto-fill option"""
        # Similar implementation with review step
        pass
    
    async def ethics_safety(self, state: ArchitectBuildState) -> Command:
        """Phase 4: Ethics and safety with auto-fill option"""
        # Similar implementation with review step
        pass
    
    async def module_selection(self, state: ArchitectBuildState) -> Command:
        """Phase 5: Module selection with auto-fill option"""
        # Similar implementation with review step
        pass
    
    async def output_config(self, state: ArchitectBuildState) -> Command:
        """Phase 6: Output configuration with auto-fill option"""
        # Similar implementation with review step
        pass
    
    async def validation_testing(self, state: ArchitectBuildState) -> Command:
        """Phase 7: Validation and testing"""
        # Run validation with results review
        pass
    
    async def deployment_prep(self, state: ArchitectBuildState) -> Command:
        """Phase 8: Deployment preparation"""
        # Generate deployment package with review
        pass
    
    async def continuity_check(self, state: ArchitectBuildState) -> Command:
        """Check sacred continuity with user override option"""
        # Check but allow user to override if needed
        pass
    
    async def review_checkpoint(self, state: ArchitectBuildState) -> Command:
        """Review checkpoint with edit capabilities"""
        # Enhanced review with section editing
        pass
    
    async def error_handler(self, state: ArchitectBuildState) -> Command:
        """Handle errors with recovery options"""
        # Provide recovery options
        pass