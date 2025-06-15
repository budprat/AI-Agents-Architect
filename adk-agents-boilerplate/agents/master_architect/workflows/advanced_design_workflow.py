"""Advanced design workflow with meta-patterns and AI-assisted design."""

from typing import Optional, List, Dict, Any, Tuple
from enum import Enum
import json
from agents.master_architect.models import (
    WorkflowStep, AgentDesignSpec, MasterArchitectResponse
)
from agents.master_architect.patterns.advanced_patterns import (
    AdvancedPatternLibrary, AgentPattern, AgentType
)
from agents.master_architect.modules.module_registry import ModuleRegistry
from agents.master_architect.workflows.enhanced_design_workflow import (
    EnhancedDesignWorkflow, DesignApproach
)


class AdvancedDesignApproach(Enum):
    """Extended design approaches for advanced patterns."""
    AI_ASSISTED = "ai_assisted"      # AI suggests patterns based on description
    META_DESIGN = "meta_design"      # Design agents that create agents
    HYBRID_PATTERN = "hybrid"        # Combine multiple patterns
    TEAM_DESIGN = "team"            # Design agent teams/hierarchies
    

class AdvancedDesignWorkflow(EnhancedDesignWorkflow):
    """Advanced workflow supporting meta-patterns and AI assistance."""
    
    def __init__(self):
        super().__init__()
        self.pattern_library = AdvancedPatternLibrary()  # Use advanced library
        self.selected_patterns: List[AgentPattern] = []  # Support multiple patterns
        
    async def start_design(self, approach: str, session_data: Dict[str, Any]) -> MasterArchitectResponse:
        """Start design with advanced approaches."""
        # Handle advanced approaches
        if approach in [a.value for a in AdvancedDesignApproach]:
            return await self._start_advanced_design(
                AdvancedDesignApproach(approach), 
                session_data
            )
        
        # Fall back to base approaches
        return await super().start_design(DesignApproach(approach), session_data)
    
    async def _start_advanced_design(
        self, 
        approach: AdvancedDesignApproach, 
        session_data: Dict[str, Any]
    ) -> MasterArchitectResponse:
        """Handle advanced design approaches."""
        if approach == AdvancedDesignApproach.AI_ASSISTED:
            return await self._start_ai_assisted_design(session_data)
        elif approach == AdvancedDesignApproach.META_DESIGN:
            return await self._start_meta_design(session_data)
        elif approach == AdvancedDesignApproach.HYBRID_PATTERN:
            return await self._start_hybrid_design(session_data)
        elif approach == AdvancedDesignApproach.TEAM_DESIGN:
            return await self._start_team_design(session_data)
            
    async def _start_ai_assisted_design(self, session_data: Dict[str, Any]) -> MasterArchitectResponse:
        """AI-powered pattern suggestion based on natural language."""
        message = "🤖 **AI-Assisted Agent Design**\n\n"
        message += "I'll analyze your requirements and suggest the best patterns.\n\n"
        message += "**Describe what you want your agent to do:**\n"
        message += "- What problem does it solve?\n"
        message += "- What are the main tasks?\n"
        message += "- Any specific requirements?\n\n"
        message += "Example: `I need an agent that monitors our systems, detects anomalies, "
        message += "and automatically creates tickets while notifying the on-call team`"
        
        session_data["workflow_step"] = "ai_requirements_gathering"
        
        return MasterArchitectResponse(
            message=message,
            needs_input=True,
            workflow_step="ai_requirements_gathering"
        )
        
    async def process_ai_requirements(
        self, 
        requirements: str, 
        session_data: Dict[str, Any]
    ) -> MasterArchitectResponse:
        """Process requirements and suggest patterns."""
        # Use pattern suggestion
        suggested_patterns = self.pattern_library.suggest_pattern(
            requirements, 
            session_data.get("requirements", {})
        )
        
        if not suggested_patterns:
            # If no patterns match, suggest custom design
            return await self._start_custom_design(session_data)
            
        message = "🎯 **Pattern Suggestions Based on Your Requirements**\n\n"
        message += f"I found {len(suggested_patterns)} patterns that match your needs:\n\n"
        
        for i, pattern in enumerate(suggested_patterns, 1):
            message += f"**{i}. {pattern.display_name}**\n"
            message += f"   *Why this fits:* {pattern.description}\n"
            message += f"   *Key capabilities:*\n"
            for capability in pattern.recommended_modules[:3]:
                message += f"   - {capability.replace('_', ' ').title()}\n"
            message += "\n"
            
        message += "**Options:**\n"
        message += "- Select a pattern (1-3)\n"
        message += "- 'combine' - Combine multiple patterns\n"
        message += "- 'custom' - Design from scratch\n"
        message += "- 'refine' - Refine requirements"
        
        session_data["suggested_patterns"] = suggested_patterns
        session_data["workflow_step"] = "ai_pattern_selection"
        
        return MasterArchitectResponse(
            message=message,
            needs_input=True,
            workflow_step="ai_pattern_selection",
            metadata={"patterns_suggested": len(suggested_patterns)}
        )
        
    async def _start_meta_design(self, session_data: Dict[str, Any]) -> MasterArchitectResponse:
        """Design agents that create other agents."""
        meta_patterns = self.pattern_library.get_meta_patterns()
        
        message = "🔮 **Meta-Agent Design Workshop**\n\n"
        message += "Let's create an agent that can design and deploy other agents!\n\n"
        message += "**Available Meta-Agent Patterns:**\n\n"
        
        for i, pattern in enumerate(meta_patterns, 1):
            message += f"**{i}. {pattern.display_name}**\n"
            message += f"   {pattern.description}\n"
            message += f"   *Capabilities:* "
            message += "Creates agents, monitors performance, adapts systems\n\n"
            
        message += "**Meta-Design Options:**\n"
        message += "1. **Agent Factory** - Creates agents on demand\n"
        message += "2. **Team Builder** - Designs and manages agent teams\n"
        message += "3. **Evolution Engine** - Agents that improve themselves\n"
        message += "4. **Pattern Generator** - Creates new agent patterns\n\n"
        message += "Select an option or describe your meta-agent vision:"
        
        session_data["workflow_step"] = "meta_design_selection"
        session_data["meta_patterns"] = meta_patterns
        
        return MasterArchitectResponse(
            message=message,
            needs_input=True,
            workflow_step="meta_design_selection"
        )
        
    async def _start_hybrid_design(self, session_data: Dict[str, Any]) -> MasterArchitectResponse:
        """Combine multiple patterns into a hybrid."""
        message = "🔄 **Hybrid Pattern Design**\n\n"
        message += "Create powerful agents by combining multiple patterns!\n\n"
        message += "**Step 1: Select Primary Pattern**\n"
        message += "(This will be the base architecture)\n\n"
        
        # Group patterns by category for easier selection
        categories = self.pattern_library.list_categories()
        
        for category in categories:
            patterns = self.pattern_library.get_patterns_by_category(category)
            if patterns:
                message += f"\n**{category.title()} Patterns:**\n"
                for pattern in patterns[:3]:  # Show top 3 per category
                    message += f"- {pattern.display_name}\n"
                    
        message += "\n**Enter primary pattern name** or describe what you need:"
        
        session_data["workflow_step"] = "hybrid_primary_selection"
        
        return MasterArchitectResponse(
            message=message,
            needs_input=True,
            workflow_step="hybrid_primary_selection"
        )
        
    async def _start_team_design(self, session_data: Dict[str, Any]) -> MasterArchitectResponse:
        """Design hierarchical agent teams."""
        message = "👥 **Agent Team Design Studio**\n\n"
        message += "Design a coordinated team of specialized agents!\n\n"
        message += "**Team Architecture Options:**\n\n"
        message += "1. **Flat Team** - Peer agents with a coordinator\n"
        message += "2. **Hierarchical** - Tree structure with managers\n"
        message += "3. **Matrix** - Cross-functional with dual reporting\n"
        message += "4. **Swarm** - Self-organizing collective\n\n"
        message += "**Describe your team needs:**\n"
        message += "- Team purpose and goals\n"
        message += "- Number of agents needed\n"
        message += "- Key specializations\n"
        message += "- Coordination requirements\n\n"
        message += "Example: `Customer service team with triage, technical support, "
        message += "billing, and escalation agents, coordinated by a router`"
        
        session_data["workflow_step"] = "team_requirements"
        
        return MasterArchitectResponse(
            message=message,
            needs_input=True,
            workflow_step="team_requirements"
        )
        
    async def process_team_requirements(
        self, 
        requirements: str, 
        session_data: Dict[str, Any]
    ) -> MasterArchitectResponse:
        """Process team requirements and design team structure."""
        # Parse team requirements
        team_spec = self._parse_team_requirements(requirements)
        
        message = "📋 **Team Structure Design**\n\n"
        message += f"Based on your requirements, here's the proposed team:\n\n"
        message += f"**Team Name:** {team_spec['name']}\n"
        message += f"**Architecture:** {team_spec['architecture']}\n"
        message += f"**Team Size:** {len(team_spec['agents'])} agents\n\n"
        message += "**Team Members:**\n"
        
        for i, agent in enumerate(team_spec['agents'], 1):
            message += f"\n{i}. **{agent['name']}**\n"
            message += f"   Role: {agent['role']}\n"
            message += f"   Pattern: {agent['pattern']}\n"
            message += f"   Reports to: {agent.get('reports_to', 'Coordinator')}\n"
            
        message += "\n**Coordination Strategy:**\n"
        message += f"- Communication: {team_spec['communication']}\n"
        message += f"- Decision Making: {team_spec['decision_making']}\n"
        message += f"- Load Balancing: {team_spec['load_balancing']}\n"
        
        message += "\n**Continue with:**\n"
        message += "- 'approve' - Build this team structure\n"
        message += "- 'modify' - Adjust team design\n"
        message += "- 'visualize' - See team diagram"
        
        session_data["team_spec"] = team_spec
        session_data["workflow_step"] = "team_approval"
        
        return MasterArchitectResponse(
            message=message,
            needs_input=True,
            workflow_step="team_approval",
            metadata={"team_size": len(team_spec['agents'])}
        )
        
    def _parse_team_requirements(self, requirements: str) -> Dict[str, Any]:
        """Parse natural language team requirements into team specification."""
        # This is a simplified parser - in production, use NLP
        team_spec = {
            "name": "Agent Team",
            "architecture": "hierarchical",
            "agents": [],
            "communication": "event-based",
            "decision_making": "coordinator-led",
            "load_balancing": "round-robin"
        }
        
        # Detect architecture type
        if "flat" in requirements.lower():
            team_spec["architecture"] = "flat"
        elif "matrix" in requirements.lower():
            team_spec["architecture"] = "matrix"
        elif "swarm" in requirements.lower():
            team_spec["architecture"] = "swarm"
            
        # Extract agent roles (simplified)
        common_roles = [
            ("triage", "router_dispatcher"),
            ("technical", "customer_service"),
            ("billing", "data_analyst"),
            ("escalation", "compliance_guardian"),
            ("support", "simple_conversational"),
            ("research", "research_assistant"),
            ("analysis", "data_analyst")
        ]
        
        for role_keyword, pattern_name in common_roles:
            if role_keyword in requirements.lower():
                pattern = self.pattern_library.get_pattern(pattern_name)
                if pattern:
                    team_spec["agents"].append({
                        "name": f"{role_keyword.title()} Agent",
                        "role": role_keyword,
                        "pattern": pattern.display_name,
                        "pattern_name": pattern_name
                    })
                    
        # Ensure we have a coordinator
        if team_spec["architecture"] != "swarm" and not any(
            a["role"] == "coordinator" for a in team_spec["agents"]
        ):
            coordinator_pattern = self.pattern_library.get_pattern("router_dispatcher")
            team_spec["agents"].insert(0, {
                "name": "Team Coordinator",
                "role": "coordinator", 
                "pattern": coordinator_pattern.display_name,
                "pattern_name": "router_dispatcher"
            })
            
        return team_spec
        
    async def visualize_team_structure(
        self, 
        team_spec: Dict[str, Any]
    ) -> str:
        """Generate ASCII visualization of team structure."""
        viz = "\n```\n"
        viz += f"Team: {team_spec['name']}\n"
        viz += "=" * 50 + "\n\n"
        
        if team_spec["architecture"] == "hierarchical":
            # Show tree structure
            coordinator = next(
                (a for a in team_spec["agents"] if a["role"] == "coordinator"), 
                None
            )
            if coordinator:
                viz += f"[{coordinator['name']}]\n"
                viz += "    |\n"
                for agent in team_spec["agents"]:
                    if agent["role"] != "coordinator":
                        viz += f"    +-- [{agent['name']}]\n"
                        
        elif team_spec["architecture"] == "flat":
            # Show peer structure
            viz += "[ Coordinator ]\n"
            viz += "      |\n"
            viz += "  +---+---+---+\n"
            viz += "  |   |   |   |\n"
            for i, agent in enumerate(team_spec["agents"][:4]):
                if i < len(team_spec["agents"]) - 1:
                    viz += f" [{agent['name'][:8]}...] "
                else:
                    viz += f" [{agent['name'][:8]}...]"
            viz += "\n"
            
        viz += "\n```"
        return viz
        
    async def process_hybrid_selection(
        self,
        primary_pattern: str,
        secondary_pattern: str,
        session_data: Dict[str, Any]
    ) -> MasterArchitectResponse:
        """Process hybrid pattern combination."""
        primary = self.pattern_library.search_patterns(primary_pattern)[0]
        secondary = self.pattern_library.search_patterns(secondary_pattern)[0]
        
        if not primary or not secondary:
            return MasterArchitectResponse(
                message="Could not find one or both patterns. Please try again.",
                needs_input=True,
                workflow_step="hybrid_primary_selection"
            )
            
        # Create hybrid pattern
        hybrid = self.pattern_library.combine_patterns(primary, secondary)
        session_data["hybrid_pattern"] = hybrid
        
        message = f"✨ **Hybrid Pattern Created!**\n\n"
        message += f"**Name:** {hybrid.display_name}\n"
        message += f"**Base Architecture:** {hybrid.base_type.value}\n\n"
        message += "**Combined Capabilities:**\n"
        
        # Show unique modules
        all_modules = set(hybrid.recommended_modules)
        for module in list(all_modules)[:8]:
            message += f"- {module.replace('_', ' ').title()}\n"
            
        message += f"\n**Workflow Stages:** {len(hybrid.workflow_stages)}\n"
        message += f"**Required Tools:** {len(hybrid.required_tools)}\n"
        
        message += "\n**Next Steps:**\n"
        message += "- Provide agent details (name, purpose, domain)\n"
        message += "- Configure hybrid behavior rules\n"
        message += "- Set integration priorities"
        
        session_data["workflow_step"] = "hybrid_configuration"
        
        return MasterArchitectResponse(
            message=message,
            needs_input=True,
            workflow_step="hybrid_configuration"
        )