#!/usr/bin/env python3
"""
Streamlit Chat Interface for Testing Master Architect V2.0

A user-friendly web interface to interact with Master Architect
through the complete 8-step agent design workflow.

Usage: streamlit run test_master_architect_chat.py
"""

import streamlit as st
import asyncio
from datetime import datetime
import sys
import os
sys.path.insert(0, os.path.abspath('.'))

from agents.master_architect.architect_core import MasterArchitectAgent
from agents.master_architect.models import WorkflowStep

# Configure page
st.set_page_config(
    page_title="Master Architect V2.0 Chat",
    page_icon="🏗️",
    layout="wide",
    initial_sidebar_state="expanded"
)

class MasterArchitectChat:
    """Streamlit chat interface for Master Architect."""
    
    def __init__(self):
        self.initialize_session_state()
    
    def initialize_session_state(self):
        """Initialize session state variables."""
        if "architect" not in st.session_state:
            st.session_state.architect = MasterArchitectAgent()
        if "session_id" not in st.session_state:
            st.session_state.session_id = f"chat_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        if "messages" not in st.session_state:
            st.session_state.messages = []
        if "current_step" not in st.session_state:
            st.session_state.current_step = None
        if "design_complete" not in st.session_state:
            st.session_state.design_complete = False
    
    async def process_message(self, user_input: str):
        """Process user message through Master Architect."""
        # Add user message to chat
        st.session_state.messages.append({
            "role": "user",
            "content": user_input,
            "timestamp": datetime.now()
        })
        
        # Get architect response
        response = await st.session_state.architect.process_request(
            user_input,
            st.session_state.session_id
        )
        
        # Add assistant response
        st.session_state.messages.append({
            "role": "assistant",
            "content": response.message,
            "timestamp": datetime.now(),
            "step": response.workflow_step
        })
        
        # Update current step
        if response.workflow_step:
            st.session_state.current_step = response.workflow_step
            if response.workflow_step == "deployment" and "generate" in response.message.lower():
                st.session_state.design_complete = True
        
        return response
    
    def render_sidebar(self):
        """Render sidebar with workflow status and controls."""
        with st.sidebar:
            st.header("🏗️ Master Architect V2.0")
            
            # Workflow Progress
            st.subheader("Workflow Progress")
            
            steps = [
                ("project_initiation", "🚀 Project Initiation"),
                ("domain_knowledge", "📚 Domain Knowledge"),
                ("pipeline_design", "🔧 Pipeline Design"),
                ("ethical_safety", "⚖️ Ethical & Safety"),
                ("module_selection", "📦 Module Selection"),
                ("output_format", "📝 Output Format"),
                ("simulation", "🧪 Simulation"),
                ("deployment", "🚢 Deployment")
            ]
            
            current_step_name = st.session_state.current_step
            current_index = -1
            
            for i, (step_id, step_name) in enumerate(steps):
                if step_id == current_step_name:
                    current_index = i
                    st.write(f"**→ {step_name}**")
                elif current_index >= 0 and i < current_index:
                    st.write(f"✅ {step_name}")
                else:
                    st.write(f"⏳ {step_name}")
            
            # Session Info
            st.subheader("Session Info")
            st.info(f"Session ID: {st.session_state.session_id[:12]}...")
            
            # Commands
            st.subheader("Commands")
            
            col1, col2 = st.columns(2)
            with col1:
                if st.button("📊 Status"):
                    asyncio.run(self.process_message("status"))
                    st.rerun()
            
            with col2:
                if st.button("📋 Review"):
                    asyncio.run(self.process_message("review"))
                    st.rerun()
            
            if st.session_state.design_complete:
                if st.button("🎯 Generate Agent", type="primary"):
                    asyncio.run(self.process_message("generate"))
                    st.rerun()
            
            if st.button("🔄 Start New Design"):
                st.session_state.clear()
                st.rerun()
            
            # Quick Examples
            st.subheader("Quick Examples")
            
            examples = {
                "Customer Service Bot": "I want a customer service agent for tech support, targeting enterprise users, with ethical guardrails",
                "Data Analyst": "I need a data analysis agent for financial reporting, targeting business analysts, with accuracy checks",
                "Creative Writer": "Build a creative writing assistant for story generation, targeting authors, with content filters"
            }
            
            for name, prompt in examples.items():
                if st.button(f"📝 {name}"):
                    if not st.session_state.messages:  # Only if at start
                        asyncio.run(self.process_message(prompt))
                        st.rerun()
    
    def render_chat(self):
        """Render main chat interface."""
        st.title("💬 Chat with Master Architect")
        
        # Initialize conversation if needed
        if not st.session_state.messages:
            # Get initial prompt
            asyncio.run(self.process_message(""))
        
        # Display messages
        for message in st.session_state.messages:
            with st.chat_message(message["role"]):
                st.write(message["content"])
                
                # Show timestamp and step info
                timestamp = message["timestamp"].strftime("%H:%M:%S")
                step_info = f" | Step: {message.get('step', 'N/A')}" if message.get("step") else ""
                st.caption(f"{timestamp}{step_info}")
        
        # Chat input
        if prompt := st.chat_input("Type your response...", disabled=st.session_state.design_complete):
            asyncio.run(self.process_message(prompt))
            st.rerun()
    
    def render_design_summary(self):
        """Render design summary when complete."""
        if st.session_state.design_complete:
            with st.expander("🎉 Design Complete!", expanded=True):
                st.success("Your agent design is ready! Click 'Generate Agent' in the sidebar to create the code.")
                
                # Show final review
                for msg in reversed(st.session_state.messages):
                    if msg["role"] == "assistant" and "AGENT DESIGN REVIEW" in msg["content"]:
                        st.code(msg["content"])
                        break
    
    def run(self):
        """Main application entry point."""
        self.render_sidebar()
        
        # Main content area
        col1, col2 = st.columns([3, 1])
        
        with col1:
            self.render_chat()
            self.render_design_summary()
        
        with col2:
            # Tips and Help
            st.subheader("💡 Tips")
            
            with st.expander("How to Use", expanded=True):
                st.write("""
                1. **Start**: Answer the initial questions about your agent
                2. **Follow Steps**: Respond to each phase's prompts
                3. **Commands**: Use Status/Review buttons anytime
                4. **Complete**: Generate code when design is done
                
                **Example Responses:**
                - Domain: "customer service, data analysis, creative writing"
                - Tone: "professional, empathetic, neutral, encouraging"
                - Modules: Enter numbers like "1,3,5" to select
                """)
            
            # Current modules available
            with st.expander("Available Modules"):
                modules = st.session_state.architect.module_registry.list_all_modules()
                for i, module in enumerate(modules[:10], 1):
                    st.write(f"{i}. **{module.name}**")
                    st.caption(module.description)
                st.write(f"... and {len(modules)-10} more")

def main():
    """Run the Streamlit app."""
    app = MasterArchitectChat()
    app.run()

if __name__ == "__main__":
    main()