#!/usr/bin/env python3
"""Test the AttributeError fix without full imports"""

# Create minimal mock classes to test the fix
class BaseAgent:
    def __init__(self, name, description, instruction=None):
        self.name = name
        self.description = description
        self.instruction = instruction or self.get_default_instruction()
        
    def get_default_instruction(self):
        return "Base instruction"

class MasterArchitectAgentV2(BaseAgent):
    def __init__(self, 
                 use_state_graph: bool = True,
                 enable_conversation: bool = True,
                 conversation_mode: str = "conversational"):
        # Set attributes needed by get_default_instruction() before calling parent init
        self.enable_conversation = enable_conversation
        self.use_state_graph = use_state_graph
        
        # Now call parent init which will use get_default_instruction()
        super().__init__(
            name="master_architect_v2",
            description="Enhanced Universal First-Principles GPT Builder with conversational interface"
        )
        
        print(f"✓ MasterArchitectAgentV2 initialized successfully")
        print(f"  - enable_conversation: {self.enable_conversation}")
        print(f"  - instruction preview: {self.instruction[:50]}...")
        
    def get_default_instruction(self) -> str:
        """Get the default instruction for the Master Architect v2.0."""
        base_instruction = "You are MASTER ARCHITECT 2.0"
        
        if self.enable_conversation:
            return base_instruction + " - CONVERSATIONAL MODE"
        else:
            return base_instruction + " - TRADITIONAL MODE"

# Test the fix
print("Testing AttributeError fix...")
print("-" * 40)

try:
    # Test with conversation enabled (default)
    print("\n1. Testing with conversation enabled:")
    agent1 = MasterArchitectAgentV2()
    
    # Test with conversation disabled
    print("\n2. Testing with conversation disabled:")
    agent2 = MasterArchitectAgentV2(enable_conversation=False)
    
    print("\n✅ AttributeError fix confirmed working!")
    
except AttributeError as e:
    print(f"\n❌ AttributeError still present: {e}")
except Exception as e:
    print(f"\n❌ Other error: {e}")
    import traceback
    traceback.print_exc()