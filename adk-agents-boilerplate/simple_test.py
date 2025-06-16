#!/usr/bin/env python3
"""Simple test to debug import issues"""

import sys
import os
sys.path.insert(0, os.path.abspath('.'))

print("Step 1: Testing basic imports...")
try:
    import agents
    print("✓ agents module imported")
except Exception as e:
    print(f"✗ Error importing agents: {e}")

print("\nStep 2: Testing master_architect import...")
try:
    import agents.master_architect
    print("✓ agents.master_architect module imported")
except Exception as e:
    print(f"✗ Error importing agents.master_architect: {e}")

print("\nStep 3: Testing architect_core import...")
try:
    from agents.master_architect import architect_core
    print("✓ architect_core module imported")
except Exception as e:
    print(f"✗ Error importing architect_core: {e}")
    import traceback
    traceback.print_exc()

print("\nStep 4: Testing MasterArchitectAgent import...")
try:
    from agents.master_architect.architect_core import MasterArchitectAgent
    print("✓ MasterArchitectAgent imported successfully!")
except Exception as e:
    print(f"✗ Error importing MasterArchitectAgent: {e}")
    import traceback
    traceback.print_exc()