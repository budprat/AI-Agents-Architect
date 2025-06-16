#!/usr/bin/env python3
"""
Minimal Master Architect Chat - Ultra-lightweight version
Completely bypasses heavy initialization for testing
"""

import streamlit as st
import asyncio
from typing import List, Dict, Any
import json
import os
import sys

# Add the parent directory to the path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from common.models import ChatMessage, MessageRole
from dataclasses import dataclass

@dataclass
class MinimalAgent:
    """Minimal agent implementation for testing"""
    name: str = "Master Architect v2.0 (Minimal)"
    
    async def process_message(self, message: str) -> str:
        """Process a message with predefined responses"""
        
        # Simple pattern matching for demonstration
        if "help" in message.lower():
            return """I'm the Master Architect (Minimal Mode). I can help you design agents!

Here's what I can do:
1. **Agent Design**: Describe your agent's purpose
2. **Capability Planning**: Define what your agent should do
3. **Tool Selection**: Choose appropriate tools
4. **Architecture Review**: Validate your design

Try asking: "Help me design a customer service agent" """

        elif "customer service" in message.lower():
            return """Let's design a Customer Service Agent! Here's my approach:

**1. Core Purpose**
- Handle customer inquiries efficiently
- Provide accurate information
- Escalate complex issues

**2. Key Capabilities**
- Natural language understanding
- Knowledge base search
- Ticket management
- Sentiment analysis

**3. Recommended Tools**
- Database query tool (for customer data)
- Knowledge base search
- Ticket system integration
- Email/chat interface

**4. Architecture**
```
User Query → NLU → Intent Classification → 
Action Selection → Tool Execution → Response Generation
```

Would you like me to elaborate on any of these components?"""

        elif "data analysis" in message.lower():
            return """I'll help you design a Data Analysis Agent!

**1. Core Purpose**
- Analyze datasets and provide insights
- Generate visualizations
- Perform statistical analysis

**2. Key Capabilities**
- Data loading and cleaning
- Statistical computations
- Chart generation
- Natural language insights

**3. Recommended Tools**
- File operations (CSV, Excel, JSON)
- Database connections
- Visualization libraries
- Statistical functions

**4. Workflow**
1. Data ingestion
2. Cleaning & validation
3. Analysis execution
4. Insight generation
5. Visualization creation

What specific data analysis tasks do you need?"""

        else:
            return f"""I understand you want to: "{message}"

As the Master Architect (Minimal Mode), I can help you design agents for various purposes. 

To get started, please tell me:
1. What is the main goal of your agent?
2. What kind of tasks should it handle?
3. What tools or capabilities does it need?

Try asking about specific agent types like:
- "Help me design a research assistant"
- "Create a code review agent"
- "Build a content generation agent" """

def initialize_session_state():
    """Initialize Streamlit session state"""
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "agent" not in st.session_state:
        st.session_state.agent = MinimalAgent()

async def process_user_message(user_input: str):
    """Process user message and generate response"""
    # Add user message
    user_msg = {"role": "user", "content": user_input}
    st.session_state.messages.append(user_msg)
    
    # Generate response
    response = await st.session_state.agent.process_message(user_input)
    
    # Add assistant message
    assistant_msg = {"role": "assistant", "content": response}
    st.session_state.messages.append(assistant_msg)
    
    return response

def main():
    st.set_page_config(
        page_title="Master Architect v2.0 (Minimal)",
        page_icon="🏗️",
        layout="wide"
    )
    
    st.title("🏗️ Master Architect v2.0 - Minimal Mode")
    st.caption("Ultra-lightweight agent design assistant for testing")
    
    # Info box
    with st.expander("ℹ️ About Minimal Mode"):
        st.markdown("""
        This is a minimal implementation of Master Architect that:
        - ✅ Runs with minimal memory (<100MB)
        - ✅ Provides basic agent design guidance
        - ✅ Demonstrates the interface without heavy ML models
        - ❌ Does not include advanced ML features
        - ❌ Does not generate actual code
        
        **Use this for testing the interface and basic interactions.**
        """)
    
    initialize_session_state()
    
    # Display chat history
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
    
    # Chat input
    if prompt := st.chat_input("Describe the agent you want to build..."):
        with st.chat_message("user"):
            st.markdown(prompt)
        
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                response = asyncio.run(process_user_message(prompt))
                st.markdown(response)
    
    # Sidebar
    with st.sidebar:
        st.header("🎯 Quick Start")
        
        if st.button("🤖 Customer Service Agent"):
            asyncio.run(process_user_message("Help me design a customer service agent"))
            st.rerun()
        
        if st.button("📊 Data Analysis Agent"):
            asyncio.run(process_user_message("Help me design a data analysis agent"))
            st.rerun()
        
        if st.button("🔍 Research Assistant"):
            asyncio.run(process_user_message("Help me design a research assistant"))
            st.rerun()
        
        st.divider()
        
        st.header("📝 Agent Design Tips")
        st.markdown("""
        **1. Define Clear Goals**
        - What problem does your agent solve?
        - Who are the users?
        
        **2. List Key Capabilities**
        - Core functions needed
        - Tools and integrations
        
        **3. Design the Workflow**
        - Input processing
        - Decision logic
        - Output generation
        
        **4. Consider Edge Cases**
        - Error handling
        - Fallback options
        """)
        
        st.divider()
        st.caption("Minimal Mode - No ML models loaded")

if __name__ == "__main__":
    main()