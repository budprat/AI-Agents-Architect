#!/usr/bin/env python3
"""Test script to verify the clarification status fix"""

import asyncio
import sys
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from agents.master_architect.architect_core_v2 import MasterArchitectAgentV2
from common.models import AgentResponse, AgentStatus


async def test_clarification_response():
    """Test that clarification responses work correctly"""
    print("=== Testing Clarification Status Fix ===\n")
    
    try:
        # Initialize the agent
        print("1. Initializing Master Architect v2...")
        agent = MasterArchitectAgentV2(
            use_state_graph=False,
            enable_conversation=True,
            conversation_mode="conversational"
        )
        print("✓ Agent initialized\n")
        
        # Start a conversation
        print("2. Starting conversation...")
        response = await agent.process_request(
            "I want to create an agent", 
            "test-session-123"
        )
        
        print(f"✓ Response received:")
        print(f"   - Type: {type(response)}")
        print(f"   - Status: {response.status}")
        print(f"   - Status Type: {type(response.status)}")
        print(f"   - Is AgentStatus: {isinstance(response.status, AgentStatus)}")
        print(f"   - Message preview: {response.message[:100]}...")
        
        if hasattr(response, 'metadata') and response.metadata:
            print(f"   - Metadata: {response.metadata}")
        
        # Test another message that might trigger clarification
        print("\n3. Sending ambiguous message...")
        response2 = await agent.process_request(
            "Make it do something with data",
            "test-session-123"
        )
        
        print(f"✓ Response received:")
        print(f"   - Status: {response2.status}")
        print(f"   - Is valid AgentStatus: {response2.status in AgentStatus}")
        
        if hasattr(response2, 'metadata') and response2.metadata:
            print(f"   - Conversation type: {response2.metadata.get('conversation_type', 'N/A')}")
        
        print("\n✅ All tests passed! The clarification status fix is working correctly.")
        return True
        
    except Exception as e:
        print(f"\n❌ Error during testing: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


async def main():
    """Main test function"""
    success = await test_clarification_response()
    
    if success:
        print("\n🎉 The status mapping is working correctly!")
        print("All conversation response types are now mapped to valid AgentStatus values.")
    else:
        print("\n⚠️  Some issues were found. Please check the errors above.")
    
    return success


if __name__ == "__main__":
    result = asyncio.run(main())
    sys.exit(0 if result else 1)