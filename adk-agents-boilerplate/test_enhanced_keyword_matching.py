#!/usr/bin/env python3
"""Test script to verify enhanced keyword matching works correctly"""

import asyncio
from enhanced_agent_dispatcher import get_enhanced_dispatcher
from agent_recommendation_simulation import RecommendationTrigger

async def test_dan_koe_prompt():
    """Test the Dan Koe prompt that was failing"""
    
    # The problematic prompt
    test_prompt = """Been seeing Dan Koe's stuff everyone on 1 man business. 
    I'm trying to replicate that strategy but for another niche. 
    What niche would that be and what are the content formats i should do? 
    Bonus points if you give me a little content calendar. 
    I want 100,000 followers within 90 days"""
    
    print("Testing Enhanced Keyword Matching")
    print("=" * 80)
    print(f"Prompt: {test_prompt}")
    print("=" * 80)
    
    # Get enhanced dispatcher
    dispatcher = get_enhanced_dispatcher()
    
    # Dispatch the request
    result = await dispatcher.dispatch_request(
        prompt=test_prompt,
        context={},
        trigger=RecommendationTrigger.SINGLE_PROMPT_REQUEST
    )
    
    print("\n📊 Analysis Summary:")
    print(f"Confidence: {result['analysis_summary']['confidence']}")
    print(f"Complexity: {result['analysis_summary']['complexity']:.1%}")
    print(f"Primary Intent: {result['analysis_summary']['primary_intent']}")
    
    # First show the analysis details
    print("\n🔍 Analysis Details:")
    if 'dispatch_results' in result:
        latest_analysis = dispatcher.prompt_analyzer._analysis_cache
        if latest_analysis:
            # Get the last analysis result
            last_key = list(latest_analysis.keys())[-1] if latest_analysis else None
            if last_key and last_key in latest_analysis:
                analysis_result = latest_analysis[last_key]
                print(f"Recommended agents from analysis: {len(analysis_result.recommended_agents)}")
                for agent in analysis_result.recommended_agents[:5]:
                    print(f"  - {agent['agent_name']} ({agent['confidence']:.0%})")
    
    print("\n🎯 Selected Agents (after routing):")
    selected_agents = result.get('selected_agents', [])
    
    if not selected_agents:
        print("❌ No agents selected!")
        
        # Check dispatch plan status
        plan = result.get('dispatch_plan', {})
        print(f"\nDispatch Plan Status: {plan.get('status', 'unknown')}")
        if plan.get('reason'):
            print(f"Reason: {plan['reason']}")
    else:
        for i, agent in enumerate(selected_agents, 1):
            print(f"\n{i}. {agent['agent_name']}")
            print(f"   Confidence: {agent['confidence']:.0%}")
            
            # Show matched keywords
            if 'reasoning' in agent:
                keywords = agent['reasoning'].get('keyword_matches', [])
                if keywords:
                    print(f"   Keywords: {', '.join(keywords)}")
                print(f"   Total Score: {agent['reasoning'].get('total_score', 0):.2f}")
            
            # Show availability
            if 'availability' in agent:
                print(f"   Status: {agent['availability']['status']}")
    
    # Show routing decision
    routing = result.get('routing_decision', {})
    print(f"\n📍 Routing Decision:")
    print(f"Rule: {routing.get('rule_applied', 'unknown')}")
    print(f"Action: {routing.get('action', 'unknown')}")
    
    # Show next steps
    if result.get('recommended_next_steps'):
        print("\n📝 Recommended Next Steps:")
        for step in result['recommended_next_steps']:
            print(f"- {step}")
    
    return result

def main():
    """Run the test"""
    asyncio.run(test_dan_koe_prompt())

if __name__ == "__main__":
    main()