#!/usr/bin/env python3
"""Final test of the demo"""

import asyncio
import sys
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from agents.master_architect.architect_core_v2 import MasterArchitectAgentV2


async def test_demo():
    """Test the demo with a simple flow"""
    print("=== Final Demo Test ===\n")
    
    try:
        # Initialize agent
        agent = MasterArchitectAgentV2(
            use_state_graph=True,
            enable_conversation=True,
            conversation_mode="conversational"
        )
        print("✓ Agent initialized")
        
        session_id = "test-final-session"
        
        # Test first interaction
        print("\nUser: fitness ai")
        response = await agent.process_request("fitness ai", session_id)
        print(f"Assistant: {response.message[:300]}...")
        print(f"Status: {response.status}")
        
        # Check if we got the initiation prompt
        if "Master Architect V2.0" in response.message:
            print("\n✓ Received initiation prompt successfully!")
            print("✓ The conversational demo is now working!")
            return True
        else:
            print("\n❌ Did not receive expected initiation prompt")
            return False
        
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


async def main():
    success = await test_demo()
    if success:
        print("\n🎉 Demo is working! You can now run: python demo_conversational_architect.py")
        print("Note: The EOF errors are expected in non-interactive environments.")
    else:
        print("\n⚠️ Demo still has issues")
    return success


if __name__ == "__main__":
    result = asyncio.run(main())
    sys.exit(0 if result else 1)