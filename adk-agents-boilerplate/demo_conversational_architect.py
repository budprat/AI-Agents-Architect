#!/usr/bin/env python3
"""Interactive demo of Master Architect v2.0 Conversational Interface"""

import asyncio
import logging
from datetime import datetime
from typing import Optional

# Configure logging to be less verbose for demo
logging.basicConfig(
    level=logging.WARNING,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

# Import the enhanced Master Architect
try:
    from agents.master_architect.architect_core_v2 import MasterArchitectAgentV2
    from agents.master_architect.conversation import ConversationMode
except ImportError as e:
    print(f"Import error: {e}")
    print("Falling back to direct import...")
    import sys
    import os
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from agents.master_architect.architect_core_v2 import MasterArchitectAgentV2
    from agents.master_architect.conversation import ConversationMode


class ConversationalArchitectDemo:
    """Interactive demo for Master Architect conversational interface"""
    
    def __init__(self):
        self.agent = None
        self.session_id = None
        self.mode = ConversationMode.CONVERSATIONAL
        
    def print_banner(self):
        """Print welcome banner"""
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
    
    async def change_mode(self):
        """Change conversation mode"""
        print("\nAvailable modes:")
        print("1. Guided (Beginner-friendly)")
        print("2. Conversational (Natural dialogue)")
        print("3. Advanced (More technical)")
        print("4. Developer (Full control)")
        
        choice = input("\nSelect mode (1-4): ").strip()
        
        mode_map = {
            "1": ConversationMode.GUIDED,
            "2": ConversationMode.CONVERSATIONAL,
            "3": ConversationMode.ADVANCED,
            "4": ConversationMode.DEVELOPER
        }
        
        if choice in mode_map:
            self.mode = mode_map[choice]
            # Recreate agent with new mode
            self.agent = MasterArchitectAgentV2(
                enable_conversation=True,
                conversation_mode=self.mode.value
            )
            print(f"\n✅ Switched to {self.mode.value} mode")
        else:
            print("\n❌ Invalid choice")
    
    async def run(self):
        """Run the interactive demo"""
        self.print_banner()
        
        # Initialize agent
        self.agent = MasterArchitectAgentV2(
            enable_conversation=True,
            conversation_mode=self.mode.value
        )
        
        # Create session
        self.session_id = f"demo_{datetime.now().strftime('%Y%m%d%H%M%S')}"
        
        # Start conversation
        print("\n💬 Let's start! Tell me about the AI agent you'd like to create.\n")
        
        while True:
            try:
                # Get user input
                user_input = input("You: ").strip()
                
                if not user_input:
                    continue
                
                # Handle special commands
                if user_input.lower() == "/quit":
                    print("\n👋 Thanks for using Master Architect! Goodbye!")
                    break
                
                elif user_input.lower() == "/help":
                    self.print_banner()
                    continue
                
                elif user_input.lower() == "/mode":
                    await self.change_mode()
                    continue
                
                # Process through agent
                print("\n🤔 Thinking...\n")
                response = await self.agent.process_request(user_input, self.session_id)
                
                # Display response
                print(f"Assistant: {response.message}\n")
                
                # Show additional data if relevant
                if response.data:
                    if response.status == "status":
                        # Already formatted in message
                        pass
                    elif response.status == "preview":
                        print(f"🔗 Preview URL: {response.data.get('test_url', 'N/A')}")
                        print(f"📊 Features: {response.data.get('features', {})}\n")
                    elif response.status == "exported":
                        print("📦 Export successful!")
                        print(f"📁 Files: {len(response.data.get('exports', {}).get('agent_code', []))} generated\n")
                
                # Check for completion
                if response.status in ["exported", "completion"]:
                    print("\n🎉 Agent creation completed!")
                    again = input("\nWould you like to create another agent? (y/n): ")
                    if again.lower() == 'y':
                        self.session_id = f"demo_{datetime.now().strftime('%Y%m%d%H%M%S')}"
                        print("\n💬 Great! Let's create another agent.\n")
                    else:
                        print("\n👋 Thanks for using Master Architect! Goodbye!")
                        break
                        
            except KeyboardInterrupt:
                print("\n\n👋 Thanks for using Master Architect! Goodbye!")
                break
            except Exception as e:
                print(f"\n❌ Error: {str(e)}")
                print("Let's continue...\n")


async def main():
    """Run the demo"""
    demo = ConversationalArchitectDemo()
    await demo.run()


if __name__ == "__main__":
    # Run the demo
    asyncio.run(main())