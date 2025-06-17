#!/usr/bin/env python3
"""Simple test to find blocking issue"""

print("Starting simple test...")

# Test 1: Basic imports
print("Test 1: Basic imports")
try:
    import asyncio
    import logging
    print("  ✓ Basic imports work")
except Exception as e:
    print(f"  ✗ Error: {e}")

# Test 2: Settings
print("\nTest 2: Settings")
try:
    from config.settings import settings
    print(f"  ✓ Settings loaded, langfuse enabled: {settings.langfuse.enabled}")
except Exception as e:
    print(f"  ✗ Error: {e}")

# Test 3: Models
print("\nTest 3: Models")
try:
    from agents.master_architect.models import AgentDesignSpec, CoreTask
    print("  ✓ Models imported")
except Exception as e:
    print(f"  ✗ Error: {e}")
    import traceback
    traceback.print_exc()

# Test 4: Sub-agents
print("\nTest 4: Sub-agents")
try:
    from agents.master_architect.sub_agents.base_sub_agent import BaseSubAgent
    print("  ✓ BaseSubAgent imported")
except Exception as e:
    print(f"  ✗ Error: {e}")

# Test 5: Module Registry
print("\nTest 5: Module Registry")
try:
    print("  Importing ModuleRegistry...")
    from agents.master_architect.modules.module_registry import ModuleRegistry
    print("  ✓ ModuleRegistry imported")
except Exception as e:
    print(f"  ✗ Error: {e}")
    import traceback
    traceback.print_exc()

print("\nTest complete.")