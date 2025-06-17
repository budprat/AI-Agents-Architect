#!/usr/bin/env python3
"""Test that the recursion limit fix is working"""

import asyncio
import sys
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from agents.master_architect.architect_core_v2 import MasterArchitectAgentV2


async def test_recursion_limit():
    """Test that the recursion limit is properly set"""
    print("Testing recursion limit fix...")
    
    try:
        # Initialize agent with state graph
        agent = MasterArchitectAgentV2(
            use_state_graph=True,
            enable_conversation=True,
            conversation_mode="conversational"
        )
        print("✓ Agent initialized")
        
        # Process a request through state graph workflow
        response = await agent.process_request(
            "I want to create a complex multi-agent system for financial analysis",
            "test-recursion-session"
        )
        
        print("✓ Request processed successfully")
        print(f"Response status: {response.status}")
        print(f"Response message preview: {response.message[:100]}...")
        
        return True
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        if "recursion limit" in str(e).lower():
            print("The recursion limit error is still occurring!")
        return False


async def main():
    success = await test_recursion_limit()
    if success:
        print("\n✅ Recursion limit fix is working!")
    else:
        print("\n❌ Recursion limit fix failed")
    return success


if __name__ == "__main__":
    result = asyncio.run(main())
    sys.exit(0 if result else 1)