#!/usr/bin/env python3
"""Debug script to understand agent name resolution."""

from agents.master_architect.adk_integration.agent_factory_v2 import AGENT_NAME_MAPPING
from agents.master_architect.routing.agent_definitions_v2 import UNIVERSAL_24_AGENTS

print("=== Agent Name Mapping ===")
for short_name, full_name in sorted(AGENT_NAME_MAPPING.items()):
    print(f"{short_name:<30} -> {full_name}")

print("\n=== Actual Agent Names in System ===")
for agent_id, agent_def in UNIVERSAL_24_AGENTS.items():
    print(f"ID: {agent_id:2d} - {agent_def.name}")

print("\n=== Testing Name Resolution ===")
test_names = [
    "Memory Manager",
    "Security Manager", 
    "Natural Language Interface",
    "Knowledge Manager",
    "API Manager"
]

for name in test_names:
    name_lower = name.lower()
    if name_lower in AGENT_NAME_MAPPING:
        mapped = AGENT_NAME_MAPPING[name_lower]
        print(f"✅ '{name}' -> '{mapped}'")
    else:
        print(f"❌ '{name}' - No mapping found")
        # Try to find closest match
        for agent_def in UNIVERSAL_24_AGENTS.values():
            if name_lower in agent_def.name.lower():
                print(f"   Possible match: {agent_def.name}")