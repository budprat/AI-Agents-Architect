#!/usr/bin/env python3
"""
Memory-optimized Master Architect Chat Application
Implements lazy loading for ML models to prevent memory issues
"""

import streamlit as st
import asyncio
from typing import Optional, Dict, Any
import sys
import os
import gc
import psutil

# Add the parent directory to the path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agents.master_architect.agent import MasterArchitectAgent
from common.models import ChatMessage, ChatSession, MessageRole
from common.streaming_handler import StreamingHandler

# Lazy loading configuration
LAZY_LOAD_CONFIG = {
    "sentence_transformers": False,
    "nltk": False,
    "textblob": False,
    "chromadb": False,
    "spacy": False,
    "transformers": False
}

def get_memory_usage():
    """Get current memory usage in MB"""
    process = psutil.Process(os.getpid())
    return process.memory_info().rss / 1024 / 1024

def lazy_import(module_name: str):
    """Lazy import a module only when needed"""
    if module_name == "sentence_transformers" and not LAZY_LOAD_CONFIG["sentence_transformers"]:
        st.info(f"Loading {module_name}... (Memory: {get_memory_usage():.1f} MB)")
        import sentence_transformers
        LAZY_LOAD_CONFIG["sentence_transformers"] = True
        gc.collect()
    elif module_name == "nltk" and not LAZY_LOAD_CONFIG["nltk"]:
        st.info(f"Loading {module_name}... (Memory: {get_memory_usage():.1f} MB)")
        import nltk
        LAZY_LOAD_CONFIG["nltk"] = True
        gc.collect()
    # Add other modules as needed

class OptimizedMasterArchitectAgent(MasterArchitectAgent):
    """Memory-optimized version of MasterArchitectAgent"""
    
    def __init__(self, *args, **kwargs):
        # Skip heavy module initialization
        self._skip_heavy_modules = True
        super().__init__(*args, **kwargs)
    
    async def _initialize_modules(self):
        """Override to skip heavy module initialization"""
        if hasattr(self, '_skip_heavy_modules') and self._skip_heavy_modules:
            st.info("Using lightweight mode - ML modules will be loaded on demand")
            return
        await super()._initialize_modules()

def initialize_session_state():
    """Initialize Streamlit session state"""
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "session" not in st.session_state:
        st.session_state.session = ChatSession(
            id="test-session",
            user_id="test-user",
            messages=[]
        )
    if "agent" not in st.session_state:
        st.session_state.agent = None

async def get_or_create_agent():
    """Get or create the Master Architect agent"""
    if st.session_state.agent is None:
        with st.spinner("Initializing Master Architect (Optimized Mode)..."):
            st.info(f"Initial memory usage: {get_memory_usage():.1f} MB")
            st.session_state.agent = OptimizedMasterArchitectAgent(
                agent_id="master-architect-optimized",
                config={
                    "name": "Master Architect (Optimized)",
                    "description": "Memory-optimized version with lazy loading",
                    "model": "gpt-4o-mini",  # Use smaller model
                    "temperature": 0.7,
                    "enable_modules": False,  # Disable heavy modules initially
                    "lightweight_mode": True
                }
            )
            st.success(f"Agent initialized! Memory usage: {get_memory_usage():.1f} MB")
    return st.session_state.agent

async def process_message(user_input: str):
    """Process a user message"""
    # Add user message to chat
    user_message = ChatMessage(
        role=MessageRole.USER,
        content=user_input
    )
    st.session_state.messages.append(user_message)
    st.session_state.session.messages.append(user_message)
    
    # Get agent
    agent = await get_or_create_agent()
    
    # Create assistant message placeholder
    assistant_message = ChatMessage(
        role=MessageRole.ASSISTANT,
        content=""
    )
    st.session_state.messages.append(assistant_message)
    
    # Process with streaming
    message_placeholder = st.empty()
    full_response = ""
    
    try:
        # Check if ML features are needed based on user input
        if any(keyword in user_input.lower() for keyword in ["sentiment", "analyze", "nlp", "embedding"]):
            st.info("ML features requested - loading required modules...")
            lazy_import("sentence_transformers")
            lazy_import("nltk")
        
        # Process the message
        response_stream = await agent.process_streaming(
            message=user_input,
            session=st.session_state.session,
            stream_handler=StreamingHandler()
        )
        
        async for chunk in response_stream:
            if chunk.content:
                full_response += chunk.content
                message_placeholder.markdown(full_response + "▌")
        
        message_placeholder.markdown(full_response)
        assistant_message.content = full_response
        st.session_state.session.messages.append(assistant_message)
        
        # Garbage collection after processing
        gc.collect()
        
    except Exception as e:
        st.error(f"Error: {str(e)}")
        message_placeholder.markdown(f"Error processing message: {str(e)}")

def main():
    st.set_page_config(
        page_title="Master Architect v2.0 (Optimized)",
        page_icon="🏗️",
        layout="wide"
    )
    
    st.title("🏗️ Master Architect v2.0 - Memory Optimized")
    st.caption("Interactive agent design with lazy-loaded ML capabilities")
    
    # Show memory usage
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Memory Usage", f"{get_memory_usage():.1f} MB")
    with col2:
        st.metric("Mode", "Lightweight")
    with col3:
        if st.button("🗑️ Clear Memory"):
            gc.collect()
            st.success("Memory cleared!")
            st.rerun()
    
    initialize_session_state()
    
    # Display chat messages
    for message in st.session_state.messages:
        with st.chat_message(message.role.value):
            st.markdown(message.content)
    
    # Chat input
    if prompt := st.chat_input("Describe the agent you want to build..."):
        with st.chat_message("user"):
            st.markdown(prompt)
        
        with st.chat_message("assistant"):
            asyncio.run(process_message(prompt))

    # Sidebar with tips
    with st.sidebar:
        st.header("💡 Optimization Tips")
        st.markdown("""
        This optimized version:
        - Uses lazy loading for ML models
        - Runs with minimal memory footprint
        - Loads features only when needed
        - Performs garbage collection
        
        **Memory-Saving Features:**
        - Lightweight initialization
        - On-demand module loading
        - Smaller language model
        - Regular garbage collection
        
        **Try asking:**
        - "Help me design a customer service agent"
        - "Create a data analysis assistant"
        - "Build a code review agent"
        """)
        
        st.divider()
        st.caption("ML modules will load automatically when needed")

if __name__ == "__main__":
    main()