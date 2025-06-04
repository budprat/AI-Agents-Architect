#!/usr/bin/env python3
"""
Streamlit Chat Interface for Notion Agent

A user-friendly web interface to interact with the Notion agent via ADK API server.
Provides chat functionality with Notion-specific features and tools.
"""

import streamlit as st
import requests
import json
import uuid
import time
from typing import Dict, Any, List, Optional
from datetime import datetime

# Configure Streamlit page
st.set_page_config(
    page_title="Notion Agent Chat",
    page_icon="📝",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Constants
ADK_API_BASE_URL = "http://localhost:8000"
AGENT_NAME = "notion"
USER_ID = "streamlit-user"

class NotionChatApp:
    """Main Streamlit application for chatting with Notion agent"""
    
    def __init__(self):
        self.initialize_session_state()
    
    def initialize_session_state(self):
        """Initialize Streamlit session state variables"""
        if "session_id" not in st.session_state:
            st.session_state.session_id = None
        if "messages" not in st.session_state:
            st.session_state.messages = []
        if "agent_connected" not in st.session_state:
            st.session_state.agent_connected = False
        if "api_key_set" not in st.session_state:
            st.session_state.api_key_set = False
    
    def check_adk_server_status(self) -> bool:
        """Check if ADK API server is running"""
        try:
            response = requests.get(f"{ADK_API_BASE_URL}/apps", timeout=5)
            return response.status_code == 200
        except requests.exceptions.RequestException:
            return False
    
    def create_session(self) -> Optional[str]:
        """Create a new session with the Notion agent"""
        try:
            session_data = {
                "session_id": f"notion-chat-{uuid.uuid4().hex[:8]}"
            }
            
            response = requests.post(
                f"{ADK_API_BASE_URL}/apps/{AGENT_NAME}/users/{USER_ID}/sessions",
                headers={"Content-Type": "application/json"},
                json=session_data,
                timeout=10
            )
            
            if response.status_code == 200:
                result = response.json()
                return result.get("id")
            else:
                st.error(f"Failed to create session: {response.status_code}")
                return None
                
        except requests.exceptions.RequestException as e:
            st.error(f"Error creating session: {str(e)}")
            return None
    
    def send_message(self, message: str) -> Optional[str]:
        """Send a message to the Notion agent and get response"""
        if not st.session_state.session_id:
            st.error("No active session. Please restart the app.")
            return None
        
        try:
            message_data = {
                "appName": AGENT_NAME,
                "userId": USER_ID,
                "sessionId": st.session_state.session_id,
                "newMessage": {
                    "role": "user",
                    "parts": [{"text": message}]
                }
            }
            
            with st.spinner("Notion agent is thinking..."):
                response = requests.post(
                    f"{ADK_API_BASE_URL}/run",
                    headers={"Content-Type": "application/json"},
                    json=message_data,
                    timeout=30
                )
            
            if response.status_code == 200:
                result = response.json()
                # Extract the final response text
                if result and isinstance(result, list) and len(result) > 0:
                    last_message = result[-1]
                    if "content" in last_message and "parts" in last_message["content"]:
                        parts = last_message["content"]["parts"]
                        if parts and len(parts) > 0 and "text" in parts[0]:
                            return parts[0]["text"]
                
                return "I received your message but couldn't generate a proper response."
            else:
                st.error(f"Failed to send message: {response.status_code}")
                return None
                
        except requests.exceptions.RequestException as e:
            st.error(f"Error sending message: {str(e)}")
            return None
    
    def render_sidebar(self):
        """Render the sidebar with app controls and information"""
        with st.sidebar:
            st.header("📝 Notion Agent Chat")
            
            # Server status
            server_status = self.check_adk_server_status()
            if server_status:
                st.success("✅ ADK Server Connected")
                st.session_state.agent_connected = True
            else:
                st.error("❌ ADK Server Disconnected")
                st.warning("Please start the ADK API server:\n```bash\npython scripts/run_adk_api_server.py\n```")
                st.session_state.agent_connected = False
            
            # Session information
            st.subheader("Session Info")
            if st.session_state.session_id:
                st.success(f"Session: {st.session_state.session_id[:8]}...")
            else:
                st.warning("No active session")
            
            # Connection controls
            if st.button("🔄 Restart Session", disabled=not server_status):
                self.restart_session()
            
            if st.button("🗑️ Clear Chat History"):
                st.session_state.messages = []
                st.rerun()
            
            # Notion API Key status
            st.subheader("Notion API Configuration")
            api_key_hint = st.text_input(
                "NOTION_API_KEY (optional)",
                type="password",
                placeholder="secret_xxx...",
                help="Set your Notion API key for full functionality"
            )
            
            if api_key_hint:
                st.session_state.api_key_set = True
                st.success("✅ API Key provided")
            else:
                st.session_state.api_key_set = False
                st.info("💡 App will work in demo mode without API key")
            
            # Quick actions
            st.subheader("Quick Actions")
            
            col1, col2 = st.columns(2)
            with col1:
                if st.button("🔍 Search Help"):
                    self.add_quick_message("What features are available? Can you show me help?")
            
            with col2:
                if st.button("📋 Example Query"):
                    self.add_quick_message("Search for pages about 'project planning' in my workspace")
            
            # Information section
            st.subheader("About")
            st.info("""
            **Notion Agent Features:**
            - 🔍 Search pages and databases
            - 📄 Create new pages
            - 🗄️ Query databases  
            - ❓ Get help and guidance
            
            **Note:** Set NOTION_API_KEY environment variable for full functionality.
            """)
    
    def add_quick_message(self, message: str):
        """Add a quick message to the chat"""
        if st.session_state.agent_connected and st.session_state.session_id:
            st.session_state.messages.append({
                "role": "user",
                "content": message,
                "timestamp": datetime.now()
            })
            st.rerun()
    
    def restart_session(self):
        """Restart the session with the Notion agent"""
        st.session_state.session_id = self.create_session()
        st.session_state.messages = []
        if st.session_state.session_id:
            st.success("New session created!")
        st.rerun()
    
    def render_chat_interface(self):
        """Render the main chat interface"""
        st.title("💬 Chat with Notion Agent")
        
        # Check connection status
        if not st.session_state.agent_connected:
            st.error("🚫 Cannot connect to ADK API server. Please check the sidebar for connection instructions.")
            return
        
        # Initialize session if needed
        if not st.session_state.session_id:
            with st.spinner("Creating session with Notion agent..."):
                st.session_state.session_id = self.create_session()
            
            if st.session_state.session_id:
                st.success("✅ Connected to Notion agent!")
                # Add welcome message
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": "Hello! I'm your Notion agent assistant. I can help you search pages, create content, query databases, and more. What would you like to do?",
                    "timestamp": datetime.now()
                })
            else:
                st.error("Failed to create session. Please check the ADK server.")
                return
        
        # Display chat messages
        chat_container = st.container()
        with chat_container:
            for message in st.session_state.messages:
                with st.chat_message(message["role"]):
                    st.write(message["content"])
                    
                    # Show timestamp for messages
                    timestamp = message.get("timestamp", datetime.now())
                    st.caption(f"{timestamp.strftime('%H:%M:%S')}")
        
        # Chat input
        if prompt := st.chat_input("Ask me about Notion operations...", disabled=not st.session_state.session_id):
            # Add user message
            st.session_state.messages.append({
                "role": "user",
                "content": prompt,
                "timestamp": datetime.now()
            })
            
            # Get agent response
            response = self.send_message(prompt)
            
            if response:
                # Add assistant response
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": response,
                    "timestamp": datetime.now()
                })
            
            # Rerun to update the interface
            st.rerun()
    
    def render_examples_section(self):
        """Render example queries section"""
        with st.expander("💡 Example Queries", expanded=False):
            st.write("**Search Operations:**")
            st.code('Search for pages about "project management"')
            st.code('Find databases in my workspace')
            
            st.write("**Page Creation:**")
            st.code('Create a new page titled "Meeting Notes" in my workspace')
            st.code('Help me create a project planning template')
            
            st.write("**Database Queries:**")
            st.code('Query my tasks database')
            st.code('Show me entries from my project tracker')
            
            st.write("**General Help:**")
            st.code('What can you help me with?')
            st.code('Show me all available commands')
    
    def run(self):
        """Main application entry point"""
        # Render sidebar
        self.render_sidebar()
        
        # Main content area
        col1, col2 = st.columns([3, 1])
        
        with col1:
            # Render chat interface
            self.render_chat_interface()
        
        with col2:
            # Render examples section
            self.render_examples_section()
            
            # Status indicators
            st.subheader("Status")
            
            # Agent status
            if st.session_state.agent_connected:
                st.success("🤖 Agent: Connected")
            else:
                st.error("🤖 Agent: Disconnected")
            
            # API key status
            if st.session_state.api_key_set:
                st.success("🔑 API Key: Set")
            else:
                st.warning("🔑 API Key: Demo Mode")
            
            # Session status
            if st.session_state.session_id:
                st.success("💬 Session: Active")
            else:
                st.error("💬 Session: Inactive")

def main():
    """Main function to run the Streamlit app"""
    app = NotionChatApp()
    app.run()

if __name__ == "__main__":
    main()