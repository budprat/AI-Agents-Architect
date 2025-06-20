#!/usr/bin/env python3
"""
Debug the conversational workflow step by step
"""

import asyncio
import json
from conversational_requirement_analyzer import ConversationalRequirementAnalyzer, ConversationStage

async def debug_conversation():
    """Debug each step of the conversation"""
    print("🐛 DEBUGGING CONVERSATIONAL WORKFLOW")
    print("="*60)
    
    analyzer = ConversationalRequirementAnalyzer()
    
    print(f"1. Analyzer initialized: {analyzer is not None}")
    print(f"2. Workflow steps loaded: {len(analyzer.workflow_steps)} stages")
    
    # Test each stage
    test_inputs = [
        "I need help analyzing customer data for my e-commerce business",
        "We're losing customers and don't understand the root cause",
        "We're an e-commerce company with 100 employees using Shopify",
        "We want to increase customer retention by 25%",
        "We have limited technical expertise and a tight budget",
        "Success would be measured by improved retention rates",
        "The core problem is understanding customer behavior patterns",
        "Yes, that sounds perfect for our needs"
    ]
    
    # Start conversation
    print(f"\n🚀 Starting conversation...")
    response = analyzer.start_conversation(test_inputs[0])
    
    print(f"Initial response: {json.dumps(response, indent=2, default=str)}")
    
    # Process each input
    for i, user_input in enumerate(test_inputs[1:], 1):
        print(f"\n{'='*60}")
        print(f"STEP {i}: Processing input: '{user_input}'")
        
        # Get current state before processing
        if analyzer.conversation_state:
            print(f"Current stage: {analyzer.conversation_state.stage}")
            print(f"Current progress: {analyzer.conversation_state.progress}")
            print(f"Responses so far: {len(analyzer.conversation_state.user_responses)}")
        
        # Process input
        response = analyzer.process_user_input(user_input)
        
        print(f"Response after processing:")
        print(f"- Stage: {response.get('stage', 'Unknown')}")
        print(f"- Progress: {response.get('progress', 0)}%")
        print(f"- Question: {response.get('question', 'None')}")
        print(f"- Complete: {response.get('conversation_complete', False)}")
        
        if response.get('conversation_complete'):
            print(f"\n✅ CONVERSATION COMPLETED!")
            
            recommendations = response.get('recommendations')
            if recommendations:
                print(f"✅ Recommendations generated!")
                primary = recommendations.get('primary_agent', {})
                print(f"Primary agent: {primary.get('name', 'Unknown')}")
                print(f"Confidence: {primary.get('confidence', 0):.1%}")
                print(f"Reasons: {primary.get('reasons', [])}")
            else:
                print(f"❌ No recommendations in response")
                print(f"Response keys: {list(response.keys())}")
            
            break
        
        # Check stage completion logic
        if analyzer.conversation_state:
            stage_complete = analyzer._stage_complete()
            print(f"- Stage complete: {stage_complete}")
            
            collected_data = analyzer.conversation_state.collected_data
            print(f"- Collected data keys: {list(collected_data.keys())}")
    
    print(f"\n🔍 FINAL ANALYSIS:")
    if analyzer.conversation_state:
        final_data = analyzer.conversation_state.collected_data
        print(f"Final collected data: {json.dumps(final_data, indent=2, default=str)}")
    
    print(f"\n📊 CONVERSATION HISTORY:")
    for i, entry in enumerate(analyzer.conversation_history):
        print(f"{i+1}. {entry['stage']}: {entry['user_input'][:50]}...")

if __name__ == "__main__":
    asyncio.run(debug_conversation())