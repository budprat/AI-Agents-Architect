#!/usr/bin/env python3
"""List all available agents and their details."""

from agents.master_architect.routing.agent_definitions_v2 import UNIVERSAL_24_AGENTS

print("ALL 24 UNIVERSAL AGENTS")
print("=" * 80)

for agent_id, agent_def in UNIVERSAL_24_AGENTS.items():
    print(f"\nID: {agent_def.id}")
    print(f"Name: {agent_def.name}")
    print(f"Category: {agent_def.category}")
    print(f"Keywords: {', '.join(agent_def.keywords[:3])}...")
    print(f"Tools: {len(agent_def.tools)} tools")
    print("-" * 40)

print(f"\nTotal agents: {len(UNIVERSAL_24_AGENTS)}")