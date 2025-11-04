#!/usr/bin/env python3
"""
Test the OpenAI-powered Master Architect functionality
"""

import asyncio
import sys
import os
import time

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Check if OpenAI API key is set
if not os.getenv("OPENAI_API_KEY"):
    print("❌ Error: OPENAI_API_KEY environment variable is not set")
    print("Please set it in your .env file or export it:")
    print("  export OPENAI_API_KEY='your_api_key_here'")
    sys.exit(1)

from test_master_architect_openai import OptimizedMasterArchitectAgent
from common.models import ChatMessage, ChatSession, MessageRole

async def test_openai_agent():
    """Test the OpenAI-powered agent functionality"""
    print("🧪 Testing OpenAI-Powered Master Architect")
    print("=" * 50)
    
    # Create agent
    agent = OptimizedMasterArchitectAgent(
        agent_id="test-agent",
        config={
            "name": "Test Master Architect (OpenAI)",
            "model": "gpt-4o-mini"
        }
    )
    
    print(f"✅ Agent created with model: {agent.model if hasattr(agent, 'model') else 'Demo Mode'}")
    print(f"   API Mode: {'OpenAI' if not agent.use_mock else 'Demo'}")
    
    # Create session
    session = ChatSession(
        id="test-session",
        user_id="test-user",
        messages=[]
    )
    
    # Test queries
    test_queries = [
        "What are the key considerations when designing a customer service chatbot?",
        "Help me design a Python code review agent that can analyze code quality",
        "Create an architecture for a real-time data analysis agent"
    ]
    
    for i, query in enumerate(test_queries, 1):
        print(f"\n📝 Test {i}/{len(test_queries)}: {query[:50]}...")
        print("-" * 50)
        
        start_time = time.time()
        response_text = ""
        chunk_count = 0
        
        try:
            async for chunk in agent.process_streaming(query, session):
                response_text += chunk.content
                chunk_count += 1
            
            elapsed_time = time.time() - start_time
            
            # Show response preview
            preview_length = min(300, len(response_text))
            print(f"✅ Response preview: {response_text[:preview_length]}...")
            print(f"   Total length: {len(response_text)} chars")
            print(f"   Chunks received: {chunk_count}")
            print(f"   Response time: {elapsed_time:.1f}s")
            print(f"   Mode: {'OpenAI API' if not agent.use_mock else 'Demo Mode'}")
            
            # Check response quality
            if not agent.use_mock and len(response_text) > 100:
                print("   Quality: ✅ Full API response")
            elif agent.use_mock:
                print("   Quality: ⚠️ Demo mode response")
            else:
                print("   Quality: ❌ Response too short")
                
        except Exception as e:
            print(f"❌ Error: {str(e)}")
            print("   This might be due to API key issues or rate limits")
    
    print("\n" + "=" * 50)
    print("✅ Test completed!")
    
    # Memory usage info
    import psutil
    process = psutil.Process(os.getpid())
    memory_mb = process.memory_info().rss / 1024 / 1024
    print(f"💾 Memory usage: {memory_mb:.1f} MB")
    
    # Summary
    print("\n📊 Summary:")
    print(f"   - Agent mode: {'OpenAI API' if not agent.use_mock else 'Demo Mode'}")
    print(f"   - Model: {agent.model if hasattr(agent, 'model') else 'N/A'}")
    print(f"   - Memory efficient: {'✅' if memory_mb < 200 else '❌'} ({memory_mb:.1f} MB)")

if __name__ == "__main__":
    asyncio.run(test_openai_agent())