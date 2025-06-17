#!/usr/bin/env python3
"""Test script for Master Architect v2.0 Conversational Interface"""

import asyncio
import logging
from datetime import datetime

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

# Import the enhanced Master Architect
from agents.master_architect.architect_core_v2 import MasterArchitectAgentV2
from agents.master_architect.conversation import ConversationMode

# Test conversations
TEST_CONVERSATIONS = [
    {
        "name": "Beginner User - Sales Assistant",
        "mode": ConversationMode.GUIDED,
        "messages": [
            "I want to build a sales assistant for my small business",
            "It should help with customer inquiries and product recommendations",
            "Our customers are mostly online shoppers looking for electronics",
            "Friendly and helpful, but still professional",
            "Answer product questions, recommend items, handle basic support",
            "Let me preview it"
        ]
    },
    {
        "name": "Intermediate User - Educational Tutor",
        "mode": ConversationMode.CONVERSATIONAL,
        "messages": [
            "I need an AI tutor for teaching Python programming to beginners",
            "College students who are new to programming",
            "Patient and encouraging, with a focus on explaining concepts clearly",
            "Explain Python concepts, provide coding examples, give practice exercises, debug student code",
            "/status",
            "/preview"
        ]
    },
    {
        "name": "Advanced User - Data Analysis Agent",
        "mode": ConversationMode.ADVANCED,
        "messages": [
            "Create a data analysis agent with statistical capabilities for financial data",
            "Financial analysts and data scientists in investment firms",
            "It needs to analyze time series data, calculate financial metrics, detect anomalies, and generate reports",
            "Professional and precise, with attention to accuracy",
            "Add modules for data visualization and real-time processing",
            "/progress",
            "/export"
        ]
    }
]


async def test_conversation(agent: MasterArchitectAgentV2, test_case: dict):
    """Test a conversation scenario"""
    print(f"\n{'='*60}")
    print(f"Testing: {test_case['name']}")
    print(f"Mode: {test_case['mode'].value}")
    print(f"{'='*60}\n")
    
    session_id = f"test_{test_case['mode'].value}_{datetime.now().strftime('%Y%m%d%H%M%S')}"
    
    for i, message in enumerate(test_case['messages']):
        print(f"\n🧑 User: {message}")
        
        # Process the message
        response = await agent.process_request(message, session_id)
        
        print(f"\n🤖 Assistant: {response.message}")
        
        # Show data if available
        if response.data:
            print(f"\n📊 Data: {response.data}")
        
        # Small delay between messages
        await asyncio.sleep(1)
        
        # Stop if we hit an export or completion
        if response.status in ["exported", "completion"]:
            print(f"\n✅ Agent creation completed!")
            break


async def test_conversational_features():
    """Test specific conversational features"""
    print("\n" + "="*60)
    print("Testing Conversational Features")
    print("="*60)
    
    agent = MasterArchitectAgentV2(
        enable_conversation=True,
        conversation_mode="conversational"
    )
    
    session_id = "test_features"
    
    # Test ambiguous input
    print("\n### Testing Ambiguity Resolution ###")
    response = await agent.process_request(
        "I want to make something that helps with stuff",
        session_id
    )
    print(f"Response: {response.message}")
    
    # Test clarification
    print("\n### Testing Clarification Response ###")
    response = await agent.process_request(
        "A customer support agent",
        session_id
    )
    print(f"Response: {response.message}")
    
    # Test progress tracking
    print("\n### Testing Progress Tracking ###")
    response = await agent.process_request(
        "/status",
        session_id
    )
    print(f"Response: {response.message}")


async def main():
    """Run all tests"""
    print("Master Architect v2.0 Conversational Interface Test")
    print("=" * 60)
    
    # Test each conversation scenario
    for test_case in TEST_CONVERSATIONS:
        # Create agent with specific mode
        agent = MasterArchitectAgentV2(
            enable_conversation=True,
            conversation_mode=test_case['mode'].value
        )
        
        await test_conversation(agent, test_case)
        
        # Small break between tests
        await asyncio.sleep(2)
    
    # Test specific features
    await test_conversational_features()
    
    print("\n" + "="*60)
    print("All tests completed!")
    print("="*60)


if __name__ == "__main__":
    asyncio.run(main())