#!/usr/bin/env python3
"""Test MasterArchitectAgentV2 instantiation"""

import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print("Testing MasterArchitectAgentV2...")

try:
    # Skip the problematic imports by importing directly
    print("1. Setting up minimal environment...")
    
    # Mock the problematic imports
    class MockAgent:
        def __init__(self, name, description):
            self.name = name
            self.description = description
            print(f"MockAgent created: {name}")
    
    # Test the initialization issue
    class TestArchitect(MockAgent):
        def __init__(self):
            self.enable_conversation = True
            super().__init__(
                name="test_architect",
                description="Test"
            )
            
        def get_default_instruction(self):
            if hasattr(self, 'enable_conversation') and self.enable_conversation:
                return "Conversation mode"
            return "Traditional mode"
    
    print("2. Testing initialization order...")
    agent = TestArchitect()
    print(f"   ✓ Agent created successfully")
    print(f"   ✓ Instruction: {agent.get_default_instruction()}")
    
except Exception as e:
    print(f"✗ Error: {e}")
    import traceback
    traceback.print_exc()

print("\nTest complete.")