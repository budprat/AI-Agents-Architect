#!/usr/bin/env python3
"""
Integration script to use the prompt analyzer in conversational interfaces
This can be imported and used in any demo that needs proper agent selection
"""

from typing import Dict, List, Any, Tuple
from prompt_analyzer import parse_prompt, AGENT_MAP, KEYWORD_AGENT_RULES
import json

def analyze_and_select_agents(prompt: str) -> Dict[str, Any]:
    """
    Analyze a prompt and return selected agents with full details
    
    Returns:
        {
            "selected_agents": [
                {
                    "agent_id": 1,
                    "agent_name": "Goal Planner Agent",
                    "confidence": 0.95,
                    "matched_keywords": ["strategy", "plan"],
                    "reasoning": {
                        "keyword_matches": ["strategy", "plan"],
                        "contextual": "timeline planning detected"
                    },
                    "suitability_explanation": "Perfect for strategic planning and goal setting"
                }
            ],
            "analysis_summary": {
                "confidence": "high",
                "complexity": 0.8,
                "total_agents": 13,
                "keywords_found": ["strategy", "replicate", "content", ...]
            },
            "adk_config": {...}
        }
    """
    
    # Get selected agent IDs
    selected_agent_ids = parse_prompt(prompt)
    
    # Build detailed agent information
    selected_agents = []
    p = prompt.lower()
    
    for agent_id in selected_agent_ids:
        agent_name = AGENT_MAP.get(agent_id, f"Agent {agent_id}")
        
        # Find keyword matches
        matched_keywords = []
        for kw, agents in KEYWORD_AGENT_RULES.items():
            if agent_id in agents and kw in p:
                matched_keywords.append(kw)
        
        # Calculate confidence based on matches
        confidence = min(0.95, 0.5 + len(matched_keywords) * 0.15)
        
        # Build reasoning
        reasoning = {
            "keyword_matches": matched_keywords,
            "contextual": "contextual reasoning" if not matched_keywords else None
        }
        
        # Generate suitability explanation
        suitability = f"Selected for: {', '.join(matched_keywords[:3])}"
        if len(matched_keywords) > 3:
            suitability += f" and {len(matched_keywords) - 3} more keywords"
        
        selected_agents.append({
            "agent_id": agent_id,
            "agent_name": agent_name,
            "confidence": confidence,
            "matched_keywords": matched_keywords,
            "reasoning": reasoning,
            "suitability_explanation": suitability
        })
    
    # Calculate summary metrics
    total_keywords = []
    for kw in KEYWORD_AGENT_RULES.keys():
        if kw in p:
            total_keywords.append(kw)
    
    complexity = min(1.0, len(selected_agent_ids) / 10.0)
    confidence_level = "high" if len(selected_agent_ids) > 5 else "medium" if len(selected_agent_ids) > 2 else "low"
    
    # Generate ADK config
    adk_config = {
        "agents": [
            {
                "id": agent["agent_id"],
                "name": agent["agent_name"],
                "type": "Agent"
            } 
            for agent in selected_agents
        ],
        "orchestration": {
            "mode": "parallel" if len(selected_agents) > 3 else "sequential",
            "coordinator": "Multi-Agent Collaboration Router" if len(selected_agents) > 5 else None
        }
    }
    
    return {
        "selected_agents": selected_agents,
        "analysis_summary": {
            "confidence": confidence_level,
            "complexity": complexity,
            "total_agents": len(selected_agents),
            "keywords_found": total_keywords
        },
        "adk_config": adk_config,
        "processing_time_ms": 50  # Simulated
    }

def format_agent_recommendations_for_display(analysis_result: Dict[str, Any]) -> str:
    """Format analysis results for display in conversational UI"""
    
    agents = analysis_result["selected_agents"]
    summary = analysis_result["analysis_summary"]
    
    output = []
    output.append(f"🎯 Found {summary['total_agents']} relevant agents")
    output.append(f"📊 Confidence: {summary['confidence']}")
    output.append(f"🔍 Keywords: {', '.join(summary['keywords_found'][:5])}")
    output.append("\nSelected Agents:")
    
    for i, agent in enumerate(agents[:5], 1):  # Show top 5
        output.append(f"\n{i}. {agent['agent_name']} ({agent['confidence']:.0%} match)")
        output.append(f"   Keywords: {', '.join(agent['matched_keywords'][:3])}")
    
    if len(agents) > 5:
        output.append(f"\n... and {len(agents) - 5} more agents")
    
    return "\n".join(output)

# Demo usage
if __name__ == "__main__":
    test_prompt = """Been seeing Dan Koe's stuff everyone on 1 man business. 
    I'm trying to replicate that strategy but for another niche. 
    What niche would that be and what are the content formats i should do? 
    Bonus points if you give me a little content calendar. 
    I want 100,000 followers within 90 days"""
    
    print("🧪 Testing Integration Script")
    print("=" * 70)
    
    result = analyze_and_select_agents(test_prompt)
    
    print(f"\nPrompt: {test_prompt[:80]}...")
    print(format_agent_recommendations_for_display(result))
    
    print("\n\nADK Config:")
    print(json.dumps(result["adk_config"], indent=2))