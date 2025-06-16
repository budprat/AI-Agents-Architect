#!/usr/bin/env python3
"""
Master Architect Chat Application with Google Gemini API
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

class GeminiMasterArchitectAgent:
    """Master Architect implementation with Google Gemini"""
    
    def __init__(self, agent_id: str, config: dict):
        self.agent_id = agent_id
        self.config = config
        self.conversation_history = []
        self.use_mock = not GOOGLE_API_KEY
        
        if not self.use_mock:
            try:
                self.model = genai.GenerativeModel(config.get("model", "gemini-1.5-flash"))
                # Test the API key
                self.model.generate_content("test")
                st.success("✅ Gemini API connected successfully!")
            except Exception as e:
                st.error(f"❌ Gemini API error: {str(e)}")
                self.use_mock = True
    
    async def process_streaming(
        self, 
        message: str, 
        session: ChatSession,
        stream_handler=None
    ) -> AsyncGenerator[ChatMessage, None]:
        """Process message with streaming response"""
        
        if self.use_mock:
            # Mock response when no API key or API error
            await asyncio.sleep(0.1)
            mock_response = self._get_mock_response(message)
            for word in mock_response.split():
                yield ChatMessage(role=MessageRole.ASSISTANT, content=word + " ")
                await asyncio.sleep(0.02)
            return
        
        # System prompt for Master Architect
        system_prompt = """You are the Master Architect v2.0, an AI assistant that helps design and build custom AI agents.

Your workflow includes:
1. Understanding Requirements - Clarify what the agent needs to do
2. Analyzing Domain - Identify the problem space and constraints
3. Designing Capabilities - Define agent features and behaviors
4. Selecting Tools - Choose appropriate tools and integrations
5. Creating Architecture - Design the system structure
6. Implementing Agent - Build the agent code
7. Testing & Validation - Ensure quality and functionality
8. Deployment Planning - Prepare for production use

When designing agents:
- Be specific and provide actionable guidance
- Include code examples where appropriate
- Suggest best practices and design patterns
- Consider scalability and maintainability
- Provide comprehensive testing strategies"""
        
        # Build conversation with context
        full_prompt = f"{system_prompt}\n\nConversation history:\n"
        for msg in self.conversation_history[-5:]:  # Last 5 messages for context
            role = msg.get("role", "user")
            content = msg.get("content", "")
            full_prompt += f"{role}: {content}\n"
        full_prompt += f"\nUser: {message}\n\nAssistant:"
        
        try:
            # Generate response with streaming
            response = await asyncio.to_thread(
                self.model.generate_content,
                full_prompt,
                stream=True,
                generation_config=genai.types.GenerationConfig(
                    temperature=0.7,
                    max_output_tokens=2048,
                )
            )
            
            full_response = ""
            for chunk in response:
                if chunk.text:
                    full_response += chunk.text
                    # Stream word by word
                    words = chunk.text.split()
                    for word in words:
                        yield ChatMessage(role=MessageRole.ASSISTANT, content=word + " ")
                        await asyncio.sleep(0.01)
            
            # Save to conversation history
            self.conversation_history.append({"role": "user", "content": message})
            self.conversation_history.append({"role": "assistant", "content": full_response})
            
        except Exception as e:
            error_msg = f"Error: {str(e)}"
            if "API_KEY_INVALID" in str(e) or "403" in str(e):
                st.error("❌ Invalid Gemini API key. Switching to demo mode.")
                self.use_mock = True
                # Fall back to mock response
                mock_response = self._get_mock_response(message)
                for word in mock_response.split():
                    yield ChatMessage(role=MessageRole.ASSISTANT, content=word + " ")
                    await asyncio.sleep(0.02)
            else:
                yield ChatMessage(role=MessageRole.ASSISTANT, content=error_msg)
    
    def _get_mock_response(self, message: str) -> str:
        """Generate mock response for testing"""
        message_lower = message.lower()
        
        if "help" in message_lower or "what can" in message_lower:
            return """I'm the Master Architect v2.0 (Running in Demo Mode).

I help design AI agents through an 8-step workflow:

1. **Understanding Requirements** - Define what your agent needs to do
2. **Domain Analysis** - Understand the problem space
3. **Capability Design** - Design agent features
4. **Tool Selection** - Choose the right tools
5. **Architecture Creation** - Design system structure
6. **Implementation** - Build the agent
7. **Testing & Validation** - Ensure quality
8. **Deployment Planning** - Prepare for production

Try: "Help me design a customer service agent" or "Create a data analysis assistant"."""

        elif "customer service" in message_lower:
            return """Let's design a Customer Service Agent!

**Step 1: Requirements**
- 24/7 availability for customer inquiries
- Multi-language support
- Sentiment analysis for priority handling
- Integration with ticketing systems

**Step 2: Domain Analysis**
- E-commerce/SaaS context
- Common issues: orders, billing, technical support
- Need for escalation paths

**Step 3: Capabilities**
- Natural language understanding
- Knowledge base search
- Ticket creation/tracking
- Sentiment detection

**Step 4: Tools**
- LangChain for conversation flow
- PostgreSQL for data
- Redis for caching
- REST APIs for integrations

Would you like me to design the architecture?"""

        else:
            return f"""I'll help you design an agent for: "{message}"

Let's start with Step 1: Understanding Requirements

Please tell me:
- What specific tasks should this agent handle?
- Who are the users?
- What systems need integration?
- What are success metrics?

This helps me create the best design for your needs."""

def initialize_session_state():
    """Initialize Streamlit session state"""
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "session" not in st.session_state:
        st.session_state.session = ChatSession(
            id="gemini-session",
            user_id="user",
            messages=[]
        )
    if "agent" not in st.session_state:
        st.session_state.agent = None

async def get_or_create_agent():
    """Get or create the Master Architect agent"""
    if st.session_state.agent is None:
        with st.spinner("Initializing Master Architect with Gemini..."):
            st.info(f"Initial memory usage: {get_memory_usage():.1f} MB")
            st.session_state.agent = GeminiMasterArchitectAgent(
                agent_id="master-architect-gemini",
                config={
                    "name": "Master Architect (Gemini)",
                    "description": "Gemini-powered agent design assistant",
                    "model": "gemini-1.5-flash",
                    "temperature": 0.7
                }
            )
            st.success(f"Agent initialized! Memory usage: {get_memory_usage():.1f} MB")
    return st.session_state.agent

async def process_message(user_input: str):
    """Process a user message"""
    # Add user message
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
        # Check if ML features are needed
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
        
        # Show response metrics
        col1, col2 = st.columns(2)
        with col1:
            st.caption(f"⏱️ Response time: {elapsed_time:.1f}s")
        with col2:
            st.caption(f"📝 Length: {len(full_response)} chars")
        
        # Garbage collection
        gc.collect()
        
    except Exception as e:
        st.error(f"Error: {str(e)}")
        message_placeholder.markdown(f"Error processing message: {str(e)}")

def main():
    st.set_page_config(
        page_title="Master Architect v2.0 (Gemini)",
        page_icon="🏗️",
        layout="wide"
    )
    
    st.title("🏗️ Master Architect v2.0 - Gemini Powered")
    st.caption("Interactive agent design with Google Gemini")
    
    # Show metrics
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Memory Usage", f"{get_memory_usage():.1f} MB")
    with col2:
        st.metric("Mode", "Gemini API" if GOOGLE_API_KEY else "Demo Mode")
    with col3:
        if st.button("🗑️ Clear Memory"):
            gc.collect()
            st.success("Memory cleared!")
            st.rerun()
    
    initialize_session_state()
    
    # Display messages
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
        
        # API Key status
        if GOOGLE_API_KEY:
            st.success("✅ Gemini API Key configured")
            st.caption("Model: gemini-1.5-flash")
        else:
            st.warning("⚠️ Running in Demo Mode")
            st.caption("Set GOOGLE_API_KEY for full functionality")
        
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
        - "Design an AI tutor"
        - "Create a content moderation agent"
        """)
        
        st.divider()
        
        st.markdown("""
        **Features:**
        - Google Gemini 1.5 Flash
        - Real-time streaming
        - Memory optimized
        - Full agent design guidance
        - Production-ready examples
        """)
        
        st.divider()
        
        # Quick actions
        st.header("🎯 Quick Actions")
        
        if st.button("🤖 Customer Service Agent"):
            asyncio.run(process_message("Help me design a customer service agent"))
            st.rerun()
        
        if st.button("📊 Data Analysis Agent"):
            asyncio.run(process_message("Create a data analysis assistant"))
            st.rerun()
        
        if st.button("🔍 Code Review Agent"):
            asyncio.run(process_message("Build a code review agent"))
            st.rerun()
        
        st.divider()
        st.caption("Powered by Google Gemini")

if __name__ == "__main__":
    main()