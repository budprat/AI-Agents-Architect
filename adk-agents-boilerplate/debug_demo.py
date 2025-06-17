#!/usr/bin/env python3
"""Debug demo script"""

import sys
print("Python path:")
for p in sys.path:
    print(f"  {p}")

print("\nTrying to import step by step...")

# Step 1: Import sys modules
print("1. Importing sys modules...")
import asyncio
import logging
print("   ✓ Success")

# Step 2: Set up logging
print("2. Setting up logging...")
logging.basicConfig(level=logging.DEBUG)
print("   ✓ Success")

# Step 3: Try importing agents
print("3. Importing agents package...")
try:
    import agents
    print("   ✓ Success")
    print(f"   agents.__file__ = {agents.__file__}")
except Exception as e:
    print(f"   ✗ Error: {e}")

# Step 4: Try importing master_architect
print("4. Importing master_architect...")
try:
    import agents.master_architect
    print("   ✓ Success")
except Exception as e:
    print(f"   ✗ Error: {e}")

print("\nDone.")