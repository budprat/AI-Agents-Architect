#!/usr/bin/env python3
"""
Basic Streamlit Test - No imports from the project
"""

import streamlit as st

st.set_page_config(page_title="Basic Test", page_icon="🧪")

st.title("Basic Streamlit Test")
st.write("This is a basic test to verify Streamlit is working.")

# Simple counter
if "counter" not in st.session_state:
    st.session_state.counter = 0

col1, col2 = st.columns(2)
with col1:
    if st.button("Increment"):
        st.session_state.counter += 1
with col2:
    if st.button("Reset"):
        st.session_state.counter = 0

st.metric("Counter Value", st.session_state.counter)

# Simple chat
st.header("Simple Echo Chat")
if prompt := st.chat_input("Type something..."):
    st.chat_message("user").write(prompt)
    st.chat_message("assistant").write(f"You said: {prompt}")

st.success("✅ Streamlit is working correctly!")