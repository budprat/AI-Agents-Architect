#!/usr/bin/env python3
"""Simple test for agent creation to debug issues."""

import asyncio
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def test_agent_creation():
    """Test creating agents with detailed error reporting."""
    print("\n=== Testing Agent Creation ===\n")
    
    # Import agent definitions to check available agents
    try:
        from agents.master_architect.routing.agent_definitions_v2 import UNIVERSAL_24_AGENTS, get_agent_by_id
        print(f"Total agents defined: {len(UNIVERSAL_24_AGENTS)}")
        
        # List first 5 agents
        print("\nAvailable agents:")
        for i, (agent_id, agent_def) in enumerate(list(UNIVERSAL_24_AGENTS.items())[:5]):
            print(f"  {i+1}. {agent_def.name} (ID: {agent_def.id})")
    except Exception as e:
        print(f"Failed to import agent definitions: {e}")
        return
    
    # Test finding agents by name
    print("\n--- Testing Agent Name Lookup ---")
    test_names = ["calculator", "Calculator", "CALCULATOR", "weather", "unknown_agent"]
    
    for name in test_names:
        # Manual lookup by name
        found = None
        for agent_def in UNIVERSAL_24_AGENTS.values():
            if agent_def.name.lower() == name.lower():
                found = agent_def
                break
        
        if found:
            print(f"✓ Found '{name}' -> {found.name} (ID: {found.id})")
        else:
            print(f"✗ Not found: '{name}'")
    
    # Test agent factory
    print("\n--- Testing Agent Factory ---")
    try:
        from agents.master_architect.adk_integration.agent_factory import create_agent_by_name, ADKAgentFactory
        
        # Test single agent creation
        print("\nCreating calculator agent...")
        agent = await create_agent_by_name("calculator")
        
        if agent:
            print(f"✓ Successfully created agent: {type(agent)}")
            print(f"  Name: {getattr(agent, 'name', 'N/A')}")
            print(f"  Has run method: {hasattr(agent, 'run')}")
            print(f"  Has execute method: {hasattr(agent, 'execute')}")
        else:
            print("✗ Failed to create agent (returned None)")
            
    except Exception as e:
        print(f"✗ Error creating agent: {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()
    
    # Test factory directly
    print("\n--- Testing Factory Directly ---")
    try:
        factory = ADKAgentFactory()
        
        # Get calculator definition manually
        calc_def = None
        for agent_def in UNIVERSAL_24_AGENTS.values():
            if agent_def.name.lower() == "calculator":
                calc_def = agent_def
                break
        
        if calc_def:
            print(f"Creating agent from definition: {calc_def.name}")
            agent = await factory.create_agent(calc_def)
            print(f"✓ Created: {type(agent)}")
        else:
            print("✗ Could not find calculator definition")
            
    except Exception as e:
        print(f"✗ Factory error: {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()


async def test_tool_availability():
    """Test if required tools are available."""
    print("\n=== Testing Tool Availability ===\n")
    
    try:
        from agents.master_architect.adk_integration.tool_functions import list_available_tools, get_tool_function
        
        tools = list_available_tools()
        print(f"Total tools available: {len(tools)}")
        
        # Check specific tools
        test_tools = ["calculator_add", "calculator_subtract", "get_weather", "translate_text"]
        
        print("\nChecking specific tools:")
        for tool_name in test_tools:
            func = get_tool_function(tool_name)
            if func:
                print(f"  ✓ {tool_name}")
            else:
                print(f"  ✗ {tool_name} (not found)")
                
    except Exception as e:
        print(f"✗ Error checking tools: {e}")


async def main():
    """Run all tests."""
    print("="*60)
    print("AGENT CREATION DEBUG TEST")
    print("="*60)
    
    await test_agent_creation()
    await test_tool_availability()
    
    print("\n" + "="*60)
    print("Test complete!")


if __name__ == "__main__":
    asyncio.run(main())