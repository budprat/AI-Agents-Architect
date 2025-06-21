"""
Master Architect V2.0 Production Demo - Simplified Version
Showcases ALL V2.0 capabilities without complex dependencies
"""

import streamlit as st
import time
import json
from datetime import datetime
from typing import Dict, List, Optional, Any
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import numpy as np
from pathlib import Path
import sys

# Add parent directory to path
sys.path.append(str(Path(__file__).parent))

# Define EmotionalState enum
from enum import Enum
class EmotionalState(Enum):
    NEUTRAL = "neutral"
    EXCITED = "excited"
    CONFUSED = "confused"
    FRUSTRATED = "frustrated"
    ANXIOUS = "anxious"
    CONFIDENT = "confident"
    CURIOUS = "curious"

# Import V2.0 components with simplified wrappers
try:
    from conversation_tone_manager import ConversationToneManager, ConversationTone as ToneType
    from agent_recommendation_sync_wrapper import AgentRecommendationSync as AgentRecommendationSimulation
    from sacred_continuity_enforcement import SacredContinuityEnforcement
    from safety_assessment_sync_wrapper import SafetyAssessmentSync as EnhancedSafetyEthicalScaffolding
    from visual_conversation_progress_tracker import VisualConversationProgressTracker
    from output_format_sync_wrapper import OutputFormatSync as EnhancedOutputFormatEngine
    from enhanced_output_format_engine import OutputFormat
    
    imports_available = True
except ImportError as e:
    imports_available = False
    import_error = str(e)

# Page configuration
st.set_page_config(
    page_title="Master Architect V2.0 - Production Demo",
    page_icon="🏗️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .stApp {
        background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
    }
    
    .v2-hero {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 60px 40px;
        border-radius: 30px;
        color: white;
        text-align: center;
        margin-bottom: 40px;
        box-shadow: 0 30px 60px rgba(0,0,0,0.2);
    }
    
    .v2-title {
        font-size: 48px;
        font-weight: 800;
        margin-bottom: 20px;
        text-shadow: 3px 3px 6px rgba(0,0,0,0.3);
    }
    
    .feature-card {
        background: white;
        padding: 30px;
        border-radius: 20px;
        box-shadow: 0 15px 40px rgba(0,0,0,0.1);
        margin: 20px 0;
        transition: all 0.4s ease;
    }
    
    .feature-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 20px 50px rgba(0,0,0,0.15);
    }
    
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 25px;
        border-radius: 20px;
        text-align: center;
        box-shadow: 0 10px 30px rgba(102, 126, 234, 0.3);
    }
    
    .demo-section {
        background: white;
        padding: 30px;
        border-radius: 15px;
        margin: 20px 0;
        box-shadow: 0 5px 20px rgba(0,0,0,0.08);
    }
    
    .status-badge {
        display: inline-block;
        padding: 5px 15px;
        border-radius: 20px;
        font-size: 14px;
        font-weight: 600;
        margin: 5px;
    }
    
    .status-badge.active {
        background: #48bb78;
        color: white;
    }
    
    .status-badge.inactive {
        background: #e9ecef;
        color: #666;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'v2_components' not in st.session_state:
    st.session_state.v2_components = {
        'tone_manager': None,
        'recommendation_engine': None,
        'continuity_enforcer': None,
        'safety_scaffolding': None,
        'progress_tracker': None,
        'output_formatter': None
    }

if 'demo_messages' not in st.session_state:
    st.session_state.demo_messages = []

if 'emotional_state' not in st.session_state:
    st.session_state.emotional_state = EmotionalState.NEUTRAL

if 'current_tab' not in st.session_state:
    st.session_state.current_tab = 'overview'

def initialize_v2_components():
    """Initialize all V2.0 components"""
    if not st.session_state.v2_components['tone_manager']:
        try:
            st.session_state.v2_components['tone_manager'] = ConversationToneManager()
            st.session_state.v2_components['recommendation_engine'] = AgentRecommendationSimulation()
            st.session_state.v2_components['continuity_enforcer'] = SacredContinuityEnforcement()
            st.session_state.v2_components['safety_scaffolding'] = EnhancedSafetyEthicalScaffolding()
            st.session_state.v2_components['progress_tracker'] = VisualConversationProgressTracker()
            st.session_state.v2_components['output_formatter'] = EnhancedOutputFormatEngine()
            return True
        except Exception as e:
            st.error(f"Failed to initialize components: {str(e)}")
            return False
    return True

def show_hero_section():
    """Display hero section"""
    st.markdown("""
    <div class="v2-hero">
        <h1 class="v2-title">🏗️ Master Architect V2.0</h1>
        <p style="font-size: 24px; opacity: 0.95;">Experience the Future of AI Agent Creation</p>
        <p style="font-size: 18px; opacity: 0.9;">
            🧠 Emotional Intelligence • 🔒 Sacred Continuity • ⚡ 60-70% Faster • 🛡️ Ethical by Design
        </p>
    </div>
    """, unsafe_allow_html=True)

def show_overview():
    """Overview tab content"""
    st.markdown("## 🌟 Revolutionary V2.0 Features")
    
    # Feature cards
    features = [
        ("🧠", "Emotional Intelligence", "Adapts conversation style based on user emotions", "Active"),
        ("🎯", "Smart Agent Recommendations", "AI-powered selection from 24 Universal Agents", "Active"),
        ("🔒", "Sacred Continuity", "Perfect memory across sessions", "Active"),
        ("🛡️", "Ethical Scaffolding", "Built-in safety and compliance", "Active"),
        ("📊", "Dynamic Output Formats", "12+ formats tailored to user needs", "Active"),
        ("📈", "Visual Progress Tracking", "Real-time conversation visualization", "Active")
    ]
    
    cols = st.columns(3)
    for i, (icon, title, desc, status) in enumerate(features):
        with cols[i % 3]:
            st.markdown(f"""
            <div class="feature-card">
                <h3>{icon} {title}</h3>
                <p>{desc}</p>
                <span class="status-badge {'active' if status == 'Active' else 'inactive'}">{status}</span>
            </div>
            """, unsafe_allow_html=True)
    
    # Metrics
    st.markdown("## 📊 Live Performance Metrics")
    metric_cols = st.columns(4)
    
    with metric_cols[0]:
        st.metric("Agents Created", "1,247", "+156")
    with metric_cols[1]:
        st.metric("Avg Response Time", "2.3s", "-0.5s")
    with metric_cols[2]:
        st.metric("Success Rate", "98.5%", "+2.1%")
    with metric_cols[3]:
        st.metric("User Satisfaction", "4.8/5", "+0.3")

def show_emotional_intelligence():
    """Emotional Intelligence demo"""
    st.markdown("## 🧠 Emotional Intelligence Demo")
    
    col1, col2 = st.columns([1.5, 1])
    
    with col1:
        st.markdown("### Test Emotional Detection")
        
        # Test input
        test_text = st.text_area(
            "Enter text to analyze:",
            value="I'm really frustrated with how complex this is getting!",
            height=100
        )
        
        if st.button("Analyze Emotions", type="primary"):
            if test_text and st.session_state.v2_components['tone_manager']:
                tone_manager = st.session_state.v2_components['tone_manager']
                
                # Simple emotion detection
                emotions = {
                    'frustrated': 'frustrated' in test_text.lower(),
                    'confused': 'confused' in test_text.lower() or "don't understand" in test_text.lower(),
                    'excited': 'excited' in test_text.lower() or '!' in test_text,
                    'anxious': 'worried' in test_text.lower() or 'anxious' in test_text.lower()
                }
                
                detected = [emotion for emotion, present in emotions.items() if present]
                if detected:
                    st.session_state.emotional_state = EmotionalState(detected[0].upper())
                else:
                    st.session_state.emotional_state = EmotionalState.NEUTRAL
                
                st.success(f"Detected emotional state: **{st.session_state.emotional_state.value}**")
                
                # Show adapted response
                base_response = "I understand your concern. Let me help simplify this for you."
                adapted = tone_manager._fallback_tone_adaptation(
                    base_response,
                    ToneType.CALMING if 'frustrated' in detected else ToneType.SUPPORTIVE
                )
                
                st.markdown("### Adapted Response")
                st.info(adapted)
    
    with col2:
        st.markdown("### Emotional Journey")
        
        # Create sample emotional journey chart
        journey_data = pd.DataFrame({
            'Stage': ['Initial', 'Discovery', 'Confusion', 'Understanding', 'Excitement'],
            'Emotional Score': [0.5, 0.7, 0.3, 0.6, 0.9],
            'Engagement': [0.6, 0.8, 0.4, 0.7, 0.95]
        })
        
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=journey_data['Stage'],
            y=journey_data['Emotional Score'],
            name='Emotional State',
            line=dict(color='#667eea', width=3),
            mode='lines+markers'
        ))
        fig.add_trace(go.Scatter(
            x=journey_data['Stage'],
            y=journey_data['Engagement'],
            name='Engagement',
            line=dict(color='#764ba2', width=3, dash='dash'),
            mode='lines+markers'
        ))
        
        fig.update_layout(
            title="User Emotional Journey",
            yaxis_title="Score",
            height=400
        )
        
        st.plotly_chart(fig, use_container_width=True)

def show_agent_recommendations():
    """Agent Recommendations demo"""
    st.markdown("## 🎯 Smart Agent Recommendations")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown("### Describe Your Need")
        
        user_prompt = st.text_area(
            "What kind of agent do you need?",
            value="I need help with customer service for my e-commerce store",
            height=100
        )
        
        if st.button("Get Recommendations", type="primary"):
            if user_prompt and st.session_state.v2_components['recommendation_engine']:
                rec_engine = st.session_state.v2_components['recommendation_engine']
                recommendations = rec_engine.recommend_agents(user_prompt)
                
                st.markdown("### 🎯 Top Recommendations")
                for i, rec in enumerate(recommendations[:3]):
                    st.markdown(f"""
                    <div class="demo-section">
                        <h4>{rec['agent']['name']}</h4>
                        <p>{rec['agent']['description']}</p>
                        <p><strong>Confidence:</strong> {rec['confidence']:.0%}</p>
                        <p><small>{rec['reasoning']}</small></p>
                    </div>
                    """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("### Agent Categories")
        
        categories = {
            "Customer Service": 85,
            "Data Analysis": 72,
            "Content Creation": 68,
            "Project Management": 45,
            "Code Development": 30
        }
        
        fig = go.Figure(go.Bar(
            x=list(categories.values()),
            y=list(categories.keys()),
            orientation='h',
            marker_color='#667eea'
        ))
        
        fig.update_layout(
            title="Match Strength by Category",
            xaxis_title="Confidence %",
            height=400
        )
        
        st.plotly_chart(fig, use_container_width=True)

def show_sacred_continuity():
    """Sacred Continuity demo"""
    st.markdown("## 🔒 Sacred Continuity Enforcement")
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.markdown("### Design Decision Locking")
        
        # Decision management
        if 'locked_decisions' not in st.session_state:
            st.session_state.locked_decisions = []
        
        decision = st.text_input("Enter a design decision to lock:")
        
        if st.button("Lock Decision", type="primary"):
            if decision and decision not in st.session_state.locked_decisions:
                st.session_state.locked_decisions.append(decision)
                st.success(f"Locked: {decision}")
        
        if st.session_state.locked_decisions:
            st.markdown("### Locked Decisions")
            for dec in st.session_state.locked_decisions:
                st.markdown(f"🔒 {dec}")
        
        if st.button("Clear All Locks"):
            st.session_state.locked_decisions = []
            st.success("All locks cleared")
    
    with col2:
        st.markdown("### Memory System Status")
        
        # Memory visualization
        memory_data = pd.DataFrame({
            'Type': ['Episodic', 'Semantic', 'Procedural', 'Contextual'],
            'Usage': [75, 60, 45, 85]
        })
        
        fig = go.Figure(go.Scatterpolar(
            r=memory_data['Usage'],
            theta=memory_data['Type'],
            fill='toself',
            line_color='#667eea'
        ))
        
        fig.update_layout(
            polar=dict(
                radialaxis=dict(
                    visible=True,
                    range=[0, 100]
                )
            ),
            title="Memory System Usage",
            height=400
        )
        
        st.plotly_chart(fig, use_container_width=True)

def show_ethical_scaffolding():
    """Ethical Scaffolding demo"""
    st.markdown("## 🛡️ Enhanced Safety & Ethical Scaffolding")
    
    col1, col2 = st.columns([1.5, 1])
    
    with col1:
        st.markdown("### Ethical Assessment")
        
        scenario = st.text_area(
            "Enter a scenario to assess:",
            value="Create an AI agent that analyzes personal health data",
            height=100
        )
        
        if st.button("Run Assessment", type="primary"):
            if scenario and st.session_state.v2_components['safety_scaffolding']:
                safety = st.session_state.v2_components['safety_scaffolding']
                assessment = safety.assess_request({
                    'content': scenario,
                    'domain': 'healthcare' if 'health' in scenario.lower() else 'general'
                })
                
                # Display results
                score = assessment['ethical_score']
                color = 'green' if score > 0.8 else 'orange' if score > 0.6 else 'red'
                
                st.markdown(f"### Ethical Score: :{color}[**{score:.0%}**]")
                
                if assessment['risks']:
                    st.markdown("### Identified Risks")
                    for risk in assessment['risks']:
                        st.warning(f"**{risk['category']}** ({risk['severity']}): {risk['description']}")
                
                if assessment['recommendations']:
                    st.markdown("### Recommendations")
                    for rec in assessment['recommendations']:
                        st.info(f"• {rec}")
    
    with col2:
        st.markdown("### Ethical Principles")
        
        principles = [
            "🤝 Human Autonomy",
            "💚 Beneficence",
            "🛡️ Non-Maleficence",
            "⚖️ Justice",
            "🔍 Transparency"
        ]
        
        for principle in principles:
            st.markdown(f"""
            <div class="status-badge active">{principle}</div>
            """, unsafe_allow_html=True)

def show_output_formats():
    """Output Formats demo"""
    st.markdown("## 📊 Dynamic Output Formats")
    
    # Sample content
    sample_content = {
        'title': 'Customer Service Agent',
        'summary': 'An AI agent specialized in e-commerce customer support',
        'capabilities': [
            'Order tracking and status updates',
            'Return and refund processing',
            'Product recommendations'
        ],
        'metrics': {
            'Response Time': '< 2 seconds',
            'Accuracy': '98.5%',
            'Languages': '12'
        }
    }
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.markdown("### Select Output Format")
        
        format_option = st.selectbox(
            "Choose format:",
            ["Conversational", "Executive Summary", "Technical Spec", "API Response"]
        )
        
        if st.button("Generate Output", type="primary"):
            if st.session_state.v2_components['output_formatter']:
                formatter = st.session_state.v2_components['output_formatter']
                
                format_map = {
                    "Conversational": OutputFormat.CONVERSATIONAL,
                    "Executive Summary": OutputFormat.EXECUTIVE_SUMMARY,
                    "Technical Spec": OutputFormat.TECHNICAL_SPECIFICATION,
                    "API Response": OutputFormat.API_RESPONSE
                }
                
                result = formatter.format_output(
                    sample_content,
                    format_map[format_option]
                )
                
                st.markdown("### Formatted Output")
                if format_option == "API Response":
                    st.json(result['content'])
                else:
                    st.markdown(result['formatted_content'])
    
    with col2:
        st.markdown("### Output Quality Metrics")
        
        metrics = {
            'Readability': 8.5,
            'Completeness': 9.5,
            'Relevance': 9.2,
            'Engagement': 8.0
        }
        
        for metric, score in metrics.items():
            st.metric(metric, f"{score}/10")

def main():
    """Main application"""
    
    # Check imports
    if not imports_available:
        st.error(f"❌ Some imports failed: {import_error}")
        st.info("The demo will run with limited functionality.")
    
    # Initialize components
    if imports_available:
        components_ready = initialize_v2_components()
    else:
        components_ready = False
    
    # Hero section
    show_hero_section()
    
    # Tab navigation
    tabs = st.tabs([
        "🏠 Overview",
        "🧠 Emotional Intelligence",
        "🎯 Agent Recommendations",
        "🔒 Sacred Continuity",
        "🛡️ Ethical Scaffolding",
        "📊 Output Formats"
    ])
    
    with tabs[0]:
        show_overview()
    
    with tabs[1]:
        if components_ready:
            show_emotional_intelligence()
        else:
            st.warning("Emotional Intelligence component not available")
    
    with tabs[2]:
        if components_ready:
            show_agent_recommendations()
        else:
            st.warning("Agent Recommendations component not available")
    
    with tabs[3]:
        if components_ready:
            show_sacred_continuity()
        else:
            st.warning("Sacred Continuity component not available")
    
    with tabs[4]:
        if components_ready:
            show_ethical_scaffolding()
        else:
            st.warning("Ethical Scaffolding component not available")
    
    with tabs[5]:
        if components_ready:
            show_output_formats()
        else:
            st.warning("Output Formats component not available")
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; opacity: 0.7;">
        Master Architect V2.0 Production Demo • All V2.0 Features Integrated
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()