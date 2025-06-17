#!/usr/bin/env python3
"""Test imports step by step"""

import sys
import traceback

def test_import(module_path, class_name=None):
    try:
        print(f"Testing import: {module_path}", end="")
        if class_name:
            print(f".{class_name}", end="")
        print("...")
        
        module = __import__(module_path, fromlist=[class_name] if class_name else [])
        if class_name:
            getattr(module, class_name)
        
        print("  ✓ Success")
        return True
    except Exception as e:
        print(f"  ✗ Error: {e}")
        traceback.print_exc()
        return False

print("=== Testing Master Architect v2.0 Imports ===\n")

# Test base imports
test_import("config.settings", "settings")
test_import("agents.master_architect.models", "AgentDesignSpec")

# Test conversation components
test_import("agents.master_architect.conversation.state_engine", "ConversationalStateEngine")
test_import("agents.master_architect.conversation.clarification_engine", "ClarificationEngine")
test_import("agents.master_architect.conversation.reasoning_loops", "ReasoningLoops")
test_import("agents.master_architect.conversation.pipeline_orchestrator", "PipelineOrchestrator")

# Test sub-agents
test_import("agents.master_architect.sub_agents.domain_analyzer_v2", "DomainAnalyzerV2Agent")

# Test builders
test_import("agents.master_architect.builders.agent_builder", "AgentBuilder")

# Test preview
test_import("agents.master_architect.preview.chat_preview_v2", "ChatPreviewV2")

# Test conversation orchestrator
test_import("agents.master_architect.conversation.conversation_orchestrator", "ConversationOrchestrator")

# Test main architect
test_import("agents.master_architect.architect_core_v2", "MasterArchitectAgentV2")

print("\n=== Import Test Complete ===")