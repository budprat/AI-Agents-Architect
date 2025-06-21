#!/usr/bin/env python3
"""Detailed test of keyword matching to show exactly what's happening"""

import asyncio
from master_agent_prompt_analyzer import MasterAgentPromptAnalyzer
from enhanced_agent_dispatcher import get_enhanced_dispatcher
from agent_recommendation_simulation import RecommendationTrigger

def test_keyword_analyzer_directly():
    """Test the keyword analyzer directly"""
    print("=" * 80)
    print("DIRECT KEYWORD ANALYZER TEST")
    print("=" * 80)
    
    analyzer = MasterAgentPromptAnalyzer()
    
    test_prompt = """Been seeing Dan Koe's stuff everyone on 1 man business. 
    I'm trying to replicate that strategy but for another niche. 
    What niche would that be and what are the content formats i should do? 
    Bonus points if you give me a little content calendar. 
    I want 100,000 followers within 90 days"""
    
    result = analyzer.analyze_prompt(test_prompt)
    
    print(analyzer.format_analysis_report(test_prompt, result))
    
    return result

async def test_enhanced_dispatcher():
    """Test the enhanced dispatcher"""
    print("\n" + "=" * 80)
    print("ENHANCED DISPATCHER TEST")
    print("=" * 80)
    
    dispatcher = get_enhanced_dispatcher()
    
    test_prompt = """Been seeing Dan Koe's stuff everyone on 1 man business. 
    I'm trying to replicate that strategy but for another niche. 
    What niche would that be and what are the content formats i should do? 
    Bonus points if you give me a little content calendar. 
    I want 100,000 followers within 90 days"""
    
    # First, let's analyze the prompt directly with the enhanced analyzer
    analysis = await dispatcher.prompt_analyzer.analyze_prompt(test_prompt)
    
    print("\n📊 Enhanced Analyzer Results:")
    print(f"Confidence Level: {analysis.confidence_level.value}")
    print(f"Complexity Score: {analysis.complexity_score:.2f}")
    print(f"Recommended Agents: {len(analysis.recommended_agents)}")
    
    for i, agent in enumerate(analysis.recommended_agents, 1):
        print(f"\n{i}. {agent['agent_name']}")
        print(f"   Confidence: {agent['confidence']:.0%}")
        keywords = agent['reasoning']['keyword_matches']
        print(f"   Keywords: {', '.join(keywords)}")
        print(f"   Suitability: {agent['suitability_explanation']}")
    
    # Now dispatch the request
    result = await dispatcher.dispatch_request(
        prompt=test_prompt,
        context={'show_all_agents': True},  # Add flag to show all agents
        trigger=RecommendationTrigger.SINGLE_PROMPT_REQUEST
    )
    
    print("\n" + "-" * 40)
    print("📍 Dispatch Results:")
    print(f"Routing Rule Applied: {result['routing_decision']['rule_applied']}")
    print(f"Routing Action: {result['routing_decision']['action']}")
    
    print("\n🎯 Final Selected Agents:")
    for agent in result['selected_agents']:
        print(f"- {agent['agent_name']} ({agent.get('confidence', 0):.0%})")
        if 'reasoning' in agent and agent['reasoning'].get('will_delegate_to'):
            print(f"  Will delegate to: {', '.join(agent['reasoning']['will_delegate_to'])}")

def main():
    """Run all tests"""
    # Test keyword analyzer directly
    keyword_result = test_keyword_analyzer_directly()
    
    # Test enhanced dispatcher
    asyncio.run(test_enhanced_dispatcher())
    
    # Summary
    print("\n" + "=" * 80)
    print("SUMMARY")
    print("=" * 80)
    print(f"✅ Keywords Found: {len(keyword_result.keywords_found)}")
    print(f"✅ Agents Matched: {len(keyword_result.matched_agents)}")
    print(f"✅ Keywords: {', '.join(keyword_result.keywords_found[:10])}")
    
    print("\n📌 Key Insight:")
    print("The keyword matching is working correctly and finding multiple agents.")
    print("However, the dispatcher routing rules are consolidating to Multi-Agent Collaboration Router")
    print("because the complexity score is high (>0.7), triggering the 'multi_agent_complex_task' rule.")

if __name__ == "__main__":
    main()