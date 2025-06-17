#!/usr/bin/env python3
"""
Master Architect v2.0 - Conversational Interface Demo (Fixed Version)

This demo showcases the conversational interface for Master Architect,
providing a natural language way to create custom AI agents.
"""

import asyncio
import logging
from typing import Dict, Any, Optional
import uuid
from datetime import datetime

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)


class ConversationMode:
    """Conversation modes"""
    GUIDED = "guided"
    CONVERSATIONAL = "conversational"
    DEVELOPER = "developer"


class ConversationalArchitectDemo:
    """Interactive demo for Master Architect conversational interface"""
    
    def __init__(self):
        self.session_id = f"demo_{uuid.uuid4().hex[:8]}"
        self.mode = ConversationMode.CONVERSATIONAL
        self.conversation_state = {
            "phase": "discovery",
            "agent_name": None,
            "agent_purpose": None,
            "domain": None,
            "capabilities": [],
            "history": []
        }
        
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
    
    async def process_message(self, message: str) -> str:
        """Process user message and return response"""
        # Add to history
        self.conversation_state["history"].append({
            "role": "user",
            "content": message,
            "timestamp": datetime.now().isoformat()
        })
        
        # Handle different phases
        if self.conversation_state["phase"] == "discovery":
            return await self._handle_discovery(message)
        elif self.conversation_state["phase"] == "requirements":
            return await self._handle_requirements(message)
        elif self.conversation_state["phase"] == "design":
            return await self._handle_design(message)
        else:
            return "I'm ready to help you create an agent. What would you like to build?"
    
    async def _handle_discovery(self, message: str) -> str:
        """Handle discovery phase"""
        if not self.conversation_state["agent_purpose"]:
            self.conversation_state["agent_purpose"] = message
            return (
                f"Great! So you want to create an agent for: {message}\n\n"
                "What would you like to name your agent? "
                "(e.g., 'DataAnalyzer', 'CustomerSupport', 'ResearchAssistant')"
            )
        elif not self.conversation_state["agent_name"]:
            self.conversation_state["agent_name"] = message
            return (
                f"Perfect! I'll call your agent '{message}'.\n\n"
                "What domain or industry will your agent operate in? "
                "(e.g., 'healthcare', 'finance', 'education', 'general')"
            )
        elif not self.conversation_state["domain"]:
            self.conversation_state["domain"] = message
            self.conversation_state["phase"] = "requirements"
            return (
                f"Excellent! Your {self.conversation_state['agent_name']} agent "
                f"will operate in the {message} domain.\n\n"
                "Now, let's define what capabilities your agent should have. "
                "What are the main tasks it should be able to perform?"
            )
    
    async def _handle_requirements(self, message: str) -> str:
        """Handle requirements gathering phase"""
        # Parse capabilities from message
        capabilities = [cap.strip() for cap in message.split(',')]
        self.conversation_state["capabilities"].extend(capabilities)
        self.conversation_state["phase"] = "design"
        
        return (
            f"Great! Your agent will be able to:\n"
            + "\n".join(f"  • {cap}" for cap in capabilities)
            + "\n\nI'm now designing your agent based on these requirements. "
            "Type /status to see the current design or /preview to test it."
        )
    
    async def _handle_design(self, message: str) -> str:
        """Handle design phase"""
        return (
            "Your agent design is ready! You can:\n"
            "  • Type /preview to test your agent\n"
            "  • Type /export to generate the agent code\n"
            "  • Type /status to review the design\n"
            "  • Continue chatting to refine the design"
        )
    
    def get_status(self) -> str:
        """Get current status"""
        status = f"""
📊 **Agent Design Status**

**Name:** {self.conversation_state.get('agent_name', 'Not set')}
**Purpose:** {self.conversation_state.get('agent_purpose', 'Not set')}
**Domain:** {self.conversation_state.get('domain', 'Not set')}
**Phase:** {self.conversation_state.get('phase', 'discovery').title()}

**Capabilities:**
"""
        for cap in self.conversation_state.get('capabilities', []):
            status += f"  • {cap}\n"
        
        if not self.conversation_state.get('capabilities'):
            status += "  • No capabilities defined yet\n"
        
        return status
    
    async def run(self):
        """Run the interactive demo"""
        self.print_banner()
        
        print("\n👋 Hello! I'm your Master Architect assistant.")
        print("Let's create a custom AI agent together.")
        print("\nWhat kind of agent would you like to create today?")
        print("(Describe the purpose or problem you want to solve)\n")
        
        while True:
            try:
                # Get user input
                user_input = input("You: ").strip()
                
                # Handle commands
                if user_input.lower() == '/quit':
                    print("\n👋 Thank you for using Master Architect v2.0!")
                    break
                    
                elif user_input.lower() == '/help':
                    self.print_banner()
                    
                elif user_input.lower() == '/status':
                    print(self.get_status())
                    
                elif user_input.lower() == '/reset':
                    self.__init__()
                    print("\n🔄 Reset complete! Let's start fresh.")
                    print("What kind of agent would you like to create?")
                    
                elif user_input.lower() == '/preview':
                    print("\n🔍 Agent Preview:")
                    print(f"Name: {self.conversation_state.get('agent_name', 'My Agent')}")
                    print(f"Purpose: {self.conversation_state.get('agent_purpose', 'Not defined')}")
                    print("\n(Full preview functionality requires fixing import issues)")
                    
                elif user_input.lower() == '/export':
                    print("\n📦 Exporting agent...")
                    print(f"Agent '{self.conversation_state.get('agent_name')}' export:")
                    print("```python")
                    print("# Agent implementation would be generated here")
                    print("# (Full export functionality requires fixing import issues)")
                    print("```")
                    
                elif user_input.lower() == '/mode':
                    print("\nCurrent mode:", self.mode)
                    print("Available modes: guided, conversational, developer")
                    new_mode = input("Select mode: ").strip().lower()
                    if new_mode in ['guided', 'conversational', 'developer']:
                        self.mode = new_mode
                        print(f"✓ Switched to {new_mode} mode")
                    else:
                        print("Invalid mode. Keeping current mode.")
                    
                elif user_input:
                    # Process regular message
                    response = await self.process_message(user_input)
                    print(f"\n🤖 Architect: {response}\n")
                    
            except KeyboardInterrupt:
                print("\n\n👋 Goodbye!")
                break
            except Exception as e:
                logger.error(f"Error in conversation: {e}")
                print(f"\n❌ Error: {e}")
                print("Please try again or type /help for assistance.\n")


def main():
    """Main entry point"""
    demo = ConversationalArchitectDemo()
    asyncio.run(demo.run())


if __name__ == "__main__":
    main()