#!/usr/bin/env python3
"""
Quick test script for Master Architect with Gemini
"""

import asyncio
import os
import sys

# Check if API key is set
if not os.getenv("GOOGLE_API_KEY"):
    print("❌ Error: GOOGLE_API_KEY environment variable is not set")
    print("Please set it in your .env file or export it:")
    print("  export GOOGLE_API_KEY='your_api_key_here'")
    sys.exit(1)

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from test_master_architect_optimized_gemini import OptimizedMasterArchitectAgent
from common.models import ChatSession

async def quick_test():
    print("🧪 Quick Test - Master Architect with Gemini")
    print("=" * 50)
    
    # Create agent
    agent = OptimizedMasterArchitectAgent(
        agent_id="quick-test",
        config={"model": "gemini-1.5-flash"}
    )
    
    # Create session
    session = ChatSession(id="test", user_id="user", messages=[])
    
    # Test prompt
    prompt = "Give me a quick overview of how to design a chatbot agent"
    print(f"\n📝 Prompt: {prompt}")
    print("-" * 50)
    
    # Get response
    response = ""
    async for chunk in agent.process_streaming(prompt, session):
        response += chunk.content
        print(chunk.content, end="", flush=True)
    
    print(f"\n\n✅ Response length: {len(response)} characters")
    print("✅ Test completed successfully!")

if __name__ == "__main__":
    asyncio.run(quick_test())