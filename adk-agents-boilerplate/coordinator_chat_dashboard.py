#!/usr/bin/env python3
"""
Streamlit Dashboard for Coordinator Agent Chat

This dashboard provides a user-friendly interface to chat with the coordinator agent
via the ADK API server. The coordinator can orchestrate multiple specialized agents
for complex multi-domain tasks.

Usage: streamlit run coordinator_chat_dashboard.py
"""

import streamlit as st
import requests
import json
import time
from datetime import datetime
from typing import Dict, Any, List

# Configuration
ADK_SERVER_URL = "http://localhost:8000"
AGENT_NAME = "coordinator"

# Page configuration
st.set_page_config(
    page_title="Coordinator Agent Chat",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Handle WebSocket connection issues in cloud environments
if "streamlit" in st.__version__:
    # Add connection troubleshooting info
    if st.query_params.get("debug") == "true":
        st.sidebar.info("🔧 Debug mode enabled. WebSocket details available in browser console.")

def initialize_session_state():
    """Initialize session state variables"""
    if 'session_id' not in st.session_state:
        st.session_state.session_id = None
    if 'adk_session_id' not in st.session_state:
        st.session_state.adk_session_id = None
    if 'messages' not in st.session_state:
        st.session_state.messages = []
    if 'conversation_history' not in st.session_state:
        st.session_state.conversation_history = []

def create_adk_session() -> str:
    """Create a new ADK session and return the session ID"""
    try:
        session_data = {
            "session_id": f"coordinator-chat-{int(time.time())}"
        }
        
        response = requests.post(
            f"{ADK_SERVER_URL}/apps/{AGENT_NAME}/users/dashboard-user/sessions",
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
            
    except requests.RequestException as e:
        st.error(f"Error creating session: {str(e)}")
        return None

def send_message_to_coordinator(message: str, session_id: str) -> Dict[str, Any]:
    """Send message to coordinator agent via ADK API"""
    try:
        request_data = {
            "appName": AGENT_NAME,
            "userId": "dashboard-user",
            "sessionId": session_id,
            "newMessage": {
                "role": "user",
                "parts": [{"text": message}]
            }
        }
        
        response = requests.post(
            f"{ADK_SERVER_URL}/run",
            headers={"Content-Type": "application/json"},
            json=request_data,
            timeout=30
        )
        
        if response.status_code == 200:
            events = response.json()
            # Get the last event which contains the agent's response
            if events and len(events) > 0:
                last_event = events[-1]
                if "content" in last_event and "parts" in last_event["content"]:
                    parts = last_event["content"]["parts"]
                    if parts and len(parts) > 0 and "text" in parts[0]:
                        return {
                            "success": True,
                            "response": parts[0]["text"],
                            "events": events
                        }
            
            return {
                "success": False,
                "error": "No valid response found in events"
            }
        else:
            return {
                "success": False,
                "error": f"HTTP {response.status_code}: {response.text}"
            }
            
    except requests.RequestException as e:
        return {
            "success": False,
            "error": f"Request error: {str(e)}"
        }

def display_message(message: Dict[str, Any]):
    """Display a chat message with proper styling"""
    role = message["role"]
    content = message["content"]
    timestamp = message.get("timestamp", "")
    
    if role == "user":
        with st.chat_message("user"):
            st.write(content)
            if timestamp:
                st.caption(f"Sent at {timestamp}")
    else:
        with st.chat_message("assistant"):
            st.write(content)
            if timestamp:
                st.caption(f"Response at {timestamp}")

def display_agent_capabilities():
    """Display information about the coordinator agent's capabilities"""
    st.sidebar.markdown("### 🎯 Coordinator Agent Capabilities")
    
    capabilities = [
        "**Multi-Agent Coordination**: Orchestrates calculator, weather, and translator agents",
        "**Complex Query Handling**: Breaks down tasks requiring multiple agents",
        "**Workflow Orchestration**: Manages sequential and parallel task execution",
        "**Result Aggregation**: Combines outputs from different agents coherently"
    ]
    
    for capability in capabilities:
        st.sidebar.markdown(f"• {capability}")

def display_example_queries():
    """Display example queries that showcase coordinator capabilities"""
    st.sidebar.markdown("### 💡 Example Queries")
    
    examples = [
        "What is 25% of 180 and what's the weather in New York?",
        "Translate 'hello world' to Spanish and calculate 2^10",
        "Create a workflow to calculate circle area (radius 5), translate to French, get Paris weather",
        "How do you say 'good morning' in French and what's 15 × 23?",
        "Get weather for London and calculate the square root of 144"
    ]
    
    for i, example in enumerate(examples, 1):
        if st.sidebar.button(f"Try Example {i}", key=f"example_{i}"):
            st.session_state.example_query = example

def display_conversation_stats():
    """Display conversation statistics"""
    if st.session_state.messages:
        total_messages = len(st.session_state.messages)
        user_messages = len([m for m in st.session_state.messages if m["role"] == "user"])
        assistant_messages = len([m for m in st.session_state.messages if m["role"] == "assistant"])
        
        st.sidebar.markdown("### 📊 Conversation Stats")
        st.sidebar.metric("Total Messages", total_messages)
        st.sidebar.metric("Your Messages", user_messages)
        st.sidebar.metric("Agent Responses", assistant_messages)

def main():
    """Main dashboard function"""
    initialize_session_state()
    
    # Header
    st.title("🤖 Coordinator Agent Chat Dashboard")
    st.markdown("""
    Chat with the **Coordinator Agent** that can orchestrate multiple specialized agents 
    (calculator, weather, translator) to handle complex multi-domain tasks.
    """)
    
    # Sidebar
    with st.sidebar:
        st.markdown("### 🔧 Session Management")
        
        # Session status
        if st.session_state.adk_session_id:
            st.success(f"✅ Connected to ADK Session")
            st.code(st.session_state.adk_session_id[:16] + "...")
        else:
            st.warning("❌ No active session")
        
        # Session controls
        col1, col2 = st.columns(2)
        with col1:
            if st.button("🚀 Start Session"):
                session_id = create_adk_session()
                if session_id:
                    st.session_state.adk_session_id = session_id
                    st.success("Session created!")
                    st.rerun()
        
        with col2:
            if st.button("🔄 Reset Chat"):
                st.session_state.messages = []
                st.session_state.conversation_history = []
                st.session_state.adk_session_id = None
                st.success("Chat reset!")
                st.rerun()
        
        st.divider()
        display_agent_capabilities()
        st.divider()
        display_example_queries()
        st.divider()
        display_conversation_stats()
    
    # Main chat interface
    if not st.session_state.adk_session_id:
        st.info("👈 Please start a session using the sidebar to begin chatting.")
        return
    
    # Display chat messages
    for message in st.session_state.messages:
        display_message(message)
    
    # Handle example query
    if hasattr(st.session_state, 'example_query'):
        user_input = st.session_state.example_query
        delattr(st.session_state, 'example_query')
    else:
        # Chat input
        user_input = st.chat_input("Ask the coordinator agent anything...")
    
    if user_input:
        # Add user message
        timestamp = datetime.now().strftime("%H:%M:%S")
        user_message = {
            "role": "user",
            "content": user_input,
            "timestamp": timestamp
        }
        st.session_state.messages.append(user_message)
        display_message(user_message)
        
        # Show thinking indicator
        with st.chat_message("assistant"):
            with st.spinner("Coordinator is orchestrating agents..."):
                # Send to coordinator agent
                result = send_message_to_coordinator(user_input, st.session_state.adk_session_id)
        
        # Display response
        timestamp = datetime.now().strftime("%H:%M:%S")
        if result["success"]:
            assistant_message = {
                "role": "assistant",
                "content": result["response"],
                "timestamp": timestamp
            }
            st.session_state.messages.append(assistant_message)
            
            # Display the response
            with st.chat_message("assistant"):
                st.write(result["response"])
                st.caption(f"Response at {timestamp}")
                
                # Show coordination details if available
                if "events" in result and len(result["events"]) > 1:
                    with st.expander("🔍 View Coordination Details"):
                        for i, event in enumerate(result["events"]):
                            st.json({
                                f"Event {i+1}": {
                                    "role": event.get("content", {}).get("role", "unknown"),
                                    "type": "function_call" if "functionCall" in str(event) else "response"
                                }
                            })
        else:
            error_message = {
                "role": "assistant",
                "content": f"❌ Error: {result['error']}",
                "timestamp": timestamp
            }
            st.session_state.messages.append(error_message)
            
            with st.chat_message("assistant"):
                st.error(f"Error: {result['error']}")
                st.caption(f"Error at {timestamp}")
        
        st.rerun()

if __name__ == "__main__":
    main()