#!/usr/bin/env python3
"""Minimal import test"""

import sys
import os

# Add the project directory to the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print("Starting import...")

try:
    # First let's just try importing the package without the class
    import agents.master_architect.architect_core_v2
    print("Module import successful!")
    
    # Now try importing the class
    from agents.master_architect.architect_core_v2 import MasterArchitectAgentV2
    print("Class import successful!")
    
except Exception as e:
    print(f"Import failed: {e}")
    import traceback
    traceback.print_exc()

print("Done.")