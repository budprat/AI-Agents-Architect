#!/usr/bin/env python3
"""
Minimal Streamlit Chat Test for Master Architect
"""

import streamlit as st
import sys
import os
sys.path.insert(0, os.path.abspath('.'))

# Configure page
st.set_page_config(
    page_title="Master Architect Test",
    page_icon="🏗️",
    layout="wide"
)

st.title("Master Architect V2.0 - Minimal Test")

# Test imports step by step
with st.expander("Import Test Results", expanded=True):
    
    # Test 1: Basic imports
    try:
        import agents
        st.success("✅ Step 1: agents module imported")
    except Exception as e:
        st.error(f"❌ Step 1: Error importing agents: {e}")
        st.stop()
    
    # Test 2: Master Architect module
    try:
        import agents.master_architect
        st.success("✅ Step 2: agents.master_architect module imported")
    except Exception as e:
        st.error(f"❌ Step 2: Error importing agents.master_architect: {e}")
        st.stop()
    
    # Test 3: Models
    try:
        from agents.master_architect.models import WorkflowStep
        st.success("✅ Step 3: WorkflowStep imported")
    except Exception as e:
        st.error(f"❌ Step 3: Error importing WorkflowStep: {e}")
        st.stop()
    
    # Test 4: MasterArchitectAgent
    try:
        from agents.master_architect.architect_core import MasterArchitectAgent
        st.success("✅ Step 4: MasterArchitectAgent imported successfully!")
    except Exception as e:
        st.error(f"❌ Step 4: Error importing MasterArchitectAgent: {e}")
        import traceback
        st.code(traceback.format_exc())
        st.stop()

# If we get here, imports are successful
st.success("🎉 All imports successful! Master Architect is ready.")

# Initialize session state
if "architect" not in st.session_state:
    with st.spinner("Initializing Master Architect..."):
        try:
            st.session_state.architect = MasterArchitectAgent()
            st.success("✅ Master Architect initialized!")
        except Exception as e:
            st.error(f"❌ Error initializing Master Architect: {e}")
            st.stop()

# Simple chat interface
st.header("Chat with Master Architect")

if "messages" not in st.session_state:
    st.session_state.messages = []

# Display chat history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Chat input
if prompt := st.chat_input("Describe the agent you want to create..."):
    # Add user message
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)
    
    # Get response
    with st.chat_message("assistant"):
        with st.spinner("Master Architect is thinking..."):
            try:
                # For now, just echo back
                response = f"I received your request: '{prompt}'\n\nMaster Architect is ready to help you design an agent!"
                st.markdown(response)
                st.session_state.messages.append({"role": "assistant", "content": response})
            except Exception as e:
                st.error(f"Error: {e}")