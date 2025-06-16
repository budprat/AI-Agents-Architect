#!/usr/bin/env python3
"""
Memory-optimized Master Architect Chat Application with Gemini
No mock fallback - uses real Gemini API when key is provided
"""

import streamlit as st
import asyncio
from typing import Optional, Dict, Any, AsyncGenerator
import sys
import os
import gc
import psutil
import google.generativeai as genai
import time

# Add the parent directory to the path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from common.models import ChatMessage, ChatSession, MessageRole

# Configure Gemini
GOOGLE_API_KEY = os.environ.get("GOOGLE_API_KEY", "")
if GOOGLE_API_KEY:
    genai.configure(api_key=GOOGLE_API_KEY)
    print(f"✅ Gemini configured with API key: {GOOGLE_API_KEY[:10]}...{GOOGLE_API_KEY[-4:]}")
else:
    print("❌ No GOOGLE_API_KEY found in environment")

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

class OptimizedMasterArchitectAgent:
    """Lightweight Master Architect implementation with real Gemini API"""
    
    def __init__(self, agent_id: str, config: dict):
        self.agent_id = agent_id
        self.config = config
        self.conversation_history = []
        self.api_available = False
        
        if not GOOGLE_API_KEY:
            st.error("❌ No Google API key found. Please set GOOGLE_API_KEY environment variable.")
            raise ValueError("GOOGLE_API_KEY is required")
        
        try:
            # Initialize and test Gemini model
            self.model = genai.GenerativeModel(config.get("model", "gemini-1.5-flash"))
            # Quick test to verify API key works
            test_response = self.model.generate_content("test", 
                generation_config=genai.types.GenerationConfig(max_output_tokens=10))
            self.api_available = True
            st.success(f"✅ Gemini API connected successfully! Model: {config.get('model', 'gemini-1.5-flash')}")
        except Exception as e:
            st.error(f"❌ Failed to initialize Gemini: {str(e)}")
            raise
    
    async def process_streaming(
        self, 
        message: str, 
        session: ChatSession,
        stream_handler=None
    ) -> AsyncGenerator[ChatMessage, None]:
        """Process message with streaming response - NO MOCK FALLBACK"""
        
        if not self.api_available:
            yield ChatMessage(role=MessageRole.ASSISTANT, 
                            content="Error: Gemini API is not available. Please check your API key.")
            return
        
        # Master Architect system prompt
        system_prompt = """You are the Master Architect v2.0, an AI assistant that helps design and build custom AI agents.

Your workflow includes:
1. Understanding Requirements - Gather detailed requirements and constraints
2. Analyzing Domain - Understand the problem space, users, and context
3. Designing Capabilities - Define specific features and behaviors
4. Selecting Tools - Choose appropriate technologies and frameworks
5. Creating Architecture - Design system structure and components
6. Implementing Agent - Provide code examples and implementation details
7. Testing & Validation - Define testing strategies and quality metrics
8. Deployment Planning - Prepare for production deployment

When responding:
- Be specific and detailed in your guidance
- Provide code examples where appropriate
- Suggest best practices and design patterns
- Consider scalability and maintainability
- Include error handling and edge cases
- Recommend testing approaches
- Think about security and performance"""
        
        try:
            # Build conversation context
            full_prompt = f"{system_prompt}\n\nConversation history:\n"
            
            # Include last 5 exchanges for context
            for msg in self.conversation_history[-10:]:
                role = msg.get("role", "user")
                content = msg.get("content", "")
                if content:
                    full_prompt += f"\n{role}: {content[:500]}...\n" if len(content) > 500 else f"\n{role}: {content}\n"
            
            full_prompt += f"\nUser: {message}\n\nAssistant: Please provide a detailed response following the Master Architect workflow."
            
            # Generate response with streaming
            response = await asyncio.to_thread(
                self.model.generate_content,
                full_prompt,
                stream=True,
                generation_config=genai.types.GenerationConfig(
                    temperature=0.7,
                    max_output_tokens=2048,
                    top_p=0.95,
                    top_k=40
                )
            )
            
            full_response = ""
            chunk_count = 0
            
            # Stream the response
            for chunk in response:
                if chunk.text:
                    chunk_count += 1
                    full_response += chunk.text
                    # Yield each chunk for streaming display
                    yield ChatMessage(role=MessageRole.ASSISTANT, content=chunk.text)
                    await asyncio.sleep(0.01)  # Small delay for smooth streaming
            
            # Save to conversation history
            self.conversation_history.append({"role": "user", "content": message})
            self.conversation_history.append({"role": "assistant", "content": full_response})
            
            # Log success
            if chunk_count > 0:
                st.caption(f"✅ Gemini response: {chunk_count} chunks, {len(full_response)} chars")
            
        except Exception as e:
            error_msg = f"Error calling Gemini API: {str(e)}"
            st.error(error_msg)
            yield ChatMessage(role=MessageRole.ASSISTANT, content=error_msg)
            
            # Log the error but don't fall back to mock
            print(f"Gemini API Error: {e}")

def initialize_session_state():
    """Initialize Streamlit session state"""
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "session" not in st.session_state:
        st.session_state.session = ChatSession(
            id="optimized-gemini-session",
            user_id="user",
            messages=[]
        )
    if "agent" not in st.session_state:
        st.session_state.agent = None

async def get_or_create_agent():
    """Get or create the Master Architect agent"""
    if st.session_state.agent is None:
        with st.spinner("Initializing Master Architect with Gemini (No Mock Mode)..."):
            st.info(f"Initial memory usage: {get_memory_usage():.1f} MB")
            try:
                st.session_state.agent = OptimizedMasterArchitectAgent(
                    agent_id="master-architect-optimized-gemini",
                    config={
                        "name": "Master Architect (Optimized Gemini)",
                        "description": "Memory-optimized with real Gemini API",
                        "model": "gemini-1.5-flash",
                        "temperature": 0.7
                    }
                )
                st.success(f"Agent initialized! Memory usage: {get_memory_usage():.1f} MB")
            except Exception as e:
                st.error(f"Failed to initialize agent: {str(e)}")
                return None
    return st.session_state.agent

async def process_message(user_input: str):
    """Process a user message"""
    # Get agent
    agent = await get_or_create_agent()
    if not agent:
        st.error("Unable to process message - agent initialization failed")
        return
    
    # Add user message to chat
    user_message = ChatMessage(
        role=MessageRole.USER,
        content=user_input
    )
    st.session_state.messages.append(user_message)
    st.session_state.session.messages.append(user_message)
    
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
        # Check if ML features are needed
        if any(keyword in user_input.lower() for keyword in ["sentiment", "analyze", "nlp", "embedding"]):
            st.info("ML features requested - loading required modules...")
            lazy_import("sentence_transformers")
            lazy_import("nltk")
        
        # Process the message
        start_time = time.time()
        chunk_count = 0
        
        async for chunk in agent.process_streaming(
            message=user_input,
            session=st.session_state.session
        ):
            if chunk.content:
                chunk_count += 1
                full_response += chunk.content
                message_placeholder.markdown(full_response + "▌")
        
        elapsed_time = time.time() - start_time
        message_placeholder.markdown(full_response)
        assistant_message.content = full_response
        st.session_state.session.messages.append(assistant_message)
        
        # Show metrics
        col1, col2, col3 = st.columns(3)
        with col1:
            st.caption(f"⏱️ Time: {elapsed_time:.1f}s")
        with col2:
            st.caption(f"📝 Length: {len(full_response)} chars")
        with col3:
            st.caption(f"🔢 Chunks: {chunk_count}")
        
        # Garbage collection
        gc.collect()
        
    except Exception as e:
        st.error(f"Error processing message: {str(e)}")
        message_placeholder.markdown(f"Error: {str(e)}")

def main():
    st.set_page_config(
        page_title="Master Architect v2.0 (Optimized Gemini)",
        page_icon="🏗️",
        layout="wide"
    )
    
    st.title("🏗️ Master Architect v2.0 - Optimized Gemini")
    st.caption("Real Gemini API responses - No mock data")
    
    # Show memory usage and API status
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Memory Usage", f"{get_memory_usage():.1f} MB")
    with col2:
        if GOOGLE_API_KEY:
            st.metric("API Status", "✅ Connected")
        else:
            st.metric("API Status", "❌ No Key")
    with col3:
        if st.button("🗑️ Clear Memory"):
            gc.collect()
            st.success("Memory cleared!")
            st.rerun()
    
    # Check API key
    if not GOOGLE_API_KEY:
        st.error("""
        ❌ **No Google API Key Found**
        
        Please set your Gemini API key:
        ```bash
        export GOOGLE_API_KEY="your-api-key-here"
        ```
        
        Then restart this application.
        """)
        st.stop()
    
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

    # Sidebar
    with st.sidebar:
        st.header("💡 Master Architect v2.0")
        
        # API Key info
        st.success(f"✅ Gemini API Active")
        st.caption(f"Key: {GOOGLE_API_KEY[:10]}...{GOOGLE_API_KEY[-4:]}")
        st.caption("Model: gemini-1.5-flash")
        
        st.divider()
        
        st.markdown("""
        **This is the REAL Gemini version:**
        - ✅ No mock responses
        - ✅ Full Gemini API integration
        - ✅ Memory optimized
        - ✅ Lazy loading for ML modules
        
        **8-Step Workflow:**
        1. 📋 Understanding Requirements
        2. 🔍 Domain Analysis
        3. 🎯 Capability Design
        4. 🛠️ Tool Selection
        5. 🏗️ Architecture Creation
        6. 💻 Implementation
        7. 🧪 Testing & Validation
        8. 🚀 Deployment Planning
        
        **Try these prompts:**
        - "Help me design a real-time monitoring agent"
        - "Create a machine learning pipeline agent"
        - "Build a multi-modal AI assistant"
        - "Design a distributed task processing agent"
        """)
        
        st.divider()
        
        # Quick actions
        if st.button("🤖 Customer Service Agent"):
            asyncio.run(process_message("Help me design a comprehensive customer service agent with NLP capabilities"))
            st.rerun()
        
        if st.button("📊 Data Pipeline Agent"):
            asyncio.run(process_message("Create a data pipeline agent that can process streaming data"))
            st.rerun()
        
        if st.button("🔍 AI Research Agent"):
            asyncio.run(process_message("Design an AI research agent that can analyze papers and summarize findings"))
            st.rerun()
        
        st.divider()
        st.caption("Powered by Google Gemini 1.5 Flash")

if __name__ == "__main__":
    # Verify API key is set
    if not GOOGLE_API_KEY:
        print("❌ ERROR: GOOGLE_API_KEY environment variable is not set")
        print("Please run: export GOOGLE_API_KEY='your-api-key'")
        sys.exit(1)
    
    main()