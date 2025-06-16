#!/usr/bin/env python3
"""
Memory-optimized Master Architect Chat Application with OpenAI
"""

import streamlit as st
import asyncio
from typing import Optional, Dict, Any, AsyncGenerator
import sys
import os
import gc
import psutil
from openai import AsyncOpenAI
import time

# Add the parent directory to the path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from common.models import ChatMessage, ChatSession, MessageRole

# Configure OpenAI
OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY", "")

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

class OptimizedMasterArchitectAgent:
    """Lightweight Master Architect implementation with OpenAI"""
    
    def __init__(self, agent_id: str, config: dict):
        self.agent_id = agent_id
        self.config = config
        self.conversation_history = []
        self.use_mock = not OPENAI_API_KEY
        if not self.use_mock:
            self.client = AsyncOpenAI(api_key=OPENAI_API_KEY)
            self.model = config.get("model", "gpt-4o-mini")
    
    async def process_streaming(
        self, 
        message: str, 
        session: ChatSession,
        stream_handler=None
    ) -> AsyncGenerator[ChatMessage, None]:
        """Process message with streaming response"""
        
        if self.use_mock:
            # Mock response when no API key
            await asyncio.sleep(0.1)
            mock_response = self._get_mock_response(message)
            for word in mock_response.split():
                yield ChatMessage(role=MessageRole.ASSISTANT, content=word + " ")
                await asyncio.sleep(0.02)
            return
        
        # Build conversation history
        messages = [
            {
                "role": "system",
                "content": """You are the Master Architect v2.0, an AI assistant that helps design and build custom AI agents.

Your workflow includes:
1. Understanding Requirements - Clarify what the agent needs to do
2. Analyzing Domain - Identify the problem space and constraints
3. Designing Capabilities - Define agent features and behaviors
4. Selecting Tools - Choose appropriate tools and integrations
5. Creating Architecture - Design the system structure
6. Implementing Agent - Build the agent code
7. Testing & Validation - Ensure quality and functionality
8. Deployment Planning - Prepare for production use

Respond helpfully to agent design requests. When designing agents, be specific and provide actionable guidance."""
            }
        ]
        
        # Add conversation history (last 10 messages)
        for msg in self.conversation_history[-10:]:
            messages.append(msg)
        
        # Add current message
        messages.append({"role": "user", "content": message})
        
        try:
            # Create streaming completion
            stream = await self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                stream=True,
                temperature=0.7,
                max_tokens=2048
            )
            
            full_response = ""
            async for chunk in stream:
                if chunk.choices[0].delta.content:
                    content = chunk.choices[0].delta.content
                    full_response += content
                    yield ChatMessage(role=MessageRole.ASSISTANT, content=content)
            
            # Save to conversation history
            self.conversation_history.append({"role": "user", "content": message})
            self.conversation_history.append({"role": "assistant", "content": full_response})
            
        except Exception as e:
            # If API key is invalid, fall back to demo mode
            if "401" in str(e) or "Incorrect API key" in str(e):
                st.warning("Invalid API key detected. Falling back to Demo Mode.")
                self.use_mock = True
                mock_response = self._get_mock_response(message)
                for word in mock_response.split():
                    yield ChatMessage(role=MessageRole.ASSISTANT, content=word + " ")
                    await asyncio.sleep(0.02)
            else:
                error_msg = f"Error: {str(e)}"
                yield ChatMessage(role=MessageRole.ASSISTANT, content=error_msg)
    
    def _get_mock_response(self, message: str) -> str:
        """Generate mock response for testing"""
        message_lower = message.lower()
        
        if "help" in message_lower or "what can" in message_lower:
            return """I'm the Master Architect v2.0 (Running in Demo Mode - No API Key).

I can help you design AI agents through an 8-step workflow:

1. **Understanding Requirements** - Clarify your needs
2. **Domain Analysis** - Identify the problem space
3. **Capability Design** - Define agent features
4. **Tool Selection** - Choose appropriate tools
5. **Architecture Creation** - Design the system
6. **Implementation** - Build the agent
7. **Testing & Validation** - Ensure quality
8. **Deployment Planning** - Prepare for production

Try asking: "Help me design a customer service agent" or "Create a data analysis assistant"."""

        elif "customer service" in message_lower:
            return """Let's design a Customer Service Agent together!

**Step 1: Understanding Requirements**
- Handle customer inquiries 24/7
- Provide accurate product information
- Process returns and exchanges
- Escalate complex issues

**Step 2: Domain Analysis**
- E-commerce/retail domain
- Multi-channel support (chat, email)
- Integration with CRM systems

**Step 3: Key Capabilities**
- Natural language understanding
- Sentiment analysis for urgency
- Knowledge base search
- Order tracking integration

**Step 4: Recommended Tools**
- Database query tool
- Email integration
- Analytics dashboard
- Ticket management system

Would you like me to continue with the architecture design?"""

        elif "data analysis" in message_lower or "data analyst" in message_lower:
            return """I'll help you create a Data Analysis Agent!

**Step 1: Requirements Gathering**
- Analyze various data formats (CSV, Excel, JSON)
- Generate insights automatically
- Create visualizations
- Support natural language queries

**Step 2: Domain Analysis**
- Business intelligence focus
- Statistical analysis capability
- Real-time data processing

**Step 3: Core Capabilities**
- Data ingestion and cleaning
- Statistical computations
- Chart generation
- Anomaly detection

**Step 4: Essential Tools**
- File operations (pandas integration)
- Database connectors
- Visualization libraries
- Export functionality

Shall we proceed with designing the architecture?"""

        else:
            return f"""I understand you want to: "{message}"

Let me guide you through designing an AI agent for this purpose.

**Starting with Step 1: Understanding Requirements**

Could you tell me more about:
- What specific tasks should this agent handle?
- Who will be the primary users?
- What systems does it need to integrate with?
- What are the success metrics?

This will help me create the best agent design for your needs."""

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
        with st.spinner("Initializing Master Architect (OpenAI Mode)..."):
            st.info(f"Initial memory usage: {get_memory_usage():.1f} MB")
            st.session_state.agent = OptimizedMasterArchitectAgent(
                agent_id="master-architect-openai",
                config={
                    "name": "Master Architect (OpenAI)",
                    "description": "OpenAI-powered agent design assistant",
                    "model": "gpt-4o-mini",  # Using mini model for efficiency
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
        start_time = time.time()
        async for chunk in agent.process_streaming(
            message=user_input,
            session=st.session_state.session
        ):
            if chunk.content:
                full_response += chunk.content
                message_placeholder.markdown(full_response + "▌")
        
        elapsed_time = time.time() - start_time
        message_placeholder.markdown(full_response)
        assistant_message.content = full_response
        st.session_state.session.messages.append(assistant_message)
        
        # Show response time
        st.caption(f"Response time: {elapsed_time:.1f}s")
        
        # Garbage collection after processing
        gc.collect()
        
    except Exception as e:
        st.error(f"Error: {str(e)}")
        message_placeholder.markdown(f"Error processing message: {str(e)}")

def main():
    st.set_page_config(
        page_title="Master Architect v2.0 (OpenAI)",
        page_icon="🏗️",
        layout="wide"
    )
    
    st.title("🏗️ Master Architect v2.0 - OpenAI Powered")
    st.caption("Interactive agent design with OpenAI GPT-4")
    
    # Show memory usage
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Memory Usage", f"{get_memory_usage():.1f} MB")
    with col2:
        st.metric("Mode", "OpenAI API" if OPENAI_API_KEY else "Demo Mode")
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
        st.header("💡 Master Architect v2.0")
        
        # API Key status
        if OPENAI_API_KEY:
            st.success("✅ OpenAI API Key configured")
            st.caption(f"Model: gpt-4o-mini")
        else:
            st.warning("⚠️ Running in Demo Mode (No API Key)")
            st.caption("Set OPENAI_API_KEY environment variable for full functionality")
        
        st.divider()
        
        st.markdown("""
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
        - "Help me design a customer service agent"
        - "Create a data analysis assistant"
        - "Build a code review agent"
        - "Design an AI tutor for teaching Python"
        - "Create a content moderation agent"
        """)
        
        st.divider()
        
        st.markdown("""
        **Features:**
        - Real-time streaming responses
        - Memory optimized (<200MB)
        - Lazy loading for ML modules
        - Full agent design guidance
        - Code generation capabilities
        """)
        
        st.divider()
        st.caption("Powered by OpenAI GPT-4")

if __name__ == "__main__":
    main()