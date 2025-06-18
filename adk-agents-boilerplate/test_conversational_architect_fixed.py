#!/usr/bin/env python3
"""Test script to verify the state graph workflow handles empty inputs correctly."""

import asyncio
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from agents.master_architect.workflows.state_graph_workflow import StateGraphWorkflow, ArchitectBuildState
from agents.master_architect.architect_core import MasterArchitectAgent


async def test_empty_input_handling():
    """Test that empty inputs don't cause infinite recursion."""
    print("Testing empty input handling in StateGraph workflow...")
    
    # Initialize the architect agent
    architect = MasterArchitectAgent()
    
    # Create workflow
    workflow = StateGraphWorkflow(architect)
    
    # Test 1: Empty string input at start
    print("\n1. Testing empty string at start...")
    state = ArchitectBuildState(
        project_id="test-project",
        session_id="test-session",
        messages=[]
    )
    
    try:
        result = await workflow.process_request(state, "")
        print("✓ Empty string handled successfully")
        if result.get('messages'):
            last_msg = result.get('messages', [])[-1]
            content = last_msg.content if hasattr(last_msg, 'content') else last_msg.get('content', '')
            print(f"Response: {content[:100]}...")
    except RecursionError:
        print("✗ RecursionError occurred with empty string")
        return False
    
    # Test 2: Empty string after prompt shown
    print("\n2. Testing empty string after prompt shown...")
    state = ArchitectBuildState(
        project_id="test-project",
        session_id="test-session",
        messages=[
            {"role": "assistant", "content": "Master Architect V2.0 - Project Initiation"},
            {"role": "user", "content": ""}
        ],
        phase_status={"initiation_prompt_shown": True}
    )
    
    try:
        result = await workflow.process_request(state, "")
        print("✓ Empty string after prompt handled successfully")
        if result.get('messages'):
            last_msg = result.get('messages', [])[-1]
            content = last_msg.content if hasattr(last_msg, 'content') else last_msg.get('content', '')
            if "haven't provided any information" in content:
                print("✓ Clarification prompt shown correctly")
            else:
                print("Response:", content[:100])
    except RecursionError:
        print("✗ RecursionError occurred with empty string after prompt")
        return False
    
    # Test 3: Valid input after empty string
    print("\n3. Testing valid input after empty string...")
    state = ArchitectBuildState(
        project_id="test-project", 
        session_id="test-session",
        messages=[
            {"role": "assistant", "content": "Master Architect V2.0 - Project Initiation"},
            {"role": "user", "content": "I need a healthcare agent for patient triage"}
        ],
        phase_status={"initiation_prompt_shown": True}
    )
    
    try:
        result = await workflow.process_request(state, "")
        print("✓ Valid input processed successfully")
        if result.get('requirements'):
            print("✓ Requirements extracted:", result.get('requirements', {}).get('domain', 'N/A'))
        else:
            print("State after processing:", {
                "phase": result.get('current_phase'),
                "has_requirements": bool(result.get('requirements')),
                "phase_status": result.get('phase_status', {})
            })
    except RecursionError:
        print("✗ RecursionError occurred with valid input")
        return False
    
    print("\n✅ All tests passed!")
    return True


async def test_recursion_limit():
    """Test that recursion limit is properly set."""
    print("\nTesting recursion limit configuration...")
    
    architect = MasterArchitectAgent()
    workflow = StateGraphWorkflow(architect)
    
    # Check workflow configuration
    print(f"Workflow type: {type(workflow.workflow)}")
    
    # Try a simple invocation
    state = ArchitectBuildState(
        project_id="test-project",
        session_id="test-session", 
        messages=[]
    )
    
    try:
        # This should use the recursion_limit from process_request
        result = await workflow.process_request(state, "test input")
        print("✓ Workflow executed with recursion limit")
    except Exception as e:
        print(f"✗ Error during execution: {e}")
        return False
    
    return True


async def main():
    """Run all tests."""
    print("Starting StateGraph workflow empty input tests...\n")
    
    success = True
    
    # Test empty input handling
    if not await test_empty_input_handling():
        success = False
    
    # Test recursion limit
    if not await test_recursion_limit():
        success = False
    
    if success:
        print("\n🎉 All tests completed successfully!")
    else:
        print("\n❌ Some tests failed!")
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())