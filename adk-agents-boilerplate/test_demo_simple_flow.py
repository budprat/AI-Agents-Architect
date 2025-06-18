#!/usr/bin/env python3
"""Test just the initiation phase"""

import asyncio
import sys
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from agents.master_architect.architect_core_v2 import MasterArchitectAgentV2


async def test_initiation_only():
    """Test just the initiation flow"""
    print("=== Testing Initiation Phase Only ===\n")
    
    try:
        # Initialize agent
        agent = MasterArchitectAgentV2(
            use_state_graph=True,
            enable_conversation=True,
            conversation_mode="conversational"
        )
        print("✓ Agent initialized")
        
        # Create a fresh session
        session_id = "test-init-session"
        
        # Just create the agent and see if it shows the prompt
        print("\nCreating new session...")
        
        # Access the state graph workflow directly
        initial_state = {
            "session_id": session_id,
            "messages": [],
            "phase_status": {},
            "design_decisions": [],
            "user_approvals": {}
        }
        
        # Check the workflow
        print(f"Workflow type: {type(agent.state_graph_workflow.workflow)}")
        print(f"Entry point: initiation")
        
        # Try to process with empty input first to get the prompt
        print("\nProcessing empty request to get initial prompt...")
        response = await agent.process_request("", session_id)
        print(f"\nResponse status: {response.status}")
        print(f"Response message length: {len(response.message)}")
        print(f"Contains 'Master Architect': {'Master Architect' in response.message}")
        
        if "Master Architect" in response.message:
            print("\n✓ Successfully received initiation prompt!")
            print("\nFirst 500 chars of response:")
            print(response.message[:500])
            return True
        else:
            print("\n❌ Did not receive initiation prompt")
            print("Response:", response.message[:200])
            return False
        
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


async def main():
    success = await test_initiation_only()
    if success:
        print("\n✅ Initiation phase is working correctly!")
    else:
        print("\n❌ Initiation phase has issues")
    return success


if __name__ == "__main__":
    result = asyncio.run(main())
    sys.exit(0 if result else 1)