#!/usr/bin/env python3
"""Test the demo with simulated input"""

import asyncio
import sys
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from agents.master_architect.architect_core_v2 import MasterArchitectAgentV2


async def test_demo_flow():
    """Test the conversational flow"""
    print("Testing conversational demo flow...\n")
    
    try:
        # Initialize agent
        agent = MasterArchitectAgentV2(
            use_state_graph=True,
            enable_conversation=True,
            conversation_mode="conversational"
        )
        
        session_id = "test-demo-session"
        
        # First interaction - simple input
        print("User: fitness ai")
        response1 = await agent.process_request("fitness ai", session_id)
        print(f"\nAssistant: {response1.message[:200]}...")
        print(f"Status: {response1.status}")
        
        # Check if we got the initiation prompt
        if "Master Architect V2.0" in response1.message:
            print("\n✓ Received initiation prompt correctly")
            
            # Second interaction - provide more details
            print("\nUser: I want to create a fitness AI for personal training. It should help users with workout plans and nutrition advice. Target users are fitness enthusiasts.")
            response2 = await agent.process_request(
                "I want to create a fitness AI for personal training. It should help users with workout plans and nutrition advice. Target users are fitness enthusiasts.",
                session_id
            )
            print(f"\nAssistant: {response2.message[:200]}...")
            print(f"Status: {response2.status}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


async def main():
    success = await test_demo_flow()
    if success:
        print("\n✅ Demo flow test completed!")
    else:
        print("\n❌ Demo flow test failed")
    return success


if __name__ == "__main__":
    result = asyncio.run(main())
    sys.exit(0 if result else 1)