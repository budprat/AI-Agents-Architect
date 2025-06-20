#!/usr/bin/env python3
"""Simple test script to verify agent names work correctly."""

import asyncio
from agents.master_architect.adk_integration.agent_factory_v2 import create_agent_by_name
from agents.master_architect.routing.agent_definitions_v2 import UNIVERSAL_24_AGENTS

async def test_agent_names():
    """Test that all agent names work correctly."""
    print("Testing Agent Name Creation")
    print("=" * 60)
    
    # Test exact names from UNIVERSAL_24_AGENTS
    print("\n1. Testing exact agent names:")
    exact_names = [
        "Goal Planner",
        "Reasoning Engine",
        "Memory Manager",
        "Task Executor",
        "Security Manager",
        "Natural Language Interface",
        "Knowledge Manager",
        "API Manager"
    ]
    
    success_count = 0
    for name in exact_names:
        try:
            agent = await create_agent_by_name(name)
            if agent:
                print(f"✅ {name}: Created successfully")
                success_count += 1
            else:
                print(f"❌ {name}: Failed - No agent returned")
        except Exception as e:
            print(f"❌ {name}: Failed - {e}")
    
    print(f"\nSuccessfully created {success_count}/{len(exact_names)} agents")
    
    # Show all available agents
    print("\n2. All available agents in the system:")
    print("-" * 40)
    for i, (agent_id, agent_def) in enumerate(UNIVERSAL_24_AGENTS.items(), 1):
        print(f"{i:2d}. ID:{agent_id:2d} - {agent_def.name}")
    
    print(f"\nTotal agents: {len(UNIVERSAL_24_AGENTS)}")
    
    # Test case sensitivity
    print("\n3. Testing case sensitivity:")
    case_tests = [
        "goal planner",        # lowercase
        "TASK EXECUTOR",       # uppercase
        "Memory Manager",      # exact case
        "reasoning engine"     # lowercase
    ]
    
    for name in case_tests:
        try:
            agent = await create_agent_by_name(name)
            if agent:
                print(f"✅ '{name}': Case-insensitive match worked")
            else:
                print(f"❌ '{name}': No agent returned")
        except Exception as e:
            print(f"❌ '{name}': Failed - {e}")

if __name__ == "__main__":
    asyncio.run(test_agent_names())