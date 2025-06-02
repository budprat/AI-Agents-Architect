import streamlit as st
import asyncio
from datetime import datetime
import json
import os
import sys
from pathlib import Path
from typing import Dict, List

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from common.a2a_client import A2AClient
from common.models import AgentResponse, AgentStatus


# Page configuration
st.set_page_config(
    page_title="Multi-Agent Chat System",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)


# Initialize session state
if "agent_conversations" not in st.session_state:
    st.session_state.agent_conversations = {}
if "active_agents" not in st.session_state:
    st.session_state.active_agents = ["coordinator"]
if "agent_urls" not in st.session_state:
    st.session_state.agent_urls = {
        "calculator": "http://localhost:8001",
        "weather": "http://localhost:8002",
        "translator": "http://localhost:8003",
        "coordinator": "http://localhost:8004"
    }


async def send_to_multiple_agents(message: str, agent_names: List[str]) -> Dict[str, AgentResponse]:
    """Send message to multiple agents concurrently"""
    tasks = []
    for agent_name in agent_names:
        url = st.session_state.agent_urls[agent_name]
        session_id = st.session_state.agent_conversations.get(agent_name, {}).get("session_id")
        
        async def send_to_agent(name, url, msg, sid):
            async with A2AClient(url) as client:
                return name, await client.run(message=msg, session_id=sid)
        
        tasks.append(send_to_agent(agent_name, url, message, session_id))
    
    results = await asyncio.gather(*tasks, return_exceptions=True)
    
    responses = {}
    for result in results:
        if isinstance(result, Exception):
            st.error(f"Error: {str(result)}")
        else:
            agent_name, response = result
            responses[agent_name] = response
    
    return responses


# Sidebar
with st.sidebar:
    st.title("🤖 Multi-Agent Configuration")
    
    # Active agents selection
    st.subheader("Active Agents")
    available_agents = ["coordinator", "calculator", "weather", "translator"]
    active_agents = st.multiselect(
        "Select agents to interact with:",
        available_agents,
        default=st.session_state.active_agents,
        help="Choose which agents to send messages to"
    )
    st.session_state.active_agents = active_agents
    
    # Agent URLs
    with st.expander("Agent URLs", expanded=False):
        for agent_name in available_agents:
            url = st.text_input(
                f"{agent_name.capitalize()}:",
                value=st.session_state.agent_urls[agent_name],
                key=f"{agent_name}_url_config"
            )
            st.session_state.agent_urls[agent_name] = url
    
    # Session management
    st.subheader("Session Management")
    if st.button("Clear All Sessions", use_container_width=True):
        st.session_state.agent_conversations = {}
        st.rerun()
    
    # Agent health status
    st.subheader("Agent Status")
    if st.button("Check Health", use_container_width=True):
        async def check_all_health():
            health_status = {}
            for agent_name in available_agents:
                async with A2AClient(st.session_state.agent_urls[agent_name]) as client:
                    health = await client.health_check()
                    health_status[agent_name] = health
            return health_status
        
        health_results = asyncio.run(check_all_health())
        for agent, status in health_results.items():
            if status:
                st.success(f"✅ {agent.capitalize()}")
            else:
                st.error(f"❌ {agent.capitalize()}")


# Main interface
st.title("🤖 Multi-Agent Chat System")
st.markdown("Interact with multiple AI agents simultaneously")

# Create tabs for different views
tab1, tab2, tab3 = st.tabs(["💬 Chat", "📊 Agent Comparison", "📈 Analytics"])

with tab1:
    # Chat interface
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("Send Message to Active Agents")
        
        # Message input
        message = st.text_area("Your message:", height=100)
        
        col_send, col_clear = st.columns(2)
        with col_send:
            send_button = st.button("Send to All Active Agents", type="primary", use_container_width=True)
        with col_clear:
            if st.button("Clear Chat", use_container_width=True):
                for agent in st.session_state.active_agents:
                    if agent in st.session_state.agent_conversations:
                        st.session_state.agent_conversations[agent] = {
                            "messages": [],
                            "session_id": None
                        }
                st.rerun()
    
    with col2:
        st.subheader("Active Agents")
        for agent in st.session_state.active_agents:
            st.info(f"🤖 {agent.capitalize()}")
    
    if send_button and message:
        with st.spinner("Sending to agents..."):
            # Send to all active agents
            responses = asyncio.run(send_to_multiple_agents(message, st.session_state.active_agents))
            
            # Update conversations
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            for agent_name in st.session_state.active_agents:
                if agent_name not in st.session_state.agent_conversations:
                    st.session_state.agent_conversations[agent_name] = {
                        "messages": [],
                        "session_id": None
                    }
                
                # Add user message
                st.session_state.agent_conversations[agent_name]["messages"].append({
                    "role": "user",
                    "content": message,
                    "timestamp": timestamp
                })
                
                # Add agent response
                if agent_name in responses:
                    response = responses[agent_name]
                    st.session_state.agent_conversations[agent_name]["messages"].append({
                        "role": "assistant",
                        "content": response.message,
                        "timestamp": response.timestamp.strftime("%Y-%m-%d %H:%M:%S"),
                        "status": response.status,
                        "data": response.data
                    })
                    
                    # Update session ID
                    if response.session_id:
                        st.session_state.agent_conversations[agent_name]["session_id"] = response.session_id
        
        st.rerun()
    
    # Display conversations
    st.markdown("---")
    st.subheader("Agent Responses")
    
    # Create columns for each active agent
    if st.session_state.active_agents:
        cols = st.columns(len(st.session_state.active_agents))
        
        for idx, agent_name in enumerate(st.session_state.active_agents):
            with cols[idx]:
                st.markdown(f"### {agent_name.capitalize()}")
                
                if agent_name in st.session_state.agent_conversations:
                    messages = st.session_state.agent_conversations[agent_name]["messages"]
                    
                    # Show last few messages
                    for msg in messages[-6:]:  # Show last 3 exchanges
                        if msg["role"] == "user":
                            st.markdown(f"**You:** {msg['content']}")
                        else:
                            st.markdown(f"**{agent_name.capitalize()}:** {msg['content']}")
                            if msg.get("status") != AgentStatus.SUCCESS:
                                st.error(f"Status: {msg.get('status')}")
                        st.caption(msg["timestamp"])
                        st.markdown("---")
                else:
                    st.info("No messages yet")

with tab2:
    st.subheader("Agent Response Comparison")
    
    if st.session_state.agent_conversations:
        # Get the last user message
        last_messages = {}
        for agent, conv in st.session_state.agent_conversations.items():
            if conv["messages"]:
                # Find last user message and its response
                for i in range(len(conv["messages"]) - 1, -1, -1):
                    if conv["messages"][i]["role"] == "user":
                        user_msg = conv["messages"][i]["content"]
                        if i + 1 < len(conv["messages"]):
                            agent_response = conv["messages"][i + 1]
                            last_messages[agent] = {
                                "query": user_msg,
                                "response": agent_response["content"],
                                "timestamp": agent_response["timestamp"],
                                "data": agent_response.get("data", {})
                            }
                        break
        
        if last_messages:
            # Display the query
            st.markdown("**Last Query:**")
            query = next(iter(last_messages.values()))["query"]
            st.info(query)
            
            # Compare responses
            st.markdown("**Agent Responses:**")
            for agent, msg_data in last_messages.items():
                with st.expander(f"{agent.capitalize()} Response"):
                    st.write(msg_data["response"])
                    st.caption(f"Timestamp: {msg_data['timestamp']}")
                    if msg_data["data"]:
                        st.json(msg_data["data"])
        else:
            st.info("No responses to compare yet")
    else:
        st.info("Send a message to see agent comparisons")

with tab3:
    st.subheader("Agent Analytics")
    
    # Calculate metrics
    total_messages = 0
    agent_metrics = {}
    
    for agent, conv in st.session_state.agent_conversations.items():
        messages = conv["messages"]
        agent_messages = [m for m in messages if m["role"] == "assistant"]
        agent_metrics[agent] = {
            "total_responses": len(agent_messages),
            "success_rate": sum(1 for m in agent_messages if m.get("status") == AgentStatus.SUCCESS) / len(agent_messages) if agent_messages else 0,
            "avg_response_length": sum(len(m["content"]) for m in agent_messages) / len(agent_messages) if agent_messages else 0
        }
        total_messages += len(agent_messages)
    
    # Display metrics
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Total Responses", total_messages)
    
    with col2:
        st.metric("Active Agents", len(st.session_state.active_agents))
    
    with col3:
        st.metric("Total Sessions", len([a for a in st.session_state.agent_conversations if st.session_state.agent_conversations[a].get("session_id")]))
    
    # Agent performance
    st.markdown("---")
    st.markdown("### Agent Performance")
    
    if agent_metrics:
        # Create a table
        import pandas as pd
        
        metrics_data = []
        for agent, metrics in agent_metrics.items():
            metrics_data.append({
                "Agent": agent.capitalize(),
                "Total Responses": metrics["total_responses"],
                "Success Rate": f"{metrics['success_rate']*100:.1f}%",
                "Avg Response Length": f"{metrics['avg_response_length']:.0f} chars"
            })
        
        df = pd.DataFrame(metrics_data)
        st.dataframe(df, use_container_width=True, hide_index=True)
    else:
        st.info("No data available yet")

# Footer
st.markdown("---")
st.markdown("Multi-Agent Chat System | Built with Google ADK and A2A Protocol")