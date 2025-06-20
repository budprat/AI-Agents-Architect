#!/usr/bin/env python3
"""
Test agent mapping specifically
"""

import asyncio
from conversational_requirement_analyzer import ConversationalRequirementAnalyzer

async def test_agent_mapping():
    """Test the agent mapping functionality"""
    print("🧪 Testing Agent Mapping System")
    print("="*60)
    
    analyzer = ConversationalRequirementAnalyzer()
    
    # Simulate collecting data through conversation
    test_conversation = [
        "I need help with data analysis",
        "Customer data analysis for business intelligence",
        "E-commerce company with customer behavior data",
        "Analyze customer patterns to improve retention",
        "Limited technical resources",
        "Measure success by customer lifetime value",
        "Need to understand data patterns",
        "Proceed with recommendations"
    ]
    
    # Start and complete conversation
    response = analyzer.start_conversation(test_conversation[0])
    
    for user_input in test_conversation[1:]:
        response = analyzer.process_user_input(user_input)
        
        if response.get("conversation_complete"):
            print("✅ Conversation completed!")
            
            recommendations = response.get("recommendations")
            if recommendations:
                print(f"\n🎯 PRIMARY AGENT RECOMMENDATION:")
                primary = recommendations["primary_agent"]
                print(f"Agent: {primary['name']}")
                print(f"Confidence: {primary['confidence']:.1%}")
                print(f"Score: {primary['score']}")
                print(f"Matching Keywords: {', '.join(primary['reasons'])}")
                
                print(f"\n🥈 ALTERNATIVE AGENTS:")
                for alt in recommendations["alternative_agents"]:
                    print(f"- {alt['name']} (confidence: {alt['confidence']:.1%}, score: {alt['score']})")
                
                print(f"\n📊 ANALYSIS SUMMARY:")
                print(recommendations["analysis_summary"])
                
                return True
            else:
                print("❌ No recommendations generated")
                return False
    
    print("❌ Conversation did not complete properly")
    return False

if __name__ == "__main__":
    success = asyncio.run(test_agent_mapping())
    print(f"\n{'✅ Test PASSED' if success else '❌ Test FAILED'}")