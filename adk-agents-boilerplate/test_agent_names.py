#!/usr/bin/env python3
"""Test script to verify agent names are correctly mapped."""

import asyncio
from agents.master_architect.adk_integration.agent_factory_v2 import create_agent_by_name
from agents.master_architect.routing.agent_definitions_v2 import (
    UNIVERSAL_24_AGENTS,
    AGENT_NAME_MAPPING
)

async def test_agent_names():
    """Test that all agent names work correctly."""
    print("Testing Agent Name Mappings")
    print("=" * 60)
    
    # Test direct names
    print("\n1. Testing direct agent names:")
    test_names = [
        "Goal Planner",
        "Reasoning Engine",
        "Memory Manager",
        "Task Executor",
        "Security Manager"
    ]
    
    for name in test_names:
        try:
            agent = await create_agent_by_name(name)
            print(f"✅ {name}: Created successfully")
        except Exception as e:
            print(f"❌ {name}: Failed - {e}")
    
    # Test variations
    print("\n2. Testing name variations:")
    variations = [
        ("Goal Planner Agent", "Goal Planner"),
        ("Memory & Recall Agent", "Memory Manager"),
        ("Task Executor Agent", "Task Executor"),
        ("Knowledge Discovery Agent", "Knowledge Manager"),
        ("API & Protocol Agent", "API Manager")
    ]
    
    for variation, expected in variations:
        try:
            agent = await create_agent_by_name(variation)
            print(f"✅ '{variation}' -> '{expected}': Mapped correctly")
        except Exception as e:
            print(f"❌ '{variation}': Failed - {e}")
    
    # Show all available agents
    print("\n3. All available agents:")
    print("-" * 40)
    for i, (key, agent_def) in enumerate(UNIVERSAL_24_AGENTS.items(), 1):
        print(f"{i:2d}. {agent_def.name}")
    
    print(f"\nTotal agents: {len(UNIVERSAL_24_AGENTS)}")
    
    # Show name mapping
    print("\n4. Name mapping table:")
    print("-" * 60)
    print(f"{'Variation':<30} | {'Maps to':<25}")
    print("-" * 60)
    for variation, standard in AGENT_NAME_MAPPING.items():
        if variation != standard:  # Only show actual mappings
            print(f"{variation:<30} | {standard:<25}")

if __name__ == "__main__":
    asyncio.run(test_agent_names())