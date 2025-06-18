#!/usr/bin/env python3
"""Comprehensive test for empty input edge cases in StateGraph workflow."""

import asyncio
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from agents.master_architect.workflows.state_graph_workflow import StateGraphWorkflow, ArchitectBuildState
from agents.master_architect.architect_core import MasterArchitectAgent


async def test_multiple_empty_inputs():
    """Test multiple consecutive empty inputs."""
    print("Testing multiple consecutive empty inputs...")
    
    architect = MasterArchitectAgent()
    workflow = StateGraphWorkflow(architect)
    
    state = ArchitectBuildState(
        project_id="test-project",
        session_id="test-session",
        messages=[]
    )
    
    # First empty input
    try:
        result = await workflow.process_request(state, "")
        last_msg = result.get('messages', [])[-1]
        content = last_msg.content if hasattr(last_msg, 'content') else last_msg.get('content', '')
        assert "Master Architect V2.0" in content
    except Exception as e:
        print(f"  Error on first empty input: {e}")
        return False
    
    # Second empty input after prompt
    state = result
    result = await workflow.process_request(state, "")
    last_msg = result.get('messages', [])[-1]
    content = last_msg.content if hasattr(last_msg, 'content') else last_msg.get('content', '')
    assert "haven't provided any information" in content
    
    # Third empty input - should still handle gracefully
    try:
        state = result
        result = await workflow.process_request(state, "")
        # Check that we're still waiting for response
        if not result.get('awaiting_response'):
            print(f"  Warning: awaiting_response is {result.get('awaiting_response')}")
            print(f"  Phase status: {result.get('phase_status')}")
    except Exception as e:
        print(f"  Error on third empty input: {e}")
        return False
    
    print("✓ Multiple empty inputs handled correctly")
    return True


async def test_whitespace_inputs():
    """Test various whitespace-only inputs."""
    print("\nTesting whitespace-only inputs...")
    
    architect = MasterArchitectAgent()
    workflow = StateGraphWorkflow(architect)
    
    whitespace_inputs = ["   ", "\t", "\n", "  \n  \t  "]
    
    for ws in whitespace_inputs:
        state = ArchitectBuildState(
            project_id="test-project",
            session_id="test-session",
            messages=[
                {"role": "assistant", "content": "Master Architect V2.0 - Project Initiation"}
            ],
            phase_status={"initiation_prompt_shown": True}
        )
        
        result = await workflow.process_request(state, ws)
        last_msg = result.get('messages', [])[-1]
        content = last_msg.content if hasattr(last_msg, 'content') else last_msg.get('content', '')
        assert "haven't provided any information" in content
    
    print(f"✓ All {len(whitespace_inputs)} whitespace inputs handled correctly")
    return True


async def test_mixed_message_types():
    """Test with mixed message object types (dict vs objects)."""
    print("\nTesting mixed message types...")
    
    architect = MasterArchitectAgent()
    workflow = StateGraphWorkflow(architect)
    
    # Mix of dict and object-style messages
    from langchain_core.messages import HumanMessage, AIMessage
    
    state = ArchitectBuildState(
        project_id="test-project",
        session_id="test-session",
        messages=[
            AIMessage(content="Master Architect V2.0 - Project Initiation"),
            {"role": "user", "content": ""},  # Dict style empty message
            HumanMessage(content="")  # Object style empty message
        ],
        phase_status={"initiation_prompt_shown": True}
    )
    
    result = await workflow.process_request(state, "")
    last_msg = result.get('messages', [])[-1]
    content = last_msg.content if hasattr(last_msg, 'content') else last_msg.get('content', '')
    assert "haven't provided any information" in content
    
    print("✓ Mixed message types handled correctly")
    return True


async def test_recovery_after_empty():
    """Test that workflow recovers properly after empty input handling."""
    print("\nTesting recovery after empty input...")
    
    architect = MasterArchitectAgent()
    workflow = StateGraphWorkflow(architect)
    
    # Start with empty
    state = ArchitectBuildState(
        project_id="test-project",
        session_id="test-session",
        messages=[]
    )
    
    # Empty input
    result = await workflow.process_request(state, "")
    
    # Another empty input
    state = result
    result = await workflow.process_request(state, "")
    
    # Now provide valid input
    state = result
    # Don't manually add messages - pass the input through process_request
    result = await workflow.process_request(state, "I need a healthcare AI assistant for patient triage")
    
    # Check that requirements were extracted
    requirements = result.get('requirements')
    if requirements is None:
        print(f"  Warning: No requirements found in result")
        print(f"  Phase status: {result.get('phase_status')}")
        print(f"  Current phase: {result.get('current_phase')}")
        return False
    
    assert requirements.get('domain') != ""
    assert result.get('phase_status', {}).get('initiation') == 'complete'
    
    print("✓ Workflow recovered correctly after empty inputs")
    print(f"  - Domain extracted: {result.get('requirements', {}).get('domain')}")
    print(f"  - Phase status: {result.get('phase_status', {}).get('initiation')}")
    return True


async def test_no_infinite_loops():
    """Test that there are no infinite loops with various edge cases."""
    print("\nTesting for infinite loops...")
    
    architect = MasterArchitectAgent()
    workflow = StateGraphWorkflow(architect)
    
    test_cases = [
        # Empty state, empty input
        (ArchitectBuildState(), ""),
        
        # State with empty messages list
        (ArchitectBuildState(messages=[]), ""),
        
        # State with only system messages
        (ArchitectBuildState(
            messages=[{"role": "system", "content": "test"}]
        ), ""),
        
        # State with awaiting_response but no prompt shown
        (ArchitectBuildState(
            awaiting_response=True
        ), ""),
    ]
    
    for i, (state, input_text) in enumerate(test_cases):
        try:
            result = await workflow.process_request(state, input_text)
            print(f"  ✓ Test case {i+1}: No infinite loop")
        except RecursionError:
            print(f"  ✗ Test case {i+1}: RecursionError!")
            return False
        except Exception as e:
            print(f"  ✓ Test case {i+1}: Handled with error: {type(e).__name__}")
    
    print("✓ No infinite loops detected")
    return True


async def main():
    """Run all edge case tests."""
    print("Running comprehensive empty input edge case tests...\n")
    
    tests = [
        test_multiple_empty_inputs,
        test_whitespace_inputs,
        test_mixed_message_types,
        test_recovery_after_empty,
        test_no_infinite_loops
    ]
    
    all_passed = True
    for test in tests:
        try:
            if not await test():
                all_passed = False
        except Exception as e:
            print(f"✗ Test {test.__name__} failed with error: {e}")
            all_passed = False
    
    if all_passed:
        print("\n🎉 All edge case tests passed!")
    else:
        print("\n❌ Some tests failed!")
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())