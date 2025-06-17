#!/usr/bin/env python3
"""Test specific imports to isolate the issue"""

import signal
import sys

def timeout_handler(signum, frame):
    print("\n✗ Import timed out!")
    sys.exit(1)

def test_import_with_timeout(module_name, timeout=3):
    """Test import with timeout"""
    print(f"\nTesting: {module_name}...", end="", flush=True)
    
    # Set timeout
    signal.signal(signal.SIGALRM, timeout_handler)
    signal.alarm(timeout)
    
    try:
        __import__(module_name)
        signal.alarm(0)  # Cancel timeout
        print(" ✓ Success")
        return True
    except Exception as e:
        signal.alarm(0)  # Cancel timeout
        print(f" ✗ Error: {e}")
        return False

print("=== Testing specific imports ===")

# Test individual modules
modules = [
    "pydantic",
    "config.settings",
    "agents.base_agent",
    "agents.master_architect.models",
    "agents.master_architect.sub_agents.base_sub_agent",
    "agents.master_architect.sub_agents.domain_analyzer_v2",
    "agents.master_architect.sub_agents.ethics_guardian",
    "agents.master_architect.modules.module_registry",
    "agents.master_architect.builders.agent_builder",
    "agents.master_architect.orchestrators.interactive_planner",
    "agents.master_architect.workflows.first_principles_workflow",
]

for module in modules:
    test_import_with_timeout(module)

print("\n=== Import testing complete ===")