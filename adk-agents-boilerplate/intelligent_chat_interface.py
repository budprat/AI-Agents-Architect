#!/usr/bin/env python3
"""
Intelligent Chat Interface for Master Architect V2.0
8-step conversational workflow with first principles thinking
"""

import asyncio
import json
import streamlit as st
from datetime import datetime
from typing import Dict, List, Optional
import sys
from pathlib import Path

# Add project root to path
sys.path.append(str(Path(__file__).parent))

from conversational_requirement_analyzer import ConversationalRequirementAnalyzer, ConversationStage

# Configure Streamlit
st.set_page_config(
    page_title="Master Architect V2.0 - Intelligent Chat",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .chat-container {
        max-height: 600px;
        overflow-y: auto;
        border: 1px solid #e6e6e6;
        border-radius: 10px;
        padding: 20px;
        background: #f8f9fa;
    }
    
    .user-message {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 12px 16px;
        border-radius: 18px;
        margin: 10px 0;
        margin-left: 20%;
        text-align: right;
        box-shadow: 0 2px 10px rgba(102, 126, 234, 0.3);
    }
    
    .agent-message {
        background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%);
        color: #2c3e50;
        padding: 12px 16px;
        border-radius: 18px;
        margin: 10px 0;
        margin-right: 20%;
        border: 1px solid #dee2e6;
        box-shadow: 0 2px 10px rgba(0, 0, 0, 0.05);
    }
    
    .stage-indicator {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 8px 16px;
        border-radius: 20px;
        text-align: center;
        margin: 10px 0;
        font-weight: 600;
    }
    
    .progress-container {
        background: #e9ecef;
        border-radius: 10px;
        padding: 4px;
        margin: 15px 0;
    }
    
    .progress-bar {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        border-radius: 6px;
        height: 12px;
        transition: width 0.3s ease;
    }
    
    .requirement-card {
        background: white;
        border-radius: 10px;
        padding: 15px;
        margin: 10px 0;
        border-left: 4px solid #667eea;
        box-shadow: 0 2px 10px rgba(0, 0, 0, 0.08);
    }
    
    .agent-recommendation {
        background: linear-gradient(135deg, #d4edda 0%, #c3e6cb 100%);
        border: 1px solid #b8dacc;
        border-radius: 10px;
        padding: 20px;
        margin: 15px 0;
        border-left: 4px solid #28a745;
    }
    
    .recommendation-header {
        font-size: 1.2rem;
        font-weight: 600;
        color: #155724;
        margin-bottom: 10px;
    }
    
    .confidence-score {
        background: #28a745;
        color: white;
        padding: 4px 12px;
        border-radius: 15px;
        font-size: 0.9rem;
        font-weight: 600;
    }
</style>
""", unsafe_allow_html=True)

def initialize_session_state():
    """Initialize session state variables"""
    if 'analyzer' not in st.session_state:
        st.session_state.analyzer = ConversationalRequirementAnalyzer()
    
    if 'conversation_started' not in st.session_state:
        st.session_state.conversation_started = False
    
    if 'chat_history' not in st.session_state:
        st.session_state.chat_history = []
    
    if 'current_stage' not in st.session_state:
        st.session_state.current_stage = None
    
    if 'conversation_complete' not in st.session_state:
        st.session_state.conversation_complete = False
    
    if 'recommendations' not in st.session_state:
        st.session_state.recommendations = None

def display_chat_message(message: str, is_user: bool = False, stage_info: Dict = None):
    """Display a chat message with styling"""
    if is_user:
        st.markdown(f'<div class="user-message">{message}</div>', unsafe_allow_html=True)
    else:
        if stage_info:
            st.markdown(f'''
            <div class="stage-indicator">
                Stage {stage_info['stage_number']}/8: {stage_info['stage_title']}
            </div>
            ''', unsafe_allow_html=True)
        
        st.markdown(f'<div class="agent-message">{message}</div>', unsafe_allow_html=True)

def display_progress_bar(progress: float):
    """Display progress bar"""
    st.markdown(f'''
    <div class="progress-container">
        <div class="progress-bar" style="width: {progress}%"></div>
    </div>
    <p style="text-align: center; margin-top: 5px; color: #666;">
        Progress: {progress:.1f}%
    </p>
    ''', unsafe_allow_html=True)

def display_agent_recommendation(recommendations: Dict):
    """Display agent recommendations"""
    st.markdown('<div class="agent-recommendation">', unsafe_allow_html=True)
    
    primary = recommendations["primary_agent"]
    
    st.markdown(f'''
    <div class="recommendation-header">
        🎯 Recommended Agent: {primary["name"]}
        <span class="confidence-score">{primary["confidence"]:.1%} Confidence</span>
    </div>
    ''', unsafe_allow_html=True)
    
    st.markdown(f"**Why this agent?** Matches your requirements for: {', '.join(primary['reasons'])}")
    
    if recommendations["alternative_agents"]:
        st.markdown("**Alternative options:**")
        for alt in recommendations["alternative_agents"]:
            st.markdown(f"• {alt['name']} ({alt['confidence']:.1%} confidence)")
    
    st.markdown("</div>", unsafe_allow_html=True)
    
    # Analysis summary
    if "analysis_summary" in recommendations:
        st.markdown("### 📊 Analysis Summary")
        st.markdown(recommendations["analysis_summary"])

def display_collected_requirements():
    """Display collected requirements in sidebar"""
    with st.sidebar:
        st.header("📋 Collected Requirements")
        
        if hasattr(st.session_state.analyzer, 'conversation_state') and st.session_state.analyzer.conversation_state:
            data = st.session_state.analyzer.conversation_state.collected_data
            
            if data.get("initial_problem"):
                st.markdown("**Initial Problem:**")
                st.markdown(f"_{data['initial_problem']}_")
            
            if data.get("goals"):
                st.markdown("**Goals:**")
                for goal in data["goals"]:
                    st.markdown(f"• {goal}")
            
            if data.get("constraints"):
                st.markdown("**Constraints:**")
                for constraint in data["constraints"]:
                    st.markdown(f"• {constraint}")
            
            if data.get("success_criteria"):
                st.markdown("**Success Criteria:**")
                for criterion in data["success_criteria"]:
                    st.markdown(f"• {criterion}")
            
            # Progress indicator
            if st.session_state.current_stage:
                progress = (st.session_state.current_stage.get('stage_number', 1) - 1) / 8 * 100
                st.markdown("**Progress:**")
                st.progress(progress / 100)

def handle_user_input(user_input: str):
    """Handle user input and get agent response"""
    if not st.session_state.conversation_started:
        # Start conversation
        response = st.session_state.analyzer.start_conversation(user_input)
        st.session_state.conversation_started = True
    else:
        # Process user input
        response = st.session_state.analyzer.process_user_input(user_input)
    
    # Add to chat history
    st.session_state.chat_history.append({
        "message": user_input,
        "is_user": True,
        "timestamp": datetime.now()
    })
    
    # Handle response
    if response.get("conversation_complete"):
        st.session_state.conversation_complete = True
        st.session_state.recommendations = response.get("recommendations")
        
        # Add completion message
        completion_message = "Great! I've analyzed all your requirements. Here are my recommendations:"
        st.session_state.chat_history.append({
            "message": completion_message,
            "is_user": False,
            "timestamp": datetime.now(),
            "stage_info": {
                "stage_number": 8,
                "stage_title": "Agent Recommendations",
                "progress": 100
            }
        })
    else:
        # Add agent response
        st.session_state.chat_history.append({
            "message": response["question"],
            "is_user": False,
            "timestamp": datetime.now(),
            "stage_info": {
                "stage_number": response["stage_number"],
                "stage_title": response["stage_title"],
                "progress": response["progress"]
            }
        })
        
        st.session_state.current_stage = response

def main():
    """Main chat interface"""
    initialize_session_state()
    
    # Header
    st.markdown("""
    <div style="background: linear-gradient(90deg, #667eea 0%, #764ba2 100%); 
                padding: 30px; border-radius: 15px; color: white; text-align: center; margin-bottom: 30px;">
        <h1>🧠 Intelligent Agent Consultant</h1>
        <p>8-step conversational workflow to find your perfect AI agent</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Sidebar with requirements
    display_collected_requirements()
    
    # Main chat area
    col1, col2 = st.columns([3, 1])
    
    with col1:
        st.subheader("💬 Conversation")
        
        # Chat container
        chat_container = st.container()
        
        with chat_container:
            if not st.session_state.chat_history:
                # Welcome message
                welcome_msg = """Hello! I'm your intelligent agent consultant. I'll help you find the perfect AI agent for your needs using our comprehensive 8-step analysis process.

I'll ask you thoughtful questions to understand:
1. Your problem and challenges
2. The context and environment  
3. Your goals and priorities
4. Constraints and limitations
5. Success criteria
6. First principles analysis
7. Agent recommendations

To get started, please describe what you'd like to accomplish or what challenge you're facing."""
                
                display_chat_message(welcome_msg, is_user=False, stage_info={
                    "stage_number": 1,
                    "stage_title": "Welcome & Initial Understanding"
                })
            else:
                # Display chat history
                for chat in st.session_state.chat_history:
                    display_chat_message(
                        chat["message"], 
                        chat["is_user"], 
                        chat.get("stage_info")
                    )
        
        # Display recommendations if conversation is complete
        if st.session_state.conversation_complete and st.session_state.recommendations:
            st.markdown("---")
            display_agent_recommendation(st.session_state.recommendations)
            
            # Action buttons
            st.markdown("### 🚀 Next Steps")
            col_create, col_learn, col_restart = st.columns(3)
            
            with col_create:
                if st.button("✨ Create This Agent", type="primary"):
                    st.success("🎉 Agent creation initiated! Check the main dashboard for your new agent.")
            
            with col_learn:
                if st.button("📚 Learn More"):
                    st.info("📖 Opening agent documentation and capabilities guide...")
            
            with col_restart:
                if st.button("🔄 Start New Analysis"):
                    # Reset conversation
                    for key in ['analyzer', 'conversation_started', 'chat_history', 
                               'current_stage', 'conversation_complete', 'recommendations']:
                        if key in st.session_state:
                            del st.session_state[key]
                    st.rerun()
        
        # Input area (only show if conversation not complete)
        if not st.session_state.conversation_complete:
            st.markdown("---")
            
            # Progress bar
            if st.session_state.current_stage:
                display_progress_bar(st.session_state.current_stage.get("progress", 0))
            
            # Input form
            with st.form("user_input_form", clear_on_submit=True):
                user_input = st.text_area(
                    "Your response:",
                    placeholder="Type your response here...",
                    height=100,
                    key="user_input"
                )
                
                col_submit, col_skip = st.columns([3, 1])
                
                with col_submit:
                    submit_button = st.form_submit_button("Send Message", type="primary")
                
                with col_skip:
                    skip_button = st.form_submit_button("Skip Question")
                
                if submit_button and user_input.strip():
                    handle_user_input(user_input.strip())
                    st.rerun()
                
                if skip_button:
                    handle_user_input("I'd prefer to skip this question.")
                    st.rerun()
    
    with col2:
        st.subheader("ℹ️ About This Process")
        
        st.markdown("""
        **8-Step Analysis:**
        
        1. **Initial Understanding** - What's the challenge?
        2. **Problem Discovery** - Root cause analysis
        3. **Context Gathering** - Environment & resources
        4. **Goal Clarification** - Desired outcomes
        5. **Constraints** - Limitations & requirements
        6. **Success Criteria** - How to measure success
        7. **First Principles** - Core problem breakdown
        8. **Agent Mapping** - Perfect agent selection
        """)
        
        st.markdown("""
        **Why This Approach?**
        
        • **Thorough Understanding** - No assumptions
        • **First Principles Thinking** - Get to the core
        • **Perfect Matching** - 24 specialized agents
        • **High Success Rate** - Validated methodology
        """)
        
        # Quick stats
        if st.session_state.conversation_started and hasattr(st.session_state.analyzer, 'conversation_state'):
            state = st.session_state.analyzer.conversation_state
            if state:
                st.markdown("**Session Stats:**")
                st.metric("Responses Collected", len(state.user_responses))
                st.metric("Current Stage", f"{state.stage.value}/8")
                if state.collected_data.get("goals"):
                    st.metric("Goals Identified", len(state.collected_data["goals"]))

# Additional helper functions for Streamlit integration
def export_conversation():
    """Export conversation to JSON"""
    if hasattr(st.session_state.analyzer, 'conversation_history'):
        conversation_data = {
            "session_id": datetime.now().isoformat(),
            "conversation_history": st.session_state.analyzer.conversation_history,
            "recommendations": st.session_state.recommendations,
            "collected_data": st.session_state.analyzer.conversation_state.collected_data if st.session_state.analyzer.conversation_state else {}
        }
        
        return json.dumps(conversation_data, indent=2)
    return "{}"

if __name__ == "__main__":
    main()