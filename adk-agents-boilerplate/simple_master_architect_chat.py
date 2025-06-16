#!/usr/bin/env python3
"""
Simple Streamlit Chat Interface for Master Architect V2.0
"""

import streamlit as st
import sys
import os
sys.path.insert(0, os.path.abspath('.'))

from agents.master_architect.architect_core import MasterArchitectAgent

st.set_page_config(page_title="Master Architect Chat", page_icon="🏗️")

# Initialize Master Architect
if "architect" not in st.session_state:
    st.session_state.architect = MasterArchitectAgent()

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
    
    # Get Master Architect response
    with st.chat_message("assistant"):
        with st.spinner("Master Architect is thinking..."):
            try:
                response = st.session_state.architect.process(prompt)
                st.markdown(response)
                st.session_state.messages.append({"role": "assistant", "content": response})
            except Exception as e:
                st.error(f"Error: {str(e)}")