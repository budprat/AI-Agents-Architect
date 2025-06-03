#!/usr/bin/env python3
"""Debug ADK agent loading issue"""

import sys
import importlib
import os

print("=== ADK Agent Loading Debug ===")
print(f"Current working directory: {os.getcwd()}")
print(f"Python path: {sys.path[:3]}...")

# Test different import patterns
test_imports = [
    "calculator.agent",
    "calculator",
    "agents.calculator.agent",
    "agents.calculator",
]

for import_path in test_imports:
    try:
        module = importlib.import_module(import_path)
        has_root_agent = hasattr(module, 'root_agent')
        print(f"✓ {import_path}: imported, has root_agent: {has_root_agent}")
        
        # Check for agent attribute
        if hasattr(module, 'agent'):
            agent_module = getattr(module, 'agent')
            if hasattr(agent_module, 'root_agent'):
                print(f"  → Found root_agent via agent attribute")
    except Exception as e:
        print(f"✗ {import_path}: {type(e).__name__}: {str(e)}")

# Check actual file structure
print("\n=== File Structure ===")
if os.path.exists("agents/calculator/agent.py"):
    print("✓ agents/calculator/agent.py exists")
    
    # Try to import and check content
    sys.path.insert(0, '.')
    try:
        from agents.calculator import agent as calc_agent
        print(f"✓ Can import from current dir")
        print(f"✓ Has root_agent: {hasattr(calc_agent, 'root_agent')}")
    except Exception as e:
        print(f"✗ Import from current dir failed: {e}")