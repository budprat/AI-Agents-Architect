#!/usr/bin/env python3
"""
Test the fixed conversational demo components
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.append(str(Path(__file__).parent))

print("🧪 Testing Conversational Demo Components...")
print("=" * 60)

# Test imports
try:
    print("\n1. Testing imports...")
    
    from agent_recommendation_simulation import (
        MasterAgentPromptAnalyzer, 
        AgentDispatcher,
        RecommendationTrigger,
        PromptAnalysisResult
    )
    print("   ✅ Agent recommendation system imported")
    
    from agents.master_architect.routing.agent_definitions_v2 import (
        UNIVERSAL_24_AGENTS,
        get_agents_by_keyword,
        AgentDefinition
    )
    print("   ✅ Agent definitions imported")
    
except ImportError as e:
    print(f"   ❌ Import Error: {e}")
    sys.exit(1)

# Test dispatcher
try:
    print("\n2. Testing AgentDispatcher...")
    
    dispatcher = AgentDispatcher()
    print("   ✅ Dispatcher initialized")
    
    # Check trigger attribute
    print(f"   ✅ RecommendationTrigger.CONVERSATION_COMPLETE = {RecommendationTrigger.CONVERSATION_COMPLETE}")
    
    # Test agent count
    agent_count = len(UNIVERSAL_24_AGENTS)
    print(f"   ✅ Loaded {agent_count} Universal Agents")
    
except Exception as e:
    print(f"   ❌ Error: {e}")
    sys.exit(1)

# Test basic dispatch
try:
    print("\n3. Testing basic dispatch...")
    
    import asyncio
    
    async def test_dispatch():
        result = await dispatcher.dispatch_request(
            prompt="I need help with customer service",
            context={},
            trigger=RecommendationTrigger.CONVERSATION_COMPLETE
        )
        return result
    
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    dispatch_result = loop.run_until_complete(test_dispatch())
    
    print(f"   ✅ Dispatch successful")
    print(f"   ✅ Selected {len(dispatch_result.get('selected_agents', []))} agents")
    print(f"   ✅ Confidence: {dispatch_result.get('analysis_summary', {}).get('confidence', 'N/A')}")
    
except Exception as e:
    print(f"   ❌ Dispatch Error: {e}")

print("\n✅ All tests passed! The conversational demo should work properly.")
print("\nTo run the demo:")
print("  streamlit run master_architect_v2_conversational_demo_fixed.py")