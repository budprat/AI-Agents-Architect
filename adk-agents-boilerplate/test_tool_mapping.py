#!/usr/bin/env python3
"""Test tool name mapping functionality."""

import asyncio
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def test_tool_name_mapping():
    """Test that both domain-specific and generic tool names work."""
    print("\n=== Testing Tool Name Mapping ===\n")
    
    from agents.master_architect.adk_integration.tool_mappings import (
        get_tool_by_name, TOOL_NAME_ALIASES, list_available_tools
    )
    
    # Show available tools
    available_tools = list_available_tools()
    print(f"Total available tools: {len(available_tools)}")
    print("First 10 tools:", available_tools[:10])
    
    # Show tool aliases
    print(f"\nTotal tool aliases: {len(TOOL_NAME_ALIASES)}")
    print("Some tool aliases:")
    for i, (alias, base) in enumerate(list(TOOL_NAME_ALIASES.items())[:5]):
        print(f"  {alias:20} -> {base}")
    
    # Test domain-specific tool names
    test_tools = [
        "calculator_add",
        "get_weather",
        "translate_text",
        "analyze_data",
        "web_search",
        "notion_create",
        "unknown_tool"
    ]
    
    print("\nTesting domain-specific tool resolution:")
    for tool_name in test_tools:
        func = get_tool_by_name(tool_name)
        if func:
            print(f"✅ '{tool_name}' -> {func.__name__}")
        else:
            print(f"❌ '{tool_name}' -> Not found")
    
    # Test generic tool names
    generic_tools = [
        "decompose_goal",
        "execute_task",
        "retrieve_contextual_data",
        "process_with_ai",
        "create_artifact"
    ]
    
    print("\nTesting generic tool resolution:")
    for tool_name in generic_tools:
        func = get_tool_by_name(tool_name)
        if func:
            print(f"✅ '{tool_name}' -> Found")
        else:
            print(f"❌ '{tool_name}' -> Not found")


async def test_tool_execution():
    """Test that mapped tools can be executed."""
    print("\n=== Testing Tool Execution ===\n")
    
    from agents.master_architect.adk_integration.tool_mappings import get_tool_by_name
    
    # Test a simple tool execution
    try:
        # Get the decompose_goal tool
        decompose_tool = get_tool_by_name("decompose_goal")
        if decompose_tool:
            print("✅ Found decompose_goal tool")
            
            # Execute it
            result = await decompose_tool("Build a simple calculator app", max_depth=1)
            print(f"✅ Tool executed successfully")
            print(f"   Result type: {type(result)}")
            if isinstance(result, dict) and "tasks" in result:
                print(f"   Created {len(result['tasks'])} tasks")
        else:
            print("❌ decompose_goal tool not found")
    except Exception as e:
        print(f"❌ Error executing tool: {e}")
    
    # Test a domain-specific mapped tool
    try:
        calc_tool = get_tool_by_name("calculator_add")
        if calc_tool:
            print("\n✅ Found calculator_add tool (mapped to execute_task)")
            print(f"   Function name: {calc_tool.__name__}")
            print(f"   Base function: execute_task with math context")
        else:
            print("❌ calculator_add tool not found")
    except Exception as e:
        print(f"❌ Error with calculator_add: {e}")


async def test_backward_compatibility():
    """Test backward compatibility with ToolRegistry."""
    print("\n=== Testing Backward Compatibility ===\n")
    
    from agents.master_architect.adk_integration.tool_mappings import ToolRegistry
    
    registry = ToolRegistry()
    
    # Test getting tools with domain-specific names
    test_names = ["calculator_add", "get_weather", "translate_text"]
    
    for name in test_names:
        tool = registry.get_tool(name)
        if tool:
            print(f"✅ ToolRegistry.get_tool('{name}') -> {tool.name}")
        else:
            print(f"❌ ToolRegistry.get_tool('{name}') -> Not found")
    
    # Test getting multiple tools
    tools = registry.get_tools_for_agent(["decompose_goal", "calculator_add", "get_weather"])
    print(f"\n✅ Got {len(tools)} tools for agent")


async def main():
    """Run all tests."""
    print("="*60)
    print("TOOL NAME MAPPING TEST")
    print("="*60)
    
    await test_tool_name_mapping()
    await test_tool_execution()
    await test_backward_compatibility()
    
    print("\n" + "="*60)
    print("Test complete!")


if __name__ == "__main__":
    asyncio.run(main())