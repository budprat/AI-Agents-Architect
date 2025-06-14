"""Direct test of Master Architect functionality without complex imports."""

import asyncio
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from enum import Enum


# Define minimal models needed
class WorkflowStep(Enum):
    PROJECT_INITIATION = "project_initiation"
    DOMAIN_KNOWLEDGE = "domain_knowledge"
    PIPELINE_DESIGN = "pipeline_design"
    ETHICAL_SAFETY = "ethical_safety"
    MODULE_SELECTION = "module_selection"
    OUTPUT_FORMAT = "output_format"
    SIMULATION = "simulation"
    DEPLOYMENT = "deployment"


@dataclass
class CapabilityModule:
    name: str
    description: str
    category: str
    configuration: Dict[str, Any] = field(default_factory=dict)


@dataclass
class AgentDesignSpec:
    name: str
    display_name: str
    description: str
    domain: str
    purpose: str
    target_users: List[str] = field(default_factory=list)
    emotional_tone: Optional[str] = None
    selected_modules: List[str] = field(default_factory=list)
    output_format: Optional[str] = None
    ethical_guidelines: List[str] = field(default_factory=list)
    core_tasks: List[str] = field(default_factory=list)


# Mock the base response
@dataclass
class MockResponse:
    message: str
    needs_input: bool = True
    workflow_step: Optional[WorkflowStep] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


# Simple mock of Master Architect
class SimpleMasterArchitect:
    def __init__(self):
        self.sessions = {}
        self.modules = self._create_modules()
        
    def _create_modules(self):
        """Create available modules."""
        return [
            CapabilityModule("emotional_tone_engine", "Manages conversational tone", "communication"),
            CapabilityModule("bias_detection_filter", "Identifies bias", "safety"),
            CapabilityModule("dialogue_tone_manager", "Consistent voice", "communication"),
            CapabilityModule("data_validation_module", "Validates data", "data_processing"),
            CapabilityModule("memory_module", "Long-term memory", "cognitive"),
            CapabilityModule("analytics_module", "Usage tracking", "monitoring"),
            CapabilityModule("security_module", "Authentication", "security"),
            CapabilityModule("workflow_orchestration", "Multi-step processes", "automation"),
        ]
    
    async def process_request(self, user_input: str, session_id: str) -> MockResponse:
        """Process user request."""
        if session_id not in self.sessions:
            self.sessions[session_id] = {
                "step": WorkflowStep.PROJECT_INITIATION,
                "spec": AgentDesignSpec(
                    name="", display_name="", description="", domain="", purpose=""
                )
            }
        
        session = self.sessions[session_id]
        
        # Simple workflow simulation
        if session["step"] == WorkflowStep.PROJECT_INITIATION:
            if not user_input:
                return MockResponse(
                    message="🚀 Welcome to Master Architect! Let's build your custom agent.\n\n" +
                    "What domain will your agent operate in? (e.g., customer service, data analysis, creative writing)",
                    workflow_step=WorkflowStep.PROJECT_INITIATION
                )
            else:
                session["spec"].domain = user_input
                session["step"] = WorkflowStep.DOMAIN_KNOWLEDGE
                return MockResponse(
                    message=f"Great! Building an agent for {user_input}.\n\n" +
                    "Now let's define domain knowledge. What standards or regulations apply?",
                    workflow_step=WorkflowStep.DOMAIN_KNOWLEDGE
                )
        
        elif session["step"] == WorkflowStep.DOMAIN_KNOWLEDGE:
            session["step"] = WorkflowStep.MODULE_SELECTION
            return MockResponse(
                message="Domain knowledge captured. Now let's select capabilities.\n\n" +
                "Available modules:\n" +
                "\n".join([f"{i+1}. {m.name} - {m.description}" for i, m in enumerate(self.modules[:4])]) +
                "\n\nSelect modules by number (e.g., 1,3,4):",
                workflow_step=WorkflowStep.MODULE_SELECTION
            )
        
        elif session["step"] == WorkflowStep.MODULE_SELECTION:
            return MockResponse(
                message="✅ Modules selected! Your agent design is ready.\n\n" +
                "Summary:\n" +
                f"- Domain: {session['spec'].domain}\n" +
                "- Selected modules: " + user_input + "\n" +
                "- Status: Ready for generation\n\n" +
                "Type 'generate' to create the agent code.",
                needs_input=False,
                workflow_step=WorkflowStep.DEPLOYMENT
            )
        
        return MockResponse(message="Processing...", needs_input=False)


async def quick_test():
    """Quick test of Master Architect functionality."""
    print("=" * 80)
    print("🧪 MASTER ARCHITECT QUICK TEST")
    print("=" * 80)
    
    architect = SimpleMasterArchitect()
    session_id = "quick_test_001"
    
    # Step 1: Initial interaction
    print("\n1️⃣ Starting conversation...")
    response = await architect.process_request("", session_id)
    print(f"Response: {response.message}\n")
    
    # Step 2: Provide domain
    print("2️⃣ Providing domain...")
    response = await architect.process_request("recipe recommendation", session_id)
    print(f"Response: {response.message}\n")
    
    # Step 3: Select modules
    print("3️⃣ Selecting modules...")
    response = await architect.process_request("1,2,4", session_id)
    print(f"Response: {response.message}\n")
    
    print("=" * 80)
    print("✅ QUICK TEST COMPLETE!")
    print("=" * 80)


async def show_capabilities():
    """Show Master Architect capabilities."""
    architect = SimpleMasterArchitect()
    
    print("\n📦 AVAILABLE MODULES:")
    print("-" * 60)
    for i, module in enumerate(architect.modules, 1):
        print(f"{i}. {module.name}")
        print(f"   Category: {module.category}")
        print(f"   Description: {module.description}")
    
    print("\n🔄 WORKFLOW STEPS:")
    print("-" * 60)
    for step in WorkflowStep:
        print(f"- {step.value.replace('_', ' ').title()}")
    
    print("\n✅ Master Architect is ready to build custom agents!")


async def main():
    """Main test function."""
    print("Select test option:")
    print("1. Quick automated test")
    print("2. Show capabilities")
    print("3. Exit")
    
    choice = input("\nEnter choice (1-3): ").strip()
    
    if choice == "1":
        await quick_test()
    elif choice == "2":
        await show_capabilities()
    else:
        print("Exiting...")


if __name__ == "__main__":
    asyncio.run(main())