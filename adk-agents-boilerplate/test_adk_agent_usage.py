#!/usr/bin/env python3
"""Test proper ADK agent usage."""

import asyncio
from google.adk import Agent, Tool, AnthropicLM, OpenAILM
from google.adk.tool import FunctionTool


async def test_direct_adk_usage():
    """Test direct ADK agent usage."""
    print("=== Testing Direct ADK Agent Usage ===\n")
    
    # Create a simple tool
    def add(a: int, b: int) -> int:
        """Add two numbers."""
        return a + b
    
    add_tool = FunctionTool(add)
    
    # Create a simple agent
    agent = Agent(
        name="calculator",
        model="gemini-2.0-flash-latest",
        instruction="You are a helpful calculator.",
        tools=[add_tool]
    )
    
    print(f"Created agent: {agent.name}")
    print(f"Agent type: {type(agent)}")
    
    # The way to execute ADK agents is using them as callables
    try:
        # ADK agents are callable - they act as functions
        result = agent("What is 5 + 3?")
        print(f"✅ Agent execution successful")
        print(f"Result: {result}")
    except Exception as e:
        print(f"❌ Error executing agent: {e}")
        
        # Try async version
        try:
            result = await agent("What is 5 + 3?")
            print(f"✅ Async agent execution successful")
            print(f"Result: {result}")
        except Exception as e2:
            print(f"❌ Error with async: {e2}")


async def main():
    await test_direct_adk_usage()


if __name__ == "__main__":
    asyncio.run(main())