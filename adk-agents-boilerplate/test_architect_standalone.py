"""Standalone test for Master Architect Agent."""

import asyncio
import sys
import os
from pathlib import Path

# Add paths for imports
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# Import directly without going through agents/__init__.py
import importlib.util
spec = importlib.util.spec_from_file_location(
    "architect_core", 
    str(project_root / "agents" / "master_architect" / "architect_core.py")
)
architect_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(architect_module)
MasterArchitectAgent = architect_module.MasterArchitectAgent

# Import models
spec2 = importlib.util.spec_from_file_location(
    "models",
    str(project_root / "agents" / "master_architect" / "models.py")
)
models_module = importlib.util.module_from_spec(spec2)
spec2.loader.exec_module(models_module)
WorkflowStep = models_module.WorkflowStep
AgentDesignSpec = models_module.AgentDesignSpec


async def interactive_demo():
    """Interactive demo of Master Architect."""
    print("=" * 80)
    print("🤖 MASTER ARCHITECT 1.0 - Interactive Agent Builder")
    print("=" * 80)
    print("\nWelcome! I'll help you design a custom agent through an interactive process.")
    print("Type 'quit' at any time to exit.\n")
    
    architect = MasterArchitectAgent()
    session_id = "interactive_demo_001"
    
    # Show initial prompt
    response = await architect.process_request("", session_id)
    print(response.message)
    
    # Interactive loop
    while True:
        user_input = input("\n> Your response: ").strip()
        
        if user_input.lower() in ['quit', 'exit', 'q']:
            print("\nThank you for using Master Architect!")
            break
            
        response = await architect.process_request(user_input, session_id)
        print(f"\n{response.message}")
        
        # Check if ready to generate
        if response.data and response.data.get("ready_to_generate"):
            generate = input("\nReady to generate! Type 'yes' to proceed: ").strip()
            if generate.lower() == 'yes':
                response = await architect._generate_agent(architect.workflow_states[session_id])
                print(f"\n{response.message}")
                break


async def automated_demo():
    """Automated demo building a Philosophical Debate GPT."""
    print("=" * 80)
    print("🎭 AUTOMATED DEMO: Building a Philosophical Debate GPT")
    print("=" * 80)
    
    architect = MasterArchitectAgent()
    session_id = "philo_debate_001"
    
    # Define the conversation flow
    steps = [
        # Step 1: Project Initiation
        """Domain: philosophical discourse and debate
        Purpose: simulate famous philosophers and enable Socratic dialogue with layered reasoning
        Target users: students, educators, philosophy enthusiasts
        Output format: dialogue format with philosophical arguments
        Ethical guardrails: yes""",
        
        # Step 2: Domain Knowledge
        """Knowledge bases: major philosophical traditions (Western, Eastern, Ancient, Modern)
        Famous thinkers: Socrates, Plato, Aristotle, Kant, Nietzsche, Confucius, Buddha
        Edge cases: handle controversial topics respectfully, avoid dogma""",
        
        # Step 3: Pipeline Design
        """Core tasks:
        1. Identify philosophical topic or question
        2. Select appropriate philosopher personas
        3. Generate authentic philosophical arguments
        4. Maintain Socratic method dialogue
        5. Layer reasoning with counterarguments
        Logic flow: Topic analysis → Philosopher selection → Argument generation → 
                   Socratic questioning → Counterpoint development → Synthesis""",
        
        # Step 4: Ethical & Safety
        """1. Yes, avoid bias
        2. Philosophical tone
        3. Yes, avoid harmful ideologies
        4. Yes, flag unverified claims
        Safety: respect all philosophical traditions, no extremism""",
        
        # Step 5: Module Selection
        "1, 3, 4, 7",  # Emotional tone, Conflict logic, Dialogue manager, Subplot (for argument threads)
        
        # Step 6: Output Format
        "3",  # Dialogue format
        
        # Step 7: Simulation
        "What is the meaning of life?",
        
        # Step 8: Generate
        "generate"
    ]
    
    print("\n📋 Building agent through 8-step process...\n")
    
    for i, step_input in enumerate(steps, 1):
        print(f"─" * 60)
        print(f"STEP {i}: {['Project Initiation', 'Domain Knowledge', 'Pipeline Design', 
                          'Ethical & Safety', 'Module Selection', 'Output Format', 
                          'Simulation', 'Deployment'][i-1]}")
        print(f"─" * 60)
        
        print(f"Input: {step_input[:100]}...")
        response = await architect.process_request(step_input, session_id)
        print(f"Response: {response.message[:300]}...\n")
        
        await asyncio.sleep(0.5)  # Small delay for readability
    
    print("=" * 80)
    print("✅ Philosophical Debate GPT Design Complete!")
    print("=" * 80)


async def test_modules():
    """Test available modules."""
    print("\n🧩 TESTING CAPABILITY MODULES\n")
    
    architect = MasterArchitectAgent()
    modules = architect.module_registry.list_all_modules()
    
    print(f"Total Available Modules: {len(modules)}\n")
    
    # Group by category
    categories = {}
    for module in modules:
        if module.category not in categories:
            categories[module.category] = []
        categories[module.category].append(module)
    
    for category, mods in categories.items():
        print(f"📁 {category.upper()} ({len(mods)} modules)")
        for mod in mods:
            print(f"   - {mod.name}: {mod.description}")
        print()


if __name__ == "__main__":
    print("\n🚀 Master Architect Test Suite\n")
    print("1. Interactive Demo (build any agent)")
    print("2. Automated Demo (Philosophical Debate GPT)")
    print("3. Test Available Modules")
    print("4. Quick Test (one-shot)")
    
    choice = input("\nSelect option (1-4): ").strip()
    
    if choice == "1":
        asyncio.run(interactive_demo())
    elif choice == "2":
        asyncio.run(automated_demo())
    elif choice == "3":
        asyncio.run(test_modules())
    else:
        # Quick one-shot test
        async def quick_test():
            architect = MasterArchitectAgent()
            response = await architect.process_request(
                "I want to build a recipe recommendation agent",
                "quick_001"
            )
            print(f"\nResponse:\n{response.message}")
        
        asyncio.run(quick_test())