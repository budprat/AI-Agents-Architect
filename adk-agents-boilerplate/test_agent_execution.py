#!/usr/bin/env python3
"""Test agent execution with ADK agents."""

import asyncio
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def test_agent_execution():
    """Test basic agent execution."""
    print("=== Testing Agent Execution ===\n")
    
    from agents.master_architect.adk_integration.agent_factory import create_agent_by_name
    
    # Test 1: Simple agent
    print("Test 1: Goal Planner Agent")
    try:
        planner = await create_agent_by_name("planner")
        print(f"✅ Created agent: {type(planner).__name__}")
        
        # Check available methods
        methods = [m for m in dir(planner) if not m.startswith('_')]
        print(f"Available methods: {[m for m in methods if m in ['run', 'generate', 'execute', '__call__']]}")
        
        # Try generate method
        if hasattr(planner, 'generate'):
            result = await planner.generate("Plan a simple task")
            print(f"✅ Generate method works: {type(result)}")
            print(f"   Result preview: {str(result)[:100]}...")
        else:
            print("❌ No generate method found")
            
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
    
    # Test 2: Orchestration agent
    print("\n\nTest 2: Task Executor Agent (SequentialAgent)")
    try:
        executor = await create_agent_by_name("executor")
        print(f"✅ Created agent: {type(executor).__name__}")
        
        # Check methods
        methods = [m for m in dir(executor) if not m.startswith('_')]
        print(f"Available methods: {[m for m in methods if m in ['run', 'generate', 'execute', '__call__']]}")
        
        if hasattr(executor, 'generate'):
            result = await executor.generate("Execute a simple task")
            print(f"✅ Generate method works: {type(result)}")
        else:
            print("❌ No generate method found")
            
    except Exception as e:
        print(f"❌ Error: {e}")


async def main():
    await test_agent_execution()


if __name__ == "__main__":
    asyncio.run(main())