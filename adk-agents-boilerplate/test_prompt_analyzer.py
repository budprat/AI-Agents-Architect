#!/usr/bin/env python3
"""Test the prompt analyzer with various examples"""

import subprocess
import sys

test_prompts = [
    "Build me a 4-week content strategy to grow a personal brand like Dan Koe to 100K followers",
    "I need help debugging an error in my Python code",
    "Create a comprehensive marketing plan with analytics and metrics",
    "Help me build an AI chatbot for customer service",
    "I want to automate my daily tasks and workflows"
]

print("🧪 Testing Master Agent Prompt Analyzer")
print("=" * 70)

for i, prompt in enumerate(test_prompts, 1):
    print(f"\n\nTest Case {i}:")
    print(f"Prompt: {prompt}")
    print("-" * 50)
    
    # Run the analyzer
    result = subprocess.run(
        [sys.executable, "prompt_analyzer.py", prompt],
        capture_output=True,
        text=True
    )
    
    # Extract key results
    lines = result.stdout.split('\n')
    agents_found = False
    agent_count = 0
    
    for line in lines:
        if "Total agents selected:" in line:
            agent_count = int(line.split(":")[1].strip())
            print(f"✅ Agents selected: {agent_count}")
        elif line.strip() and "|" in line and not line.startswith("-") and not line.startswith("ID"):
            if not agents_found:
                print("\nSelected Agents:")
                agents_found = True
            # Extract agent info
            parts = line.split("|")
            if len(parts) >= 3:
                agent_id = parts[0].strip()
                agent_name = parts[1].strip()
                reason = parts[2].strip()
                print(f"  - {agent_name} {reason}")

print("\n\n✅ All test cases completed!")