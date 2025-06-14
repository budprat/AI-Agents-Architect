"""Run Master Architect interactively."""

import asyncio
import sys
import os
sys.path.insert(0, os.path.abspath('.'))

from agents.master_architect.architect_core import MasterArchitectAgent


async def run_interactive():
    """Run Master Architect in interactive mode."""
    print("=" * 80)
    print("🤖 MASTER ARCHITECT - Interactive Agent Builder")
    print("=" * 80)
    print("\nI'll help you design a custom AI agent through an 8-step process.")
    print("Type 'quit' to exit, 'status' to check progress, 'review' to see your design.\n")
    
    architect = MasterArchitectAgent()
    session_id = "user_session_001"
    
    # Get initial prompt
    response = await architect.process_request("", session_id)
    print(response.message)
    
    # Interactive loop
    while True:
        user_input = input("\n> ").strip()
        
        if user_input.lower() == 'quit':
            print("\nGoodbye! Your session has been saved.")
            break
        
        response = await architect.process_request(user_input, session_id)
        print(f"\n{response.message}")
        
        # Check if we reached the end
        if response.workflow_step == "deployment" and "generate" in response.message.lower():
            print("\n✨ Your agent design is complete! Type 'generate' to create the code.")


if __name__ == "__main__":
    asyncio.run(run_interactive())