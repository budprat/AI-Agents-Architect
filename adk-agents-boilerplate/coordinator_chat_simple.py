#!/usr/bin/env python3
"""
Simple Coordinator Agent Chat Interface

A minimal Streamlit app with reduced WebSocket dependency for cloud environments.
This version is more reliable in cloud workstations and proxy environments.

Usage: streamlit run coordinator_chat_simple.py
"""

import streamlit as st
import requests
import json
import time
from datetime import datetime

# Configuration
ADK_SERVER_URL = "http://localhost:8000"
AGENT_NAME = "coordinator"

def main():
    st.title("🤖 Coordinator Agent Chat")
    st.markdown("**Simple interface for cloud environments**")
    
    # Initialize session state
    if 'messages' not in st.session_state:
        st.session_state.messages = []
    if 'adk_session_id' not in st.session_state:
        st.session_state.adk_session_id = None
    
    # Sidebar for session management
    with st.sidebar:
        st.header("Session Management")
        
        # Create session button
        if st.button("🚀 Create New Session"):
            try:
                session_data = {"session_id": f"coordinator-simple-{int(time.time())}"}
                response = requests.post(
                    f"{ADK_SERVER_URL}/apps/{AGENT_NAME}/users/simple-user/sessions",
                    headers={"Content-Type": "application/json"},
                    json=session_data,
                    timeout=10
                )
                
                if response.status_code == 200:
                    result = response.json()
                    st.session_state.adk_session_id = result.get("id")
                    st.success("✅ Session created!")
                else:
                    st.error(f"❌ Failed to create session: {response.status_code}")
            except Exception as e:
                st.error(f"❌ Error: {str(e)}")
        
        # Show session status
        if st.session_state.adk_session_id:
            st.success(f"✅ Active Session")
            st.code(st.session_state.adk_session_id[:20] + "...")
        else:
            st.warning("❌ No session")
        
        # Reset button
        if st.button("🔄 Reset"):
            st.session_state.messages = []
            st.session_state.adk_session_id = None
            st.success("Reset complete!")
            st.rerun()
        
        # Example queries
        st.header("💡 Examples")
        examples = [
            "Calculate 25% of 180 and get weather in NYC",
            "Translate 'hello' to Spanish and calculate 2^10",
            "What's 15×23 and weather in London?"
        ]
        
        for i, example in enumerate(examples):
            if st.button(f"Try: {example[:25]}...", key=f"ex_{i}"):
                if st.session_state.adk_session_id:
                    send_message(example)
                else:
                    st.error("Create a session first!")
    
    # Main chat area
    if not st.session_state.adk_session_id:
        st.info("👈 Create a session in the sidebar to start chatting")
        return
    
    # Display messages
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.write(msg["content"])
            if "timestamp" in msg:
                st.caption(msg["timestamp"])
    
    # Chat input form (more reliable than st.chat_input in cloud environments)
    with st.form("chat_form", clear_on_submit=True):
        user_input = st.text_input("Message:", placeholder="Ask the coordinator agent...")
        submitted = st.form_submit_button("Send 📤")
        
        if submitted and user_input:
            send_message(user_input)

def send_message(message):
    """Send message to coordinator and handle response"""
    timestamp = datetime.now().strftime("%H:%M:%S")
    
    # Add user message
    st.session_state.messages.append({
        "role": "user",
        "content": message,
        "timestamp": timestamp
    })
    
    # Show processing
    with st.spinner("🤖 Coordinator is working..."):
        try:
            # Send to ADK
            request_data = {
                "appName": AGENT_NAME,
                "userId": "simple-user",
                "sessionId": st.session_state.adk_session_id,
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
            
            timestamp = datetime.now().strftime("%H:%M:%S")
            
            if response.status_code == 200:
                events = response.json()
                if events and len(events) > 0:
                    last_event = events[-1]
                    if ("content" in last_event and 
                        "parts" in last_event["content"] and 
                        len(last_event["content"]["parts"]) > 0 and 
                        "text" in last_event["content"]["parts"][0]):
                        
                        response_text = last_event["content"]["parts"][0]["text"]
                        st.session_state.messages.append({
                            "role": "assistant",
                            "content": response_text,
                            "timestamp": timestamp
                        })
                        st.success("✅ Response received!")
                    else:
                        st.session_state.messages.append({
                            "role": "assistant",
                            "content": "❌ No valid response received",
                            "timestamp": timestamp
                        })
                else:
                    st.error("❌ Empty response from server")
            else:
                st.error(f"❌ Server error: {response.status_code}")
                
        except requests.RequestException as e:
            timestamp = datetime.now().strftime("%H:%M:%S")
            st.session_state.messages.append({
                "role": "assistant",
                "content": f"❌ Connection error: {str(e)}",
                "timestamp": timestamp
            })
    
    # Refresh the page to show new messages
    st.rerun()

if __name__ == "__main__":
    main()