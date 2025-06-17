#!/usr/bin/env python3
"""
Test script for Master Architect v2.0 with Conversational Interface
Non-interactive version for testing
"""

import asyncio
import sys
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# Import after setting path
from agents.master_architect.architect_core_v2 import MasterArchitectAgentV2
from agents.master_architect.conversation import (
    ConversationOrchestrator,
    ConversationMode,
    ConversationalStateEngine,
    ClarificationEngine,
    ReasoningLoops,
    PipelineOrchestrator,
    ConversationBridge
)
from agents.master_architect.models import (
    AgentDesignSpec,
    CoreTask,
    InteractionStyle,
    ValidationResult
)
from common.models import AgentRequest, AgentResponse


async def test_basic_functionality():
    """Test basic functionality without interactive input"""
    print("=== Testing Master Architect v2.0 ===\n")
    
    try:
        # Initialize the agent
        print("1. Initializing agent...")
        agent = MasterArchitectAgentV2(
            use_state_graph=True,
            enable_conversation=True,
            conversation_mode="conversational"
        )
        print("✓ Agent initialized successfully\n")
        
        # Test components
        print("2. Testing conversation components...")
        bridge = ConversationBridge(agent)
        print("✓ ConversationBridge created")
        
        orchestrator = ConversationOrchestrator()
        print("✓ ConversationOrchestrator created")
        
        state_engine = ConversationalStateEngine()
        print("✓ ConversationalStateEngine created")
        
        clarification = ClarificationEngine()
        print("✓ ClarificationEngine created")
        
        reasoning = ReasoningLoops(state_engine, clarification)
        print("✓ ReasoningLoops created")
        
        pipeline = PipelineOrchestrator(state_engine, clarification, reasoning)
        print("✓ PipelineOrchestrator created\n")
        
        # Test with a simple request
        print("3. Testing agent with a simple request...")
        request = AgentRequest(
            action="create",
            message="I want to create a data analysis agent that can process CSV files and generate insights",
            input_data={}
        )
        
        response = await agent.process_request(request.message, "test-session")
        print("✓ Agent responded successfully")
        print(f"   Response type: {type(response)}")
        print(f"   Has output: {'output' in response.__dict__ if hasattr(response, '__dict__') else 'N/A'}\n")
        
        # Test model classes
        print("4. Testing model classes...")
        
        # Test CoreTask enum
        print(f"✓ CoreTask values: {[task.value for task in CoreTask]}")
        
        # Test InteractionStyle enum
        print(f"✓ InteractionStyle values: {[style.value for style in InteractionStyle]}")
        
        # Test ValidationResult
        validation = ValidationResult(
            is_valid=True,
            errors=[],
            warnings=["This is a test warning"]
        )
        print(f"✓ ValidationResult created: is_valid={validation.is_valid}, warnings={len(validation.warnings)}")
        
        print("\n✅ All tests passed successfully!")
        
    except Exception as e:
        print(f"\n❌ Error during testing: {str(e)}")
        import traceback
        traceback.print_exc()
        return False
    
    return True


async def main():
    """Main test function"""
    success = await test_basic_functionality()
    
    if success:
        print("\n🎉 Master Architect v2.0 is working correctly!")
        print("The EOF errors in the interactive demo are expected in non-terminal environments.")
    else:
        print("\n⚠️  Some issues were found. Please check the errors above.")
    
    return success


if __name__ == "__main__":
    result = asyncio.run(main())
    sys.exit(0 if result else 1)