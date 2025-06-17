#!/usr/bin/env python3
"""Test sub-agent imports"""

import sys

print("Testing sub-agent imports...")

try:
    print("1. Importing BaseSubAgent...")
    from agents.master_architect.sub_agents.base_sub_agent import BaseSubAgent
    print("   ✓ Success")
    
    print("2. Importing DomainAnalyzerV2Agent...")
    from agents.master_architect.sub_agents.domain_analyzer_v2 import DomainAnalyzerV2Agent
    print("   ✓ Success")
    
    print("3. Importing EthicsGuardianAgent...")
    from agents.master_architect.sub_agents.ethics_guardian import EthicsGuardianAgent
    print("   ✓ Success")
    
    print("4. Importing ModuleSelectorAgent...")
    from agents.master_architect.sub_agents.module_selector import ModuleSelectorAgent
    print("   ✓ Success")
    
except Exception as e:
    print(f"   ✗ Error: {e}")
    import traceback
    traceback.print_exc()

print("Done.")