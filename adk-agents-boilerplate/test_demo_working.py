#!/usr/bin/env python3
"""Test if the demo is working now"""

import asyncio
import sys
from pathlib import Path

project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from agents.master_architect.architect_core_v2 import MasterArchitectAgentV2


async def test():
    print("Testing demo functionality...\n")
    
    agent = MasterArchitectAgentV2(
        use_state_graph=True,
        enable_conversation=True,
        conversation_mode="conversational"
    )
    
    session_id = "test-working"
    
    # Test with a niche business question like in the error log
    print("User: I want to create a one-person business AI agent")
    response = await agent.process_request("I want to create a one-person business AI agent", session_id)
    
    print(f"\nResponse status: {response.status}")
    print(f"Response (first 500 chars):\n{response.message[:500]}...")
    
    if response.status == "success":
        print("\n✅ Demo is working!")
        return True
    else:
        print(f"\n❌ Demo returned error status: {response.status}")
        return False


if __name__ == "__main__":
    result = asyncio.run(test())
    sys.exit(0 if result else 1)