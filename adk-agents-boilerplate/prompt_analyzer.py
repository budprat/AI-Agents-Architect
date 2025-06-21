#!/usr/bin/env python3
"""
Master Agent Prompt Analyzer Script

Parses any user prompt, selects relevant special agents,
and optionally outputs an orchestration config for ADK.
"""

import re
import json

# -- 1. Agent Map --
AGENT_MAP = {
    1: "Goal Planner Agent",
    2: "Reasoning Engine Agent",
    3: "Memory & Recall Agent",
    4: "Pattern Recognition Agent",
    5: "Context Awareness Agent",
    6: "Continuous Learning Agent",
    7: "Tool Builder Agent",
    8: "Code Executor Agent",
    9: "Task Executor Agent",
    10: "Progress Monitoring Agent",
    11: "Resource Optimization Agent",
    12: "AI Safety Enforcer Agent",
    13: "Bias Detection Agent",
    14: "Interaction Manager Agent",
    15: "User Profiling Agent",
    16: "Emotional Intelligence Agent",
    17: "Data Retrieval Agent",
    18: "Report Generation Agent",
    19: "Quality Assurance Agent",
    20: "Error Handling Agent",
    21: "Creative Thinking Agent",
    22: "Real-time Response Agent",
    23: "Workflow Orchestration Agent",
    24: "Decision Support Agent"
}

# -- 2. Keyword→Agent rules --
KEYWORD_AGENT_RULES = {
    "plan": [1],
    "strategy": [1, 2],
    "goal": [1],
    "logic": [2],
    "reason": [2],
    "decision": [2, 24],
    "memory": [3],
    "history": [3],
    "replicate": [3],
    "pattern": [4],
    "trend": [4],
    "identify": [4],
    "context": [5],
    "understand": [5],
    "situation": [5],
    "learn": [6],
    "adapt": [6],
    "improve": [6],
    "tool": [7],
    "build": [7],
    "create": [7, 21],
    "code": [8],
    "execute": [8, 9],
    "run": [8, 9],
    "task": [9],
    "monitor": [10],
    "track": [10],
    "progress": [10],
    "optimize": [11],
    "resource": [11],
    "efficiency": [11],
    "safety": [12],
    "ethical": [12],
    "secure": [12],
    "bias": [13],
    "fairness": [13],
    "interact": [14],
    "interface": [14],
    "communicate": [14],
    "user": [15],
    "profile": [15],
    "personalize": [15],
    "emotion": [16],
    "feeling": [16],
    "empathy": [16],
    "data": [17],
    "retrieve": [17],
    "fetch": [17],
    "report": [18],
    "generate": [18],
    "summary": [18],
    "quality": [19],
    "test": [19],
    "validate": [19],
    "error": [20],
    "handle": [20],
    "exception": [20],
    "creative": [21],
    "idea": [21],
    "innovate": [21],
    "realtime": [22],
    "instant": [22],
    "live": [22],
    "workflow": [23],
    "orchestrate": [23],
    "coordinate": [23],
    "decide": [24],
    "recommend": [24],
    "suggest": [24],
    "content": [7, 9, 18, 21],
    "calendar": [1, 18],
    "schedule": [1, 10],
    "followers": [1, 10, 22],
    "brand": [15, 21],
    "viral": [22],
    "audience": [15],
    "business": [1, 2, 11],
    "niche": [4, 15, 17]
}

# -- 3. Contextual reasoning logic --
def infer_contextual_agents(prompt: str, selected: set) -> set:
    p = prompt.lower()
    
    # If planning timeline present (e.g., "90 days", "4-week")
    if re.search(r"\b\d+(-)?(week|day|month|year)\b", p) or "calendar" in p:
        selected.add(1)  # Goal Planner
        selected.add(18)  # Report Generation (for content calendar)
    
    # Growth or follower targets
    if "followers" in p or re.search(r"\b\d+k?\s*(followers|fans|audience)\b", p):
        selected.update([1, 10, 22])  # Goal Planner, Progress Monitoring, Real-time Response
    
    # Strategy replication
    if "replicate" in p or "like" in p or "similar to" in p:
        selected.add(3)  # Memory & Recall
        selected.add(4)  # Pattern Recognition
    
    # Content creation implied
    if "content" in p and ("formats" in p or "create" in p or "do" in p):
        selected.update([7, 9, 18, 21])  # Tool Builder, Task Executor, Report Generation, Creative Thinking
    
    # Business/entrepreneurship context
    if "business" in p or "entrepreneur" in p or "startup" in p:
        selected.update([1, 2, 11])  # Goal Planner, Reasoning Engine, Resource Optimization
    
    # Analytics/metrics implied
    if "analytics" in p or "metrics" in p or "measure" in p or "track" in p:
        selected.update([10, 17, 18])  # Progress Monitoring, Data Retrieval, Report Generation
    
    # Social media context
    if any(platform in p for platform in ["twitter", "youtube", "instagram", "tiktok", "social"]):
        selected.update([14, 15, 22])  # Interaction Manager, User Profiling, Real-time Response
    
    return selected

# -- 4. Prompt analysis --
def parse_prompt(prompt: str):
    selected = set()
    p = prompt.lower()
    
    # First pass: direct keyword matching
    for kw, agents in KEYWORD_AGENT_RULES.items():
        if kw in p:
            selected.update(agents)
    
    # Second pass: contextual inference
    selected = infer_contextual_agents(prompt, selected)
    
    return sorted(selected)

# -- 5. Render agent table with reasoning --
def render_agent_table(agent_ids, prompt):
    print("\n🎯 Agent Mapping Table:")
    print("=" * 70)
    print(f"{'ID':>3} | {'Agent Name':<35} | Why Selected")
    print("-" * 70)
    
    p = prompt.lower()
    for aid in agent_ids:
        # Find which keywords triggered this agent
        triggers = []
        for kw, agents in KEYWORD_AGENT_RULES.items():
            if aid in agents and kw in p:
                triggers.append(kw)
        
        # Add contextual reasons
        if aid == 1 and re.search(r"\b\d+(-)?(week|day|month|year)\b", p):
            triggers.append("timeline planning")
        if aid == 3 and "replicate" in p:
            triggers.append("strategy replication")
        if aid == 18 and "calendar" in p:
            triggers.append("content calendar")
        if aid == 22 and "followers" in p:
            triggers.append("audience growth")
        
        reason = f"[{', '.join(triggers[:3])}{'...' if len(triggers) > 3 else ''}]" if triggers else "[contextual]"
        print(f"{aid:>3} | {AGENT_MAP[aid]:<35} | {reason}")
    
    print("-" * 70)
    print(f"Total agents selected: {len(agent_ids)}")
    print()

# -- 6. Generate ADK config snippet --
def generate_adk_config(agent_ids):
    config = {
        "agents": [
            {
                "id": aid,
                "name": AGENT_MAP[aid],
                "type": "Agent"
            } 
            for aid in agent_ids
        ],
        "orchestration": {
            "mode": "parallel" if len(agent_ids) > 3 else "sequential",
            "coordinator": "Multi-Agent Collaboration Router" if len(agent_ids) > 5 else None
        }
    }
    return json.dumps(config, indent=2)

# === CLI Interface ===
if __name__ == "__main__":
    import sys
    
    # Test with the Dan Koe example if no arguments provided
    if len(sys.argv) == 1:
        prompt = """Been seeing Dan Koe's stuff everyone on 1 man business. 
        I'm trying to replicate that strategy but for another niche. 
        What niche would that be and what are the content formats i should do? 
        Bonus points if you give me a little content calendar. 
        I want 100,000 followers within 90 days"""
    else:
        prompt = " ".join(sys.argv[1:])
    
    print(f"\n📝 Analyzing prompt: \"{prompt[:100]}{'...' if len(prompt) > 100 else ''}\"")
    
    agents = parse_prompt(prompt)
    render_agent_table(agents, prompt)
    
    print("\n📋 ADK Orchestration Config:")
    print(generate_adk_config(agents))
    
    # Show keyword analysis
    print("\n🔍 Keyword Analysis:")
    p = prompt.lower()
    found_keywords = []
    for kw in KEYWORD_AGENT_RULES.keys():
        if kw in p:
            found_keywords.append(kw)
    print(f"Keywords found: {', '.join(found_keywords)}")