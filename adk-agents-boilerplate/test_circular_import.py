#!/usr/bin/env python3
"""Test for circular imports"""

import sys

# Track imports
imported = set()

def custom_import(name, globals=None, locals=None, fromlist=(), level=0):
    if name.startswith('agents'):
        print(f"Importing: {name}")
        if name in imported:
            print(f"  WARNING: Already imported {name} - possible circular import!")
        imported.add(name)
    return original_import(name, globals, locals, fromlist, level)

original_import = __builtins__.__import__
__builtins__.__import__ = custom_import

try:
    print("Testing import of agents.master_architect.models...")
    from agents.master_architect.models import AgentDesignSpec
    print("Success!")
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()