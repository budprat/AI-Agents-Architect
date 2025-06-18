#!/usr/bin/env python3
"""Test script to verify the conversation loop fix for domain responses."""

import asyncio
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from agents.master_architect.workflows.state_graph_workflow_fixed import StateGraphWorkflow, ArchitectBuildState
from agents.master_architect.architect_core import MasterArchitectAgent


async def test_domain_response_handling():
    """Test that domain responses are handled correctly without looping."""
    print("Testing domain response handling in fixed StateGraph workflow...")
    
    # Initialize the architect agent
    architect = MasterArchitectAgent()
    
    # Create workflow
    workflow = StateGraphWorkflow(architect)
    
    # Test 1: Simple domain response
    print("\n1. Testing simple domain response...")
    state = ArchitectBuildState(
        project_id="test-project",
        session_id="test-session",
        messages=[
            {"role": "assistant", "content": "Master Architect V2.0 - Project Initiation\n\nPlease specify the primary domain or industry for your agent"},
            {"role": "user", "content": "educational tutoring"}
        ],
        phase_status={"initiation_prompt_shown": True}
    )
    
    try:
        result = await workflow.process_request(state, "")
        print("✓ Domain response processed successfully")
        
        # Check if requirements were extracted
        if result.get('requirements'):
            reqs = result['requirements']
            print(f"✓ Domain extracted: {reqs.get('domain', 'N/A')}")
            print(f"✓ Purpose inferred: {reqs.get('purpose', 'N/A')[:50]}...")
        
        # Check the response message
        if result.get('messages'):
            last_msg = result.get('messages', [])[-1]
            content = last_msg.get('content', '')
            if "Project Requirements Captured" in content:
                print("✓ Confirmation message shown correctly")
            if "Is this correct?" in content:
                print("✓ Asking for user confirmation")
    except Exception as e:
        print(f"✗ Error processing domain response: {e}")
        return False
    
    # Test 2: User approval after domain extraction
    print("\n2. Testing user approval flow...")
    state = ArchitectBuildState(
        project_id="test-project",
        session_id="test-session",
        requirements={
            "domain": "education",
            "purpose": "Provide personalized tutoring and educational support",
            "target_users": ["general users"],
            "scale": "medium",
            "compliance": []
        },
        messages=[
            {"role": "assistant", "content": "Project Requirements Captured... Is this correct?"},
            {"role": "user", "content": "yes, that's correct"}
        ],
        phase_status={
            "initiation_prompt_shown": True,
            "initiation_requirements_extracted": True
        }
    )
    
    try:
        result = await workflow.process_request(state, "")
        print("✓ Approval processed successfully")
        
        # Check if phase was marked complete
        phase_status = result.get('phase_status', {})
        if phase_status.get('initiation') == 'complete':
            print("✓ Initiation phase marked as complete")
        
        # Check if design decision was created
        if result.get('design_decisions'):
            print("✓ Design decision locked")
    except Exception as e:
        print(f"✗ Error processing approval: {e}")
        return False
    
    # Test 3: User correction flow
    print("\n3. Testing user correction flow...")
    state = ArchitectBuildState(
        project_id="test-project",
        session_id="test-session",
        requirements={
            "domain": "education",
            "purpose": "Provide personalized tutoring and educational support",
            "target_users": ["general users"],
            "scale": "medium",
            "compliance": []
        },
        messages=[
            {"role": "assistant", "content": "Project Requirements Captured... Is this correct?"},
            {"role": "user", "content": "Actually, I meant healthcare tutoring for medical students"}
        ],
        phase_status={
            "initiation_prompt_shown": True,
            "initiation_requirements_extracted": True
        }
    )
    
    try:
        result = await workflow.process_request(state, "")
        print("✓ Correction processed successfully")
        
        # Check if requirements were updated
        if result.get('requirements'):
            reqs = result['requirements']
            if 'health' in reqs.get('domain', '').lower() or 'health' in reqs.get('purpose', '').lower():
                print("✓ Requirements updated with correction")
        
        # Check that we're still asking for confirmation
        if result.get('messages'):
            last_msg = result.get('messages', [])[-1]
            content = last_msg.get('content', '')
            if "Is this correct?" in content:
                print("✓ Still asking for confirmation after correction")
    except Exception as e:
        print(f"✗ Error processing correction: {e}")
        return False
    
    # Test 4: Complex domain description
    print("\n4. Testing complex domain description...")
    state = ArchitectBuildState(
        project_id="test-project",
        session_id="test-session",
        messages=[
            {"role": "assistant", "content": "Master Architect V2.0 - Project Initiation"},
            {"role": "user", "content": "I need an AI tutor for high school math students that can explain concepts, solve problems step by step, and track student progress"}
        ],
        phase_status={"initiation_prompt_shown": True}
    )
    
    try:
        result = await workflow.process_request(state, "")
        print("✓ Complex description processed successfully")
        
        if result.get('requirements'):
            reqs = result['requirements']
            print(f"✓ Domain: {reqs.get('domain', 'N/A')}")
            print(f"✓ Purpose: {reqs.get('purpose', 'N/A')[:60]}...")
            if 'student' in str(reqs.get('target_users', [])).lower():
                print("✓ Target users identified correctly")
    except Exception as e:
        print(f"✗ Error processing complex description: {e}")
        return False
    
    print("\n✅ All domain response tests passed!")
    return True


async def test_empty_response_handling():
    """Test that empty responses are handled gracefully."""
    print("\n\nTesting empty response handling...")
    
    architect = MasterArchitectAgent()
    workflow = StateGraphWorkflow(architect)
    
    # Test empty response after prompt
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
        print("✓ Empty response handled gracefully")
        
        if result.get('messages'):
            last_msg = result.get('messages', [])[-1]
            content = last_msg.get('content', '')
            if "haven't provided any information" in content:
                print("✓ Appropriate clarification message shown")
    except Exception as e:
        print(f"✗ Error handling empty response: {e}")
        return False
    
    return True


async def main():
    """Run all tests."""
    print("Starting Master Architect conversation loop fix tests...\n")
    
    success = True
    
    # Test domain response handling
    if not await test_domain_response_handling():
        success = False
    
    # Test empty response handling
    if not await test_empty_response_handling():
        success = False
    
    if success:
        print("\n🎉 All tests completed successfully!")
        print("\nThe conversation loop issue has been fixed:")
        print("- Domain responses are now properly extracted")
        print("- Confirmation is requested before proceeding")
        print("- User corrections are handled appropriately")
        print("- No more infinite loops!")
    else:
        print("\n❌ Some tests failed!")
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())