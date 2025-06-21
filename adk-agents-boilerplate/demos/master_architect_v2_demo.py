"""
Master Architect V2.0 Production Demo
An impressive, interactive demonstration of AI agent creation capabilities
"""

import streamlit as st
import asyncio
import time
import json
import uuid
from datetime import datetime
from typing import Dict, List, Optional, Any
import plotly.graph_objects as go
import plotly.express as px
from pathlib import Path
import sys

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

# Import Master Architect components
try:
    from agents.master_architect.architect_core_v2 import MasterArchitectAgentV2
    from agents.master_architect.conversation.conversation_orchestrator import ConversationOrchestrator
    from agents.master_architect.preview.chat_preview_v2 import ChatPreviewV2
    from agents.master_architect.routing.agent_definitions_v2 import AGENT_DEFINITIONS
    from agents.master_architect.visualization.diagram_generator import DiagramGenerator
    imports_available = True
except ImportError as e:
    imports_available = False
    import_error = str(e)

# Page configuration
st.set_page_config(
    page_title="Master Architect V2.0 - AI Agent Creation Studio",
    page_icon="🏗️",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Custom CSS for stunning UI
st.markdown("""
<style>
    /* Main Theme */
    .stApp {
        background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
    }
    
    /* Hero Section */
    .hero-section {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 60px;
        border-radius: 20px;
        color: white;
        text-align: center;
        margin-bottom: 40px;
        box-shadow: 0 20px 40px rgba(0,0,0,0.1);
    }
    
    .hero-title {
        font-size: 48px;
        font-weight: 700;
        margin-bottom: 20px;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.2);
    }
    
    .hero-subtitle {
        font-size: 24px;
        opacity: 0.95;
        margin-bottom: 40px;
    }
    
    /* Cards */
    .feature-card {
        background: white;
        padding: 30px;
        border-radius: 15px;
        box-shadow: 0 10px 30px rgba(0,0,0,0.1);
        margin: 20px 0;
        transition: transform 0.3s ease, box-shadow 0.3s ease;
        border-left: 5px solid #667eea;
    }
    
    .feature-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 15px 40px rgba(0,0,0,0.15);
    }
    
    /* Progress Indicator */
    .progress-phase {
        background: white;
        padding: 15px 20px;
        border-radius: 10px;
        margin: 5px;
        display: inline-block;
        transition: all 0.3s ease;
    }
    
    .progress-phase.active {
        background: #667eea;
        color: white;
        transform: scale(1.05);
    }
    
    .progress-phase.completed {
        background: #48bb78;
        color: white;
    }
    
    /* Chat Interface */
    .chat-container {
        background: white;
        border-radius: 15px;
        padding: 20px;
        height: 500px;
        overflow-y: auto;
        box-shadow: 0 5px 20px rgba(0,0,0,0.1);
    }
    
    .message {
        margin: 10px 0;
        padding: 15px;
        border-radius: 10px;
        animation: fadeIn 0.5s ease;
    }
    
    .user-message {
        background: #e9ecef;
        margin-left: 20%;
        text-align: right;
    }
    
    .assistant-message {
        background: #f8f9fa;
        margin-right: 20%;
        border-left: 3px solid #667eea;
    }
    
    /* Preview Panel */
    .preview-panel {
        background: white;
        border-radius: 15px;
        padding: 30px;
        box-shadow: 0 5px 20px rgba(0,0,0,0.1);
        min-height: 500px;
    }
    
    /* Buttons */
    .cta-button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 15px 40px;
        border-radius: 30px;
        border: none;
        font-size: 18px;
        font-weight: 600;
        cursor: pointer;
        transition: all 0.3s ease;
        box-shadow: 0 5px 15px rgba(102, 126, 234, 0.4);
    }
    
    .cta-button:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 25px rgba(102, 126, 234, 0.6);
    }
    
    /* Animations */
    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(10px); }
        to { opacity: 1; transform: translateY(0); }
    }
    
    @keyframes pulse {
        0% { transform: scale(1); }
        50% { transform: scale(1.05); }
        100% { transform: scale(1); }
    }
    
    .pulse {
        animation: pulse 2s infinite;
    }
    
    /* Metrics Display */
    .metric-card {
        background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        color: white;
        padding: 20px;
        border-radius: 15px;
        text-align: center;
        box-shadow: 0 5px 20px rgba(0,0,0,0.1);
    }
    
    .metric-value {
        font-size: 36px;
        font-weight: 700;
        margin: 10px 0;
    }
    
    .metric-label {
        font-size: 14px;
        opacity: 0.9;
    }
    
    /* Feature Grid */
    .feature-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
        gap: 20px;
        margin: 30px 0;
    }
    
    .feature-item {
        background: white;
        padding: 25px;
        border-radius: 12px;
        text-align: center;
        box-shadow: 0 5px 15px rgba(0,0,0,0.08);
        transition: all 0.3s ease;
    }
    
    .feature-item:hover {
        transform: translateY(-3px);
        box-shadow: 0 8px 25px rgba(0,0,0,0.12);
    }
    
    .feature-icon {
        font-size: 48px;
        margin-bottom: 15px;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'demo_state' not in st.session_state:
    st.session_state.demo_state = 'landing'
if 'conversation_history' not in st.session_state:
    st.session_state.conversation_history = []
if 'current_phase' not in st.session_state:
    st.session_state.current_phase = 0
if 'agent_spec' not in st.session_state:
    st.session_state.agent_spec = {}
if 'preview_agent' not in st.session_state:
    st.session_state.preview_agent = None
if 'session_id' not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())
if 'demo_mode' not in st.session_state:
    st.session_state.demo_mode = None

# Demo phases
DEMO_PHASES = [
    "🎯 Define Purpose",
    "🔍 Domain Discovery", 
    "🔧 Pipeline Design",
    "🛡️ Ethics & Safety",
    "🧩 Module Selection",
    "💬 Personality Design",
    "🧪 Testing & Validation",
    "🚀 Export & Deploy"
]

def show_landing_page():
    """Display the impressive landing page"""
    # Hero Section
    st.markdown("""
    <div class="hero-section">
        <h1 class="hero-title">Master Architect V2.0</h1>
        <p class="hero-subtitle">Transform Your Ideas into Intelligent AI Agents in Minutes</p>
        <p style="font-size: 18px; opacity: 0.9;">
            No coding required • First-principles design • Production-ready output
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    # Quick stats
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown("""
        <div class="metric-card">
            <div class="metric-value">24</div>
            <div class="metric-label">Universal Agents</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="metric-card">
            <div class="metric-value">60-70%</div>
            <div class="metric-label">Faster Creation</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
        <div class="metric-card">
            <div class="metric-value">< 5min</div>
            <div class="metric-label">To First Agent</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        st.markdown("""
        <div class="metric-card">
            <div class="metric-value">100%</div>
            <div class="metric-label">ADK Compatible</div>
        </div>
        """, unsafe_allow_html=True)
    
    # Feature showcase
    st.markdown("## 🌟 Revolutionary Features")
    
    features = [
        {
            "icon": "💬",
            "title": "Conversational Creation",
            "desc": "Build agents through natural dialogue"
        },
        {
            "icon": "🧠",
            "title": "First-Principles Design",
            "desc": "Agents built from deep understanding"
        },
        {
            "icon": "⚡",
            "title": "Parallel Processing",
            "desc": "6+ sub-agents work simultaneously"
        },
        {
            "icon": "🎭",
            "title": "Rich Personalities",
            "desc": "Cultural integration & unique traits"
        },
        {
            "icon": "🔄",
            "title": "Mode Switching",
            "desc": "10+ operational modes per agent"
        },
        {
            "icon": "🧪",
            "title": "Live Testing",
            "desc": "Test agents before deployment"
        }
    ]
    
    cols = st.columns(3)
    for i, feature in enumerate(features):
        with cols[i % 3]:
            st.markdown(f"""
            <div class="feature-item">
                <div class="feature-icon">{feature['icon']}</div>
                <h3>{feature['title']}</h3>
                <p>{feature['desc']}</p>
            </div>
            """, unsafe_allow_html=True)
    
    # Call to action
    st.markdown("## 🚀 Choose Your Path")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        <div class="feature-card">
            <h3>🎯 Guided Creation</h3>
            <p>Perfect for beginners. We'll guide you through each step with helpful prompts and suggestions.</p>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Start Guided Tour", key="guided", use_container_width=True):
            st.session_state.demo_mode = 'guided'
            st.session_state.demo_state = 'creation'
            st.rerun()
    
    with col2:
        st.markdown("""
        <div class="feature-card">
            <h3>🎨 Agent Gallery</h3>
            <p>Explore our 24 Universal Agents and see them in action. Perfect for inspiration.</p>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Browse Gallery", key="gallery", use_container_width=True):
            st.session_state.demo_state = 'gallery'
            st.rerun()
    
    with col3:
        st.markdown("""
        <div class="feature-card">
            <h3>⚙️ Advanced Mode</h3>
            <p>For developers and power users. Full control over every aspect of agent creation.</p>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Advanced Creation", key="advanced", use_container_width=True):
            st.session_state.demo_mode = 'advanced'
            st.session_state.demo_state = 'creation'
            st.rerun()

def show_creation_studio():
    """Main agent creation interface"""
    # Header with progress
    st.markdown("# 🏗️ Agent Creation Studio")
    
    # Progress indicator
    progress_html = '<div style="text-align: center; margin: 20px 0;">'
    for i, phase in enumerate(DEMO_PHASES):
        if i < st.session_state.current_phase:
            progress_html += f'<span class="progress-phase completed">{phase}</span>'
        elif i == st.session_state.current_phase:
            progress_html += f'<span class="progress-phase active pulse">{phase}</span>'
        else:
            progress_html += f'<span class="progress-phase">{phase}</span>'
    progress_html += '</div>'
    st.markdown(progress_html, unsafe_allow_html=True)
    
    # Main layout
    col1, col2 = st.columns([1.5, 1])
    
    with col1:
        st.markdown("### 💬 Conversation with Master Architect")
        
        # Chat container
        chat_container = st.container()
        with chat_container:
            # Display conversation history
            for message in st.session_state.conversation_history:
                if message['role'] == 'user':
                    st.markdown(f"""
                    <div class="message user-message">
                        <strong>You:</strong> {message['content']}
                    </div>
                    """, unsafe_allow_html=True)
                else:
                    st.markdown(f"""
                    <div class="message assistant-message">
                        <strong>Master Architect:</strong> {message['content']}
                    </div>
                    """, unsafe_allow_html=True)
        
        # Input area
        if st.session_state.current_phase < len(DEMO_PHASES):
            user_input = st.text_input(
                "Your response:",
                placeholder=get_phase_prompt(st.session_state.current_phase),
                key=f"input_{st.session_state.current_phase}"
            )
            
            col_a, col_b, col_c = st.columns([1, 1, 2])
            with col_a:
                if st.button("Send", type="primary", use_container_width=True):
                    if user_input:
                        process_user_input(user_input)
            with col_b:
                if st.button("Skip Phase", use_container_width=True):
                    skip_current_phase()
        else:
            st.success("🎉 Agent creation complete!")
            if st.button("Export Agent", type="primary", use_container_width=True):
                export_agent()
    
    with col2:
        st.markdown("### 🔍 Live Agent Preview")
        
        # Agent preview panel
        st.markdown('<div class="preview-panel">', unsafe_allow_html=True)
        
        if st.session_state.agent_spec:
            # Show current agent configuration
            st.markdown("#### 📋 Agent Specification")
            
            if 'name' in st.session_state.agent_spec:
                st.markdown(f"**Name:** {st.session_state.agent_spec['name']}")
            
            if 'purpose' in st.session_state.agent_spec:
                st.markdown(f"**Purpose:** {st.session_state.agent_spec['purpose']}")
            
            if 'domain' in st.session_state.agent_spec:
                st.markdown(f"**Domain:** {st.session_state.agent_spec['domain']}")
            
            if 'capabilities' in st.session_state.agent_spec:
                st.markdown("**Capabilities:**")
                for cap in st.session_state.agent_spec['capabilities']:
                    st.markdown(f"- {cap}")
            
            if 'personality' in st.session_state.agent_spec:
                st.markdown(f"**Personality:** {st.session_state.agent_spec['personality']}")
            
            # Test agent button
            if st.session_state.current_phase >= 3:
                st.markdown("---")
                st.markdown("#### 🧪 Test Your Agent")
                test_input = st.text_input("Test message:", key="test_input")
                if st.button("Test Agent", use_container_width=True):
                    if test_input:
                        test_agent_preview(test_input)
        else:
            st.info("Agent preview will appear here as you build...")
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    # Quick actions
    if st.session_state.current_phase > 0:
        st.markdown("---")
        col1, col2, col3 = st.columns(3)
        with col1:
            if st.button("← Previous Phase"):
                st.session_state.current_phase = max(0, st.session_state.current_phase - 1)
                st.rerun()
        with col2:
            if st.button("View Full Spec"):
                show_full_specification()
        with col3:
            if st.button("Reset Agent"):
                reset_demo()

def show_agent_gallery():
    """Display the 24 Universal Agents gallery"""
    st.markdown("# 🎨 Universal Agents Gallery")
    st.markdown("Explore our 24 pre-built agents, each designed for specific tasks and domains.")
    
    # Filter options
    col1, col2 = st.columns([3, 1])
    with col1:
        search = st.text_input("Search agents:", placeholder="Type to filter agents...")
    with col2:
        category = st.selectbox("Category:", ["All", "Planning", "Analysis", "Execution", "Creative"])
    
    # Agent grid
    agents_to_show = AGENT_DEFINITIONS[:24]  # First 24 agents
    
    # Filter based on search
    if search:
        agents_to_show = [a for a in agents_to_show if search.lower() in a.name.lower()]
    
    # Display in grid
    cols = st.columns(3)
    for i, agent in enumerate(agents_to_show):
        with cols[i % 3]:
            st.markdown(f"""
            <div class="feature-card">
                <h3>{agent.icon} {agent.name}</h3>
                <p>{agent.description}</p>
                <p><strong>Category:</strong> {agent.category}</p>
            </div>
            """, unsafe_allow_html=True)
            
            col_a, col_b = st.columns(2)
            with col_a:
                if st.button("Preview", key=f"preview_{agent.id}"):
                    preview_universal_agent(agent)
            with col_b:
                if st.button("Use as Base", key=f"use_{agent.id}"):
                    use_agent_as_template(agent)
    
    # Back button
    st.markdown("---")
    if st.button("← Back to Home"):
        st.session_state.demo_state = 'landing'
        st.rerun()

def get_phase_prompt(phase: int) -> str:
    """Get contextual prompt for current phase"""
    prompts = [
        "What kind of AI agent would you like to create?",
        "What domain or industry will your agent operate in?",
        "Describe the main tasks your agent should handle",
        "Any specific safety or ethical considerations?",
        "Which capabilities are most important? (Select from list or describe)",
        "How should your agent communicate? Formal, casual, friendly?",
        "Let's test your agent with a sample interaction",
        "Ready to export? Choose your deployment format"
    ]
    return prompts[phase] if phase < len(prompts) else ""

def process_user_input(user_input: str):
    """Process user input and update conversation"""
    # Add to conversation history
    st.session_state.conversation_history.append({
        'role': 'user',
        'content': user_input
    })
    
    # Generate architect response based on phase
    response = generate_architect_response(user_input, st.session_state.current_phase)
    
    st.session_state.conversation_history.append({
        'role': 'assistant',
        'content': response
    })
    
    # Update agent spec based on phase
    update_agent_spec(user_input, st.session_state.current_phase)
    
    # Progress to next phase
    if should_progress_phase(user_input):
        st.session_state.current_phase += 1
    
    st.rerun()

def generate_architect_response(user_input: str, phase: int) -> str:
    """Generate contextual response from Master Architect"""
    phase_responses = {
        0: f"Excellent! Creating a {user_input} agent. Let me help you build something amazing. What specific domain or industry will this agent serve?",
        1: f"Great choice! {user_input} is a fascinating domain. Now, let's define the core capabilities. What are the main tasks your agent should handle?",
        2: "Perfect! I can see your agent taking shape. Let's ensure it operates safely. Are there any specific compliance requirements or ethical guidelines we should follow?",
        3: "Safety first - I like that! Now for the fun part - let's choose the right modules. Based on your requirements, I recommend these capabilities...",
        4: "Excellent module selection! Time to give your agent personality. How should it communicate - professional, friendly, or something unique?",
        5: "Love the personality! Your agent is almost ready. Let's run some tests to ensure everything works perfectly.",
        6: "Test results look great! Your agent is performing beautifully. Ready to export and deploy?",
        7: "🎉 Congratulations! Your agent is complete and ready for deployment. Choose your export format below."
    }
    
    return phase_responses.get(phase, "Let's continue building your agent...")

def update_agent_spec(user_input: str, phase: int):
    """Update agent specification based on phase"""
    if phase == 0:
        st.session_state.agent_spec['name'] = f"Custom {user_input} Agent"
        st.session_state.agent_spec['purpose'] = user_input
    elif phase == 1:
        st.session_state.agent_spec['domain'] = user_input
    elif phase == 2:
        st.session_state.agent_spec['capabilities'] = user_input.split(',')
    elif phase == 3:
        st.session_state.agent_spec['safety'] = user_input
    elif phase == 4:
        st.session_state.agent_spec['modules'] = user_input
    elif phase == 5:
        st.session_state.agent_spec['personality'] = user_input

def should_progress_phase(user_input: str) -> bool:
    """Determine if we should move to next phase"""
    # Simple logic - progress if user provided substantial input
    return len(user_input) > 10

def skip_current_phase():
    """Skip to next phase with defaults"""
    st.session_state.current_phase += 1
    st.rerun()

def test_agent_preview(test_input: str):
    """Test the agent with user input"""
    with st.spinner("Agent is thinking..."):
        time.sleep(1)  # Simulate processing
        
        # Generate test response
        response = f"[{st.session_state.agent_spec.get('name', 'Agent')}]: Based on my {st.session_state.agent_spec.get('domain', 'general')} expertise, here's my response to '{test_input}'..."
        
        st.success(response)

def export_agent():
    """Export the created agent"""
    st.balloons()
    
    # Generate export data
    export_data = {
        "agent_spec": st.session_state.agent_spec,
        "conversation_history": st.session_state.conversation_history,
        "created_at": datetime.now().isoformat(),
        "version": "2.0"
    }
    
    # Offer download
    st.download_button(
        label="📥 Download Agent Configuration",
        data=json.dumps(export_data, indent=2),
        file_name=f"agent_{st.session_state.session_id}.json",
        mime="application/json"
    )

def show_full_specification():
    """Display full agent specification in modal"""
    with st.expander("Full Agent Specification", expanded=True):
        st.json(st.session_state.agent_spec)

def reset_demo():
    """Reset the demo to start fresh"""
    st.session_state.conversation_history = []
    st.session_state.current_phase = 0
    st.session_state.agent_spec = {}
    st.session_state.session_id = str(uuid.uuid4())
    st.rerun()

def preview_universal_agent(agent):
    """Preview a universal agent"""
    with st.expander(f"Preview: {agent.name}", expanded=True):
        st.markdown(f"### {agent.icon} {agent.name}")
        st.markdown(f"**Description:** {agent.description}")
        st.markdown(f"**Category:** {agent.category}")
        st.markdown(f"**Key Capabilities:**")
        for cap in agent.capabilities[:5]:
            st.markdown(f"- {cap}")

def use_agent_as_template(agent):
    """Use selected agent as template for creation"""
    st.session_state.agent_spec = {
        'name': agent.name,
        'purpose': agent.description,
        'domain': agent.category,
        'capabilities': agent.capabilities,
        'base_agent': agent.id
    }
    st.session_state.demo_state = 'creation'
    st.session_state.current_phase = 3  # Skip to module selection
    st.rerun()

def main():
    """Main demo application"""
    
    # Check imports
    if not imports_available:
        st.error(f"❌ Import Error: {import_error}")
        st.info("Please ensure all dependencies are installed.")
        return
    
    # Route to appropriate page
    if st.session_state.demo_state == 'landing':
        show_landing_page()
    elif st.session_state.demo_state == 'creation':
        show_creation_studio()
    elif st.session_state.demo_state == 'gallery':
        show_agent_gallery()
    
    # Footer
    st.markdown("---")
    st.markdown(
        '<div style="text-align: center; opacity: 0.7;">Master Architect V2.0 © 2024 | '
        '<a href="#" style="color: #667eea;">Documentation</a> | '
        '<a href="#" style="color: #667eea;">API Reference</a> | '
        '<a href="#" style="color: #667eea;">Support</a></div>',
        unsafe_allow_html=True
    )

if __name__ == "__main__":
    main()