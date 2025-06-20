#!/usr/bin/env python3
"""
Test the chat consultant system
"""

import asyncio
from conversational_requirement_analyzer import ConversationalRequirementAnalyzer

async def test_complete_workflow():
    """Test the complete 8-step workflow"""
    print("🧪 Testing Complete Chat Consultant Workflow")
    print("="*60)
    
    analyzer = ConversationalRequirementAnalyzer()
    
    # Simulate a complete conversation
    test_conversation = [
        "I need help with customer data analysis for my e-commerce business",
        "We're losing customers and don't understand why",
        "E-commerce company, 100 employees, using Shopify and Google Analytics",
        "Increase customer retention by 20% through better understanding",
        "Limited technical team, budget constraints, need results in 6 months",
        "Success measured by retention rate and customer lifetime value",
        "Core problem is understanding customer behavior patterns",
        "Yes, that recommendation makes sense"
    ]
    
    # Start conversation
    response = analyzer.start_conversation(test_conversation[0])
    
    print(f"Stage 1: {response['stage_title']}")
    print(f"Question: {response['question']}")
    print(f"User: {test_conversation[0]}")
    
    # Process each response
    for i, user_input in enumerate(test_conversation[1:], 1):
        response = analyzer.process_user_input(user_input)
        
        if response.get("conversation_complete"):
            print(f"\n✅ CONVERSATION COMPLETE!")
            
            recommendations = response.get("recommendations")
            if recommendations:
                primary = recommendations["primary_agent"]
                print(f"\n🎯 RECOMMENDED AGENT: {primary['name']}")
                print(f"Confidence: {primary['confidence']:.1%}")
                print(f"Reasons: {', '.join(primary['reasons'])}")
                
                if recommendations["alternative_agents"]:
                    print(f"\n🥈 ALTERNATIVES:")
                    for alt in recommendations["alternative_agents"]:
                        print(f"- {alt['name']} ({alt['confidence']:.1%})")
                
                print(f"\n📊 SUMMARY:")
                print(recommendations["analysis_summary"])
            
            break
        else:
            print(f"\nStage {response['stage_number']}: {response['stage_title']}")
            print(f"Progress: {response['progress']:.1f}%")
            print(f"Question: {response['question']}")
            print(f"User: {user_input}")
    
    print(f"\n✅ Test completed successfully!")
    return True

if __name__ == "__main__":
    asyncio.run(test_complete_workflow())