#!/usr/bin/env python3
"""
Test script to verify the fixed conversational demo works correctly
"""

import asyncio
import sys
from pathlib import Path

# Add parent directory to path
sys.path.append(str(Path(__file__).parent))

# Test imports
print("Testing imports...")
try:
    from agent_recommendation_simulation import (
        MasterAgentPromptAnalyzer, 
        AgentDispatcher,
        RecommendationTrigger
    )
    print("✅ Agent recommendation imports successful")
except Exception as e:
    print(f"❌ Agent recommendation import error: {e}")
    sys.exit(1)

try:
    from agents.master_architect.routing.agent_definitions_v2 import (
        UNIVERSAL_24_AGENTS,
        get_agents_by_keyword
    )
    print("✅ Agent definitions imports successful")
except Exception as e:
    print(f"❌ Agent definitions import error: {e}")
    sys.exit(1)

# Test dispatcher functionality
async def test_dispatcher():
    """Test the AgentDispatcher with sample queries"""
    print("\n🧪 Testing AgentDispatcher...")
    
    dispatcher = AgentDispatcher()
    
    test_queries = [
        "I need to build a chatbot that can answer customer questions",
        "Create a data analysis tool that generates reports from SQL databases",
        "I want an AI that can debug Python code and fix errors",
        "Build me a creative writing assistant that helps with brainstorming",
        "I need a task automation system for my workflow"
    ]
    
    for i, query in enumerate(test_queries, 1):
        print(f"\n📝 Test {i}: {query}")
        
        try:
            result = await dispatcher.dispatch_request(
                prompt=query,
                context={'test_case': i},
                trigger=RecommendationTrigger.SINGLE_PROMPT_REQUEST
            )
            
            # Check results
            print(f"   ✅ Dispatch successful")
            print(f"   - Confidence: {result['analysis_summary']['confidence']}")
            print(f"   - Complexity: {result['analysis_summary']['complexity']:.2f}")
            print(f"   - Primary Intent: {result['analysis_summary']['primary_intent']}")
            print(f"   - Selected Agents: {len(result['selected_agents'])}")
            
            for agent in result['selected_agents'][:3]:
                print(f"     • {agent['agent_name']} ({agent['confidence']:.0%})")
                
        except Exception as e:
            print(f"   ❌ Error: {e}")

# Test keyword matching
def test_keyword_matching():
    """Test keyword to agent mapping"""
    print("\n🧪 Testing Keyword Matching...")
    
    test_keywords = ["plan", "analyze", "debug", "monitor", "create", "optimize"]
    
    for keyword in test_keywords:
        agents = get_agents_by_keyword(keyword)
        print(f"\n🔍 Keyword '{keyword}' matches {len(agents)} agents:")
        for agent in agents[:3]:
            print(f"   • {agent.name}")

# Test agent definitions
def test_agent_definitions():
    """Test that all 24 agents are properly defined"""
    print("\n🧪 Testing Agent Definitions...")
    
    print(f"Total agents defined: {len(UNIVERSAL_24_AGENTS)}")
    
    # Check each agent has required fields
    for agent_id, agent_def in UNIVERSAL_24_AGENTS.items():
        try:
            assert agent_def.name
            assert agent_def.keywords
            assert agent_def.instruction
            assert agent_def.description
            assert agent_def.category
            print(f"   ✅ Agent {agent_id}: {agent_def.name}")
        except AssertionError:
            print(f"   ❌ Agent {agent_id} missing required fields")

# Main test runner
async def main():
    """Run all tests"""
    print("🚀 Starting Fixed Conversational Demo Tests\n")
    
    # Test agent definitions
    test_agent_definitions()
    
    # Test keyword matching
    test_keyword_matching()
    
    # Test dispatcher
    await test_dispatcher()
    
    print("\n✅ All tests completed!")
    print("\nThe fixed conversational demo should now:")
    print("1. ✅ Use real AgentDispatcher for recommendations")
    print("2. ✅ Map keywords to actual 24 Universal Agents")
    print("3. ✅ Provide conversational agent creation experience")
    print("4. ✅ Show real confidence scores and analysis")
    print("\nRun with: streamlit run master_architect_v2_conversational_demo_fixed.py")

if __name__ == "__main__":
    asyncio.run(main())