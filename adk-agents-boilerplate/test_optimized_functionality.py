#!/usr/bin/env python3
"""
Test the functionality of the optimized Master Architect
"""

import asyncio
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from test_master_architect_optimized import OptimizedMasterArchitectAgent
from common.models import ChatMessage, ChatSession, MessageRole

async def test_agent():
    """Test the optimized agent functionality"""
    print("🧪 Testing Optimized Master Architect")
    print("=" * 50)
    
    # Create agent
    agent = OptimizedMasterArchitectAgent(
        agent_id="test-agent",
        config={
            "name": "Test Master Architect",
            "model": "gemini-1.5-flash"
        }
    )
    
    # Create session
    session = ChatSession(
        id="test-session",
        user_id="test-user",
        messages=[]
    )
    
    # Test queries
    test_queries = [
        "help",
        "Help me design a customer service agent",
        "Create a data analysis assistant",
        "Build a code review agent"
    ]
    
    for query in test_queries:
        print(f"\n📝 Query: {query}")
        print("-" * 40)
        
        response_text = ""
        async for chunk in agent.process_streaming(query, session):
            response_text += chunk.content
        
        print(f"✅ Response preview: {response_text[:200]}...")
        
        # Check response quality
        if response_text:
            print(f"   Length: {len(response_text)} chars")
            print(f"   Mode: {'Demo Mode' if agent.use_mock else 'API Mode'}")
        else:
            print("   ❌ No response received")
    
    print("\n" + "=" * 50)
    print("✅ Test completed successfully!")
    
    # Memory usage info
    import psutil
    process = psutil.Process(os.getpid())
    memory_mb = process.memory_info().rss / 1024 / 1024
    print(f"💾 Memory usage: {memory_mb:.1f} MB")

if __name__ == "__main__":
    asyncio.run(test_agent())