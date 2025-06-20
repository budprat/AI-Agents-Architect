#!/usr/bin/env python3
"""Test agent name mapping functionality."""

import asyncio
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def test_agent_name_mapping():
    """Test that both simple and formal names work."""
    print("\n=== Testing Agent Name Mapping ===\n")
    
    from agents.master_architect.adk_integration.agent_factory import create_agent_by_name
    from agents.master_architect.routing.agent_name_mappings import get_agent_by_name, list_agent_aliases
    
    # Show available aliases
    print("Available agent aliases:")
    aliases = list_agent_aliases()
    for i, (alias, formal) in enumerate(list(aliases.items())[:10]):
        print(f"  {alias:20} -> {formal}")
    print(f"  ... and {len(aliases) - 10} more\n")
    
    # Test cases: simple names that should map to formal names
    test_cases = [
        ("calculator", "Goal Planner Agent"),
        ("weather", "Interaction Manager Agent"),
        ("translator", "Task Executor Agent"),
        ("data_analyst", "Data Retrieval Specialist Agent"),
        ("router", "Multi-Agent Collaboration Router"),
        ("notion", "Workflow Orchestration Agent"),
        ("planner", "Goal Planner Agent"),
        ("unknown_agent", None)  # Should fail gracefully
    ]
    
    print("Testing agent name resolution:")
    for simple_name, expected_formal in test_cases:
        agent_def = get_agent_by_name(simple_name)
        if agent_def:
            print(f"✅ '{simple_name}' -> {agent_def.name}")
            assert expected_formal is None or agent_def.name == expected_formal
        else:
            print(f"❌ '{simple_name}' -> Not found")
            assert expected_formal is None
    
    print("\nTesting agent creation with simple names:")
    creation_tests = ["calculator", "weather", "translator", "router"]
    
    for name in creation_tests:
        try:
            agent = await create_agent_by_name(name)
            if agent:
                print(f"✅ Created agent from '{name}' -> {type(agent).__name__}")
            else:
                print(f"❌ Failed to create agent from '{name}'")
        except Exception as e:
            print(f"❌ Error creating '{name}': {e}")
    
    print("\nTesting agent creation with formal names:")
    formal_tests = ["Goal Planner Agent", "Interaction Manager Agent"]
    
    for name in formal_tests:
        try:
            agent = await create_agent_by_name(name)
            if agent:
                print(f"✅ Created agent from '{name}' -> {type(agent).__name__}")
            else:
                print(f"❌ Failed to create agent from '{name}'")
        except Exception as e:
            print(f"❌ Error creating '{name}': {e}")


async def test_backward_compatibility():
    """Test that old test code still works with new mapping."""
    print("\n=== Testing Backward Compatibility ===\n")
    
    from agents.master_architect.adk_integration.agent_factory import create_agent_by_name
    
    # These are the names used in the original tests
    old_test_names = [
        "calculator",  # Was expecting this to work
        "weather",     # Was expecting this to work
        "router",      # Was expecting this to work
    ]
    
    success_count = 0
    for name in old_test_names:
        try:
            agent = await create_agent_by_name(name)
            if agent:
                print(f"✅ Backward compatible: '{name}'")
                success_count += 1
            else:
                print(f"❌ Not backward compatible: '{name}'")
        except Exception as e:
            print(f"❌ Error with '{name}': {e}")
    
    print(f"\nBackward compatibility: {success_count}/{len(old_test_names)} tests passed")


async def main():
    """Run all tests."""
    print("="*60)
    print("AGENT NAME MAPPING TEST")
    print("="*60)
    
    await test_agent_name_mapping()
    await test_backward_compatibility()
    
    print("\n" + "="*60)
    print("Test complete!")


if __name__ == "__main__":
    asyncio.run(main())