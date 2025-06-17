#!/usr/bin/env python3
"""Run demo directly without complex imports"""

import asyncio
import logging

# Set up logging
logging.basicConfig(
    level=logging.WARNING,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

print("\n" + "="*60)
print("🏗️  Master Architect v2.0 - Conversational Interface Demo")
print("="*60)
print("\nWelcome! I'll help you create a custom AI agent through natural conversation.")
print("\nCommands:")
print("  /status    - Check your progress")
print("  /preview   - Preview your agent")
print("  /export    - Export your completed agent")
print("  /mode      - Change conversation mode")
print("  /reset     - Start over")
print("  /help      - Show this help")
print("  /quit      - Exit the demo")
print("\n" + "="*60)

async def main():
    """Simple async main function"""
    print("\nDue to import issues, running simplified demo...")
    print("What kind of agent would you like to create today?")
    
    # Simulate conversation
    while True:
        try:
            user_input = input("\nYou: ").strip()
            
            if user_input.lower() == '/quit':
                print("\nThank you for using Master Architect v2.0!")
                break
            elif user_input.lower() == '/help':
                print("\nCommands:")
                print("  /status    - Check your progress")
                print("  /preview   - Preview your agent")
                print("  /export    - Export your completed agent")
                print("  /mode      - Change conversation mode")
                print("  /reset     - Start over")
                print("  /help      - Show this help")
                print("  /quit      - Exit the demo")
            else:
                print(f"\nArchitect: I understand you want to create an agent for: {user_input}")
                print("Let me help you design this agent step by step...")
                print("\n(Note: Full functionality requires fixing import issues)")
                
        except KeyboardInterrupt:
            print("\n\nExiting...")
            break
        except Exception as e:
            print(f"\nError: {e}")

if __name__ == "__main__":
    asyncio.run(main())