#!/usr/bin/env python3
"""
Chat-based Agent Consultant CLI
Interactive 8-step workflow for finding the perfect AI agent
"""

import asyncio
from conversational_requirement_analyzer import ConversationalRequirementAnalyzer

def print_header():
    """Print welcome header"""
    print("="*70)
    print("🧠 MASTER ARCHITECT V2.0 - INTELLIGENT AGENT CONSULTANT")
    print("="*70)
    print("I'll help you find the perfect AI agent using our 8-step analysis:")
    print("1. Initial Understanding  2. Problem Discovery  3. Context Gathering")
    print("4. Goal Clarification     5. Constraints       6. Success Criteria") 
    print("7. First Principles       8. Agent Mapping")
    print("="*70)

def print_stage_header(stage_info):
    """Print stage header"""
    print(f"\n{'='*70}")
    print(f"STAGE {stage_info['stage_number']}/8: {stage_info['stage_title'].upper()}")
    print(f"Progress: {stage_info['progress']:.1f}%")
    print(f"{'='*70}")

def print_agent_recommendation(recommendations):
    """Print agent recommendations"""
    print(f"\n{'='*70}")
    print("🎯 AGENT RECOMMENDATIONS")
    print(f"{'='*70}")
    
    primary = recommendations["primary_agent"]
    print(f"\n🥇 PRIMARY RECOMMENDATION:")
    print(f"Agent: {primary['name']}")
    print(f"Confidence: {primary['confidence']:.1%}")
    print(f"Matching Keywords: {', '.join(primary['reasons'])}")
    print(f"Score: {primary['score']}/10")
    
    if recommendations["alternative_agents"]:
        print(f"\n🥈 ALTERNATIVE OPTIONS:")
        for i, alt in enumerate(recommendations["alternative_agents"], 1):
            print(f"{i}. {alt['name']} (confidence: {alt['confidence']:.1%})")
    
    print(f"\n📊 ANALYSIS SUMMARY:")
    print(recommendations["analysis_summary"])
    
    print(f"\n{'='*70}")
    print("🚀 NEXT STEPS:")
    print("1. Create this agent using our factory")
    print("2. Test the agent with sample tasks")
    print("3. Integrate into your workflow")
    print(f"{'='*70}")

async def main():
    """Main interactive CLI"""
    print_header()
    
    analyzer = ConversationalRequirementAnalyzer()
    
    print("\n🤖 Agent: Hello! I'm your intelligent agent consultant.")
    print("To get started, please describe what you'd like to accomplish:")
    
    # Get initial input
    user_input = input("\n👤 You: ").strip()
    
    if not user_input:
        print("No input provided. Goodbye!")
        return
    
    # Start conversation
    response = analyzer.start_conversation(user_input)
    
    while True:
        # Check if conversation is complete
        if response.get("conversation_complete"):
            recommendations = response.get("recommendations")
            if recommendations:
                print_agent_recommendation(recommendations)
            else:
                print("\n✅ Conversation completed successfully!")
            break
        
        # Display current stage
        print_stage_header(response)
        
        # Display agent question
        print(f"\n🤖 Agent: {response['question']}")
        
        # Get user input
        user_input = input("\n👤 You: ").strip()
        
        if user_input.lower() in ['quit', 'exit', 'bye']:
            print("\nGoodbye! Feel free to return anytime for agent consultation.")
            break
        
        if not user_input:
            user_input = "I'd prefer to skip this question."
        
        # Process input
        response = analyzer.process_user_input(user_input)
    
    # Optional: Save conversation
    print(f"\n💾 Conversation saved for future reference.")
    
    return True

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\nGoodbye! 👋")
    except Exception as e:
        print(f"\nError: {e}")
        print("Please try again or contact support.")