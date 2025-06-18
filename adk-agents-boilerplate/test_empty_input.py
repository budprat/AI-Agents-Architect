#!/usr/bin/env python3
"""Test with empty input to get the prompt"""

import asyncio
import sys
from pathlib import Path

project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from agents.master_architect.architect_core_v2 import MasterArchitectAgentV2


async def test():
    print("Testing with empty input first...\n")
    
    agent = MasterArchitectAgentV2(
        use_state_graph=True,
        enable_conversation=True,
        conversation_mode="conversational"
    )
    
    # First, send empty input to get the prompt
    print("1. Sending empty input to get prompt...")
    response1 = await agent.process_request("", "test-session")
    print(f"Response: {response1.message[:300]}...")
    
    if "Master Architect V2.0" in response1.message:
        print("\n✅ Successfully received initiation prompt!")
        
        # Now send the actual input
        print("\n2. Sending 'fitness ai' as response...")
        response2 = await agent.process_request("fitness ai", "test-session")
        print(f"Response: {response2.message[:300]}...")
        
        return True
    else:
        print("\n❌ Did not receive initiation prompt")
        return False


if __name__ == "__main__":
    result = asyncio.run(test())
    sys.exit(0 if result else 1)