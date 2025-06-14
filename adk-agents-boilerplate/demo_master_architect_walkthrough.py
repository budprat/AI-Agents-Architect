"""Automated walkthrough of Master Architect to demonstrate the full process."""

import asyncio
import sys
sys.path.insert(0, '.')

# Import the interactive architect
from test_master_architect_interactive import InteractiveMasterArchitect


async def automated_walkthrough():
    """Demonstrate full Master Architect workflow."""
    print("=" * 80)
    print("🤖 MASTER ARCHITECT - Automated Walkthrough Demo")
    print("=" * 80)
    print("\nThis demo shows the complete 8-step process of building an AI agent.\n")
    
    architect = InteractiveMasterArchitect()
    session_id = "demo_walkthrough"
    
    # Define the inputs for each step
    demo_inputs = [
        ("", "Get initial prompt"),
        ("I want a customer service agent for technical support targeting enterprise users with ethical guardrails", "Project initiation"),
        ("GDPR compliance, ISO 27001 standards, handle escalations and data privacy", "Domain knowledge"),
        ("Answer technical questions, troubleshoot issues, escalate complex problems. Text input. If confidence < 80% escalate", "Pipeline design"),
        ("yes, professional, legal filter, yes", "Ethical & safety configuration"),
        ("1,2,4,7", "Module selection"),
        ("5", "Output format selection"),
        ("How do I reset my password?", "Simulation test"),
        ("status", "Check workflow status"),
        ("review", "Review the design"),
        ("generate", "Generate the agent")
    ]
    
    # Process each step
    for user_input, description in demo_inputs:
        print(f"\n{'='*60}")
        print(f"📝 Step: {description}")
        print(f"{'='*60}")
        
        if user_input:
            print(f"\n🧑 User input: {user_input}")
        
        response = await architect.process_request(user_input, session_id)
        print(f"\n🤖 Master Architect:\n{response.message}")
        
        # Small delay for readability
        await asyncio.sleep(0.5)
    
    print("\n" + "="*80)
    print("✅ WALKTHROUGH COMPLETE!")
    print("="*80)
    print("\nThis demonstrates how Master Architect guides you through:")
    print("- Defining your agent's purpose and domain")
    print("- Setting up safety and ethical guidelines")
    print("- Selecting capability modules")
    print("- Testing with simulations")
    print("- Generating complete agent code")


async def quick_agent_build():
    """Quick demonstration building a specific agent."""
    print("=" * 80)
    print("🚀 QUICK BUILD: Philosophy Debate Agent")
    print("=" * 80)
    
    architect = InteractiveMasterArchitect()
    session_id = "philosophy_demo"
    
    # Build a philosophy debate agent
    steps = [
        ("", None),
        ("philosophy and ethics domain for socratic dialogue with students needing ethical guardrails", "Defining philosophy agent"),
        ("Academic philosophy standards, handle controversial topics sensitively, avoid harmful ideologies", "Setting knowledge base"),
        ("Engage in philosophical debates, ask socratic questions, analyze arguments. Text only. Use formal logic", "Design pipeline"),
        ("yes, philosophical, no harmful content, yes", "Configure ethics"),
        ("1,3,14", "Select emotional tone, dialogue manager, conflict logic"),
        ("3", "Choose dialogue format"),
        ("What is the meaning of life?", "Test simulation")
    ]
    
    for user_input, desc in steps:
        if desc:
            print(f"\n➤ {desc}")
            print(f"   Input: {user_input}")
        
        response = await architect.process_request(user_input, session_id)
        
        # Show abbreviated response
        lines = response.message.split('\n')
        if len(lines) > 10:
            print(f"\n{lines[0]}")
            print("   ...")
            print(f"   {lines[-2]}")
            print(f"   {lines[-1]}")
        else:
            print(f"\n{response.message}")
    
    print("\n✨ Philosophy Debate Agent design complete!")


if __name__ == "__main__":
    print("\nChoose demo mode:")
    print("1. Full walkthrough (all 8 steps)")
    print("2. Quick build (Philosophy agent)")
    print("3. Exit")
    
    choice = input("\nEnter choice (1-3): ").strip()
    
    if choice == "1":
        asyncio.run(automated_walkthrough())
    elif choice == "2":
        asyncio.run(quick_agent_build())
    else:
        print("Exiting...")