#!/usr/bin/env python3
"""Test script to verify Master Architect imports and initialization"""

import sys
import os
sys.path.insert(0, os.path.abspath('.'))

try:
    print("Testing Master Architect imports...")
    
    # Test basic imports
    from agents.master_architect.architect_core import MasterArchitectAgent
    print("✓ Successfully imported MasterArchitectAgent")
    
    from agents.master_architect.models import WorkflowStep
    print("✓ Successfully imported WorkflowStep")
    
    # Test initialization
    print("\nTesting Master Architect initialization...")
    architect = MasterArchitectAgent()
    print("✓ Successfully initialized MasterArchitectAgent")
    
    # Test workflow steps
    print("\nAvailable workflow steps:")
    for step in WorkflowStep:
        print(f"  - {step.value}")
    
    print("\n✅ All tests passed! Master Architect is ready to use.")
    
except Exception as e:
    print(f"\n❌ Error: {e}")
    import traceback
    traceback.print_exc()