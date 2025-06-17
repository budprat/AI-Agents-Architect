#!/usr/bin/env python3
"""
Interactive test for Master Architect
"""

import asyncio
import os
import sys

os.environ["GOOGLE_API_KEY"] = "AIzaSyBf8_a8MozYPOuJM6jyPbq3W10tiuHjDSE"
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from test_master_architect_optimized_gemini import OptimizedMasterArchitectAgent
from common.models import ChatSession

async def interactive_test():
    print("🤖 Master Architect Interactive Test")
    print("Type 'quit' to exit")
    print("=" * 50)
    
    agent = OptimizedMasterArchitectAgent(
        agent_id="interactive",
        config={"model": "gemini-1.5-flash"}
    )
    
    session = ChatSession(id="interactive", user_id="user", messages=[])
    
    while True:
        prompt = input("\n💬 You: ")
        if prompt.lower() == 'quit':
            break
        
        print("\n🤖 Master Architect: ", end="", flush=True)
        async for chunk in agent.process_streaming(prompt, session):
            print(chunk.content, end="", flush=True)
        print("\n")

if __name__ == "__main__":
    asyncio.run(interactive_test())