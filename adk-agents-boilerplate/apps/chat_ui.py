import streamlit as st
import asyncio
from datetime import datetime
import json
import os
import sys
from pathlib import Path

# Add parent directory to path for standalone execution
# This is acceptable for entry point scripts
sys.path.append(str(Path(__file__).parent.parent))

from common.a2a_client import A2AClient
from common.models import AgentResponse, AgentStatus
from agents.agent_factory import AgentFactory

# Import all agents to register them
from agents.calculator import CalculatorAgent
from agents.weather import WeatherAgent
from agents.translator import TranslatorAgent
from agents.coordinator import CoordinatorAgent


# Page configuration
st.set_page_config(
    page_title="AI Agents Chat",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)


# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = []
if "session_id" not in st.session_state:
    st.session_state.session_id = None
if "selected_agent" not in st.session_state:
    st.session_state.selected_agent = "coordinator"
if "agent_urls" not in st.session_state:
    st.session_state.agent_urls = {
        "calculator": "http://localhost:8001",
        "weather": "http://localhost:8002",
        "translator": "http://localhost:8003",
        "coordinator": "http://localhost:8004"
    }


async def send_message(agent_url: str, message: str, session_id: str = None):
    """Send message to agent and get response"""
    async with A2AClient(agent_url) as client:
        response = await client.run(
            message=message,
            session_id=session_id
        )
        return response


def display_message(role: str, content: str, timestamp: str = None, status: str = None):
    """Display a chat message"""
    if role == "user":
        avatar = "👤"
    else:
        avatar = "🤖"
    
    with st.chat_message(role, avatar=avatar):
        st.write(content)
        if timestamp:
            st.caption(f"{timestamp}")
        if status and status != AgentStatus.SUCCESS:
            st.error(f"Status: {status}")


# Sidebar
with st.sidebar:
    st.title("🤖 AI Agents Configuration")
    
    # Agent selection
    st.subheader("Select Agent")
    available_agents = ["coordinator", "calculator", "weather", "translator"]
    selected_agent = st.selectbox(
        "Choose an agent:",
        available_agents,
        index=available_agents.index(st.session_state.selected_agent),
        help="Select which agent to chat with"
    )
    st.session_state.selected_agent = selected_agent
    
    # Agent URLs configuration
    st.subheader("Agent URLs")
    for agent_name in available_agents:
        url = st.text_input(
            f"{agent_name.capitalize()} Agent URL:",
            value=st.session_state.agent_urls.get(agent_name, f"http://localhost:800{available_agents.index(agent_name)+1}"),
            key=f"{agent_name}_url"
        )
        st.session_state.agent_urls[agent_name] = url
    
    # Session management
    st.subheader("Session Management")
    col1, col2 = st.columns(2)
    with col1:
        if st.button("New Session", use_container_width=True):
            st.session_state.messages = []
            st.session_state.session_id = None
            st.rerun()
    
    with col2:
        if st.button("Clear History", use_container_width=True):
            st.session_state.messages = []
            st.rerun()
    
    if st.session_state.session_id:
        st.info(f"Session ID: {st.session_state.session_id[:8]}...")
    
    # Agent information
    st.subheader("Agent Information")
    if st.button("Get Agent Metadata"):
        async def get_metadata():
            async with A2AClient(st.session_state.agent_urls[selected_agent]) as client:
                metadata = await client.get_metadata()
                if metadata:
                    st.json(metadata.model_dump())
                else:
                    st.error("Failed to fetch metadata")
        
        asyncio.run(get_metadata())


# Main chat interface
st.title("🤖 AI Agents Chat Interface")
st.markdown(f"Currently chatting with: **{st.session_state.selected_agent.capitalize()} Agent**")

# Display chat messages
for message in st.session_state.messages:
    display_message(
        message["role"],
        message["content"],
        message.get("timestamp"),
        message.get("status")
    )

# Chat input
if prompt := st.chat_input("Type your message here..."):
    # Add user message
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    st.session_state.messages.append({
        "role": "user",
        "content": prompt,
        "timestamp": timestamp
    })
    display_message("user", prompt, timestamp)
    
    # Get agent response
    with st.spinner(f"Waiting for {st.session_state.selected_agent} agent..."):
        try:
            # Send message to agent
            response = asyncio.run(send_message(
                st.session_state.agent_urls[st.session_state.selected_agent],
                prompt,
                st.session_state.session_id
            ))
            
            # Update session ID if provided
            if response.session_id:
                st.session_state.session_id = response.session_id
            
            # Add agent response
            agent_timestamp = response.timestamp.strftime("%Y-%m-%d %H:%M:%S")
            st.session_state.messages.append({
                "role": "assistant",
                "content": response.message,
                "timestamp": agent_timestamp,
                "status": response.status,
                "data": response.data
            })
            
            # Display response
            display_message("assistant", response.message, agent_timestamp, response.status)
            
            # Show additional data if available
            if response.data:
                with st.expander("Additional Data"):
                    st.json(response.data)
            
        except Exception as e:
            error_msg = f"Error: {str(e)}"
            st.session_state.messages.append({
                "role": "assistant",
                "content": error_msg,
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "status": AgentStatus.ERROR
            })
            st.error(error_msg)
    
    st.rerun()

# Footer
st.markdown("---")
st.markdown("Built with Google ADK and A2A Protocol | [GitHub](https://github.com/your-repo)")