#!/usr/bin/env python3
"""Detailed import test to find the blocking import"""

import sys
import time

def test_import(module_name, description=""):
    """Test importing a module with timing"""
    print(f"\nTesting import: {module_name}")
    if description:
        print(f"  Description: {description}")
    
    start_time = time.time()
    try:
        __import__(module_name)
        elapsed = time.time() - start_time
        print(f"  ✓ Success in {elapsed:.2f}s")
        return True
    except Exception as e:
        elapsed = time.time() - start_time
        print(f"  ✗ Failed in {elapsed:.2f}s: {e}")
        import traceback
        traceback.print_exc()
        return False

print("=== Detailed Import Testing ===")

# Test base imports
test_import("agents.master_architect.models", "Data models")
test_import("agents.master_architect.sub_agents.base_sub_agent", "Base sub-agent")

# Test individual sub-agents
test_import("agents.master_architect.sub_agents.domain_analyzer_v2", "Domain analyzer")
test_import("agents.master_architect.sub_agents.ethics_guardian", "Ethics guardian")
test_import("agents.master_architect.sub_agents.module_selector", "Module selector")

# Test registry
test_import("agents.master_architect.sub_agents.sub_agent_registry", "Sub-agent registry")

# Test workflows
test_import("agents.master_architect.workflows.state_graph_workflow", "State graph workflow")

# Test conversation components
test_import("agents.master_architect.conversation.state_engine", "State engine")
test_import("agents.master_architect.conversation.clarification_engine", "Clarification engine")
test_import("agents.master_architect.conversation.reasoning_loops", "Reasoning loops")
test_import("agents.master_architect.conversation.pipeline_orchestrator", "Pipeline orchestrator")
test_import("agents.master_architect.conversation.conversation_bridge", "Conversation bridge")
test_import("agents.master_architect.conversation.conversation_orchestrator", "Conversation orchestrator")

# Test main module
test_import("agents.master_architect.architect_core_v2", "Main architect v2")

print("\n=== Import Testing Complete ===")