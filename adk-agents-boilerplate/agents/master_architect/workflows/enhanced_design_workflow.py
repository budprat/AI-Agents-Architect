"""Enhanced design workflow with pattern-based approach."""

from typing import Optional, List, Dict, Any
from enum import Enum
from agents.master_architect.models import (
    WorkflowStep, AgentDesignSpec, MasterArchitectResponse
)
from agents.master_architect.patterns.agent_patterns import (
    PatternLibrary, AgentPattern, AgentType
)
from agents.master_architect.modules.module_registry import ModuleRegistry


class DesignApproach(Enum):
    """Different approaches to agent design."""
    GUIDED = "guided"           # Original 8-step process
    PATTERN_BASED = "pattern"   # Start with pattern selection
    FROM_EXAMPLE = "example"    # Clone and modify
    CUSTOM = "custom"          # Advanced direct design


class EnhancedDesignWorkflow:
    """Enhanced workflow supporting multiple design approaches."""
    
    def __init__(self):
        self.pattern_library = PatternLibrary()
        self.module_registry = ModuleRegistry()
        self.current_approach: Optional[DesignApproach] = None
        self.selected_pattern: Optional[AgentPattern] = None
    
    async def start_design(self, approach: DesignApproach, session_data: Dict[str, Any]) -> MasterArchitectResponse:
        """Start the design process with selected approach."""
        self.current_approach = approach
        session_data["design_approach"] = approach.value
        
        if approach == DesignApproach.PATTERN_BASED:
            return await self._start_pattern_based_design(session_data)
        elif approach == DesignApproach.GUIDED:
            return await self._start_guided_design(session_data)
        elif approach == DesignApproach.FROM_EXAMPLE:
            return await self._start_example_based_design(session_data)
        else:
            return await self._start_custom_design(session_data)
    
    async def _start_pattern_based_design(self, session_data: Dict[str, Any]) -> MasterArchitectResponse:
        """Start with pattern selection."""
        categories = self.pattern_library.list_categories()
        patterns_by_category = {}
        
        for category in categories:
            patterns = self.pattern_library.get_patterns_by_category(category)
            patterns_by_category[category] = patterns
        
        message = "🎯 **Welcome to Pattern-Based Agent Design!**\n\n"
        message += "I'll help you create an agent by starting with a proven pattern.\n\n"
        message += "**Available Agent Patterns:**\n\n"
        
        pattern_index = 1
        pattern_map = {}
        
        for category, patterns in patterns_by_category.items():
            message += f"\n**{category.title()} Agents:**\n"
            for pattern in patterns:
                message += f"{pattern_index}. **{pattern.display_name}**\n"
                message += f"   {pattern.description}\n"
                message += f"   Examples: {', '.join(pattern.example_uses[:2])}\n"
                pattern_map[pattern_index] = pattern
                pattern_index += 1
        
        message += "\n**Select a pattern by number**, or type 'custom' for advanced design:"
        
        session_data["pattern_map"] = pattern_map
        session_data["workflow_step"] = "pattern_selection"
        
        return MasterArchitectResponse(
            message=message,
            needs_input=True,
            workflow_step="pattern_selection",
            metadata={"available_patterns": len(pattern_map)}
        )
    
    async def process_pattern_selection(self, user_input: str, session_data: Dict[str, Any]) -> MasterArchitectResponse:
        """Process pattern selection."""
        pattern_map = session_data.get("pattern_map", {})
        
        if user_input.lower() == "custom":
            return await self._start_custom_design(session_data)
        
        try:
            selection = int(user_input.strip())
            if selection in pattern_map:
                selected_pattern = pattern_map[selection]
                self.selected_pattern = selected_pattern
                session_data["selected_pattern"] = selected_pattern.name
                
                # Initialize design spec with pattern defaults
                spec = session_data.get("design_spec", AgentDesignSpec(
                    name="", display_name="", description="", domain="", purpose=""
                ))
                spec.agent_type = selected_pattern.base_type.value
                spec.base_pattern = selected_pattern.name
                session_data["design_spec"] = spec
                
                return await self._customize_pattern(selected_pattern, session_data)
            else:
                return MasterArchitectResponse(
                    message=f"Invalid selection. Please choose a number between 1 and {len(pattern_map)}.",
                    needs_input=True,
                    workflow_step="pattern_selection"
                )
        except ValueError:
            # Try searching for pattern by name
            results = self.pattern_library.search_patterns(user_input)
            if results:
                selected_pattern = results[0]
                self.selected_pattern = selected_pattern
                session_data["selected_pattern"] = selected_pattern.name
                return await self._customize_pattern(selected_pattern, session_data)
            else:
                return MasterArchitectResponse(
                    message="Pattern not found. Please select by number or type 'custom'.",
                    needs_input=True,
                    workflow_step="pattern_selection"
                )
    
    async def _customize_pattern(self, pattern: AgentPattern, session_data: Dict[str, Any]) -> MasterArchitectResponse:
        """Customize the selected pattern."""
        spec = session_data.get("design_spec")
        
        message = f"✅ **Selected Pattern: {pattern.display_name}**\n\n"
        message += f"Base Type: `{pattern.base_type.value}`\n"
        
        if pattern.workflow_stages:
            message += f"Workflow Stages: {' → '.join(pattern.workflow_stages)}\n"
        
        if pattern.recommended_modules:
            message += f"Recommended Modules: {', '.join(pattern.recommended_modules)}\n"
        
        message += "\n**Now let's customize your agent:**\n\n"
        message += "Please provide:\n"
        message += "1. **Agent Name** (e.g., 'customer_support_bot')\n"
        message += "2. **Display Name** (e.g., 'Customer Support Assistant')\n"
        message += "3. **Primary Domain** (e.g., 'e-commerce', 'healthcare', 'education')\n"
        message += "4. **Specific Purpose** (what will this agent do?)\n"
        
        if pattern.requires_sub_agents:
            message += "5. **Sub-agents needed** (e.g., 'greeting, support, escalation')\n"
        
        message += "\nExample: `support_bot, Customer Support Bot, e-commerce, Handle product inquiries and order issues`"
        
        session_data["workflow_step"] = "pattern_customization"
        
        return MasterArchitectResponse(
            message=message,
            needs_input=True,
            workflow_step="pattern_customization"
        )
    
    async def _get_compatible_modules(self, pattern: AgentPattern) -> List[str]:
        """Get modules compatible with the selected pattern."""
        all_modules = self.module_registry.list_all_modules()
        compatible = []
        
        # Start with recommended modules
        for module_name in pattern.recommended_modules:
            module = next((m for m in all_modules if m.name == module_name), None)
            if module:
                compatible.append(module)
        
        # Add other compatible modules based on agent type
        if pattern.base_type == AgentType.LLM_AGENT:
            # LLM agents can use most modules
            compatible.extend([m for m in all_modules if m.name not in pattern.recommended_modules])
        elif pattern.base_type in [AgentType.SEQUENTIAL_AGENT, AgentType.PARALLEL_AGENT]:
            # Workflow agents need workflow-compatible modules
            workflow_compatible = ["workflow_orchestration", "data_validation_module", 
                                 "analytics_module", "conditional_logic"]
            compatible.extend([m for m in all_modules 
                             if m.name in workflow_compatible and m not in compatible])
        
        return compatible
    
    async def _start_guided_design(self, session_data: Dict[str, Any]) -> MasterArchitectResponse:
        """Start the original 8-step guided design."""
        # This would call the original workflow
        message = "🚀 **Welcome to Guided Agent Design!**\n\n"
        message += "I'll walk you through 8 steps to create your custom agent.\n\n"
        message += "**Step 1: Project Initiation**\n\n"
        message += "Let's start with the basics. Please tell me:\n"
        message += "1. What domain will your agent work in?\n"
        message += "2. What is its primary purpose?\n"
        message += "3. Who are the target users?\n"
        message += "4. Do you need ethical guardrails?\n\n"
        message += "Example: `I want a customer service agent for tech support, targeting enterprise users, with ethical guardrails`"
        
        session_data["workflow_step"] = WorkflowStep.PROJECT_INITIATION.value
        
        return MasterArchitectResponse(
            message=message,
            needs_input=True,
            workflow_step=WorkflowStep.PROJECT_INITIATION
        )
    
    async def _start_example_based_design(self, session_data: Dict[str, Any]) -> MasterArchitectResponse:
        """Start by selecting an example to clone and modify."""
        message = "📋 **Example-Based Agent Design**\n\n"
        message += "Start with an existing agent and modify it:\n\n"
        
        # List some example agents
        examples = [
            ("Weather Agent", "Simple tool-based agent for weather queries"),
            ("Research Assistant", "Multi-stage research with web search"),
            ("Customer Service", "Router with specialized sub-agents"),
            ("Code Helper", "Programming assistant with code execution"),
            ("Data Analyst", "SQL and visualization tools")
        ]
        
        for i, (name, desc) in enumerate(examples, 1):
            message += f"{i}. **{name}**: {desc}\n"
        
        message += "\nSelect an example to start with:"
        
        session_data["workflow_step"] = "example_selection"
        session_data["examples"] = examples
        
        return MasterArchitectResponse(
            message=message,
            needs_input=True,
            workflow_step="example_selection"
        )
    
    async def _start_custom_design(self, session_data: Dict[str, Any]) -> MasterArchitectResponse:
        """Start custom design for advanced users."""
        message = "🛠️ **Custom Agent Design (Advanced)**\n\n"
        message += "You have full control over the agent architecture.\n\n"
        message += "**Choose your base agent type:**\n"
        message += "1. `LlmAgent` - LLM-powered conversational agent\n"
        message += "2. `SequentialAgent` - Step-by-step workflow\n"
        message += "3. `ParallelAgent` - Concurrent execution\n"
        message += "4. `LoopAgent` - Iterative processing\n"
        message += "5. `BaseAgent` - Custom implementation\n\n"
        message += "**Provide your agent specification:**\n"
        message += "```python\n"
        message += "{\n"
        message += '    "agent_type": "LlmAgent",\n'
        message += '    "name": "my_agent",\n'
        message += '    "model": "gemini-2.0-flash",\n'
        message += '    "modules": ["memory_module", "analytics_module"],\n'
        message += '    "tools": ["web_search", "code_executor"],\n'
        message += '    "sub_agents": []  # If applicable\n'
        message += "}\n"
        message += "```"
        
        session_data["workflow_step"] = "custom_specification"
        
        return MasterArchitectResponse(
            message=message,
            needs_input=True,
            workflow_step="custom_specification"
        )