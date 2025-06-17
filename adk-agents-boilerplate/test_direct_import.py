#!/usr/bin/env python3
"""Test direct import to bypass circular dependencies"""

import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print("Testing direct imports...")

try:
    # Import models directly
    print("1. Importing models...")
    import agents.master_architect.models
    print("   ✓ Models imported")
    
    # Import conversation mode
    print("2. Importing ConversationMode...")
    from agents.master_architect.conversation.conversation_orchestrator import ConversationMode
    print("   ✓ ConversationMode imported")
    
    # Import MasterArchitectAgentV2 directly
    print("3. Importing MasterArchitectAgentV2...")
    from agents.master_architect.architect_core_v2 import MasterArchitectAgentV2
    print("   ✓ MasterArchitectAgentV2 imported")
    
    print("\nAll imports successful!")
    
except Exception as e:
    print(f"\nError: {e}")
    import traceback
    traceback.print_exc()