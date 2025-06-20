#!/usr/bin/env python3
"""
Enhanced Intelligent Chat Interface for Master Architect V2.0
8-step conversational workflow with emotional intelligence and enhanced module selection
"""

import asyncio
import json
import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime
from typing import Dict, List, Optional, Any
import sys
from pathlib import Path

# Add project root to path
sys.path.append(str(Path(__file__).parent))

try:
    from conversational_requirement_analyzer_enhanced import EnhancedConversationalRequirementAnalyzer, ConversationStage, ConversationTone
    from conversation_tone_manager import ConversationToneManager, EmotionalContext
    from agents.master_architect.routing.agent_definitions_v2 import UNIVERSAL_24_AGENTS
    from agents.master_architect.modules.enhanced_module_registry import EnhancedModuleRegistry
    from visual_conversation_progress_tracker import (
        VisualConversationProgressTracker, VisualizationConfig, 
        initialize_progress_tracker, update_conversation_progress, render_progress_sidebar
    )
    imports_available = True
except ImportError as e:
    # Fallback to basic version
    from conversational_requirement_analyzer import ConversationalRequirementAnalyzer, ConversationStage
    imports_available = False
    import_error = str(e)

# Configure Streamlit
st.set_page_config(
    page_title="Master Architect V2.0 - Enhanced Intelligence Chat",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Enhanced CSS with emotional intelligence styling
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
    
    .agent-message.empathetic {
        background: linear-gradient(135deg, #fff3cd 0%, #ffeaa7 100%);
        border: 1px solid #ffeaa7;
    }
    
    .agent-message.calming {
        background: linear-gradient(135deg, #d1ecf1 0%, #bee5eb 100%);
        border: 1px solid #bee5eb;
    }
    
    .agent-message.encouraging {
        background: linear-gradient(135deg, #d4edda 0%, #c3e6cb 100%);
        border: 1px solid #c3e6cb;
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
    
    .emotional-context {
        background: #f8f9fa;
        border-left: 4px solid #6c757d;
        padding: 10px;
        margin: 10px 0;
        border-radius: 0 8px 8px 0;
        font-size: 0.9rem;
        color: #6c757d;
    }
    
    .module-browser {
        background: white;
        border-radius: 10px;
        padding: 15px;
        margin: 10px 0;
        border: 1px solid #dee2e6;
        box-shadow: 0 2px 10px rgba(0, 0, 0, 0.05);
    }
    
    .capability-match {
        background: #e8f5e8;
        border: 1px solid #c3e6cb;
        border-radius: 8px;
        padding: 8px 12px;
        margin: 5px;
        display: inline-block;
        font-size: 0.9rem;
    }
    
    .capability-partial {
        background: #fff3cd;
        border: 1px solid #ffeaa7;
    }
    
    .capability-mismatch {
        background: #f8d7da;
        border: 1px solid #f5c6cb;
    }
    
    .engagement-meter {
        background: #f8f9fa;
        border-radius: 10px;
        padding: 10px;
        margin: 10px 0;
    }
    
    .preview-mode {
        background: linear-gradient(135deg, #e3f2fd 0%, #bbdefb 100%);
        border: 2px solid #2196f3;
        border-radius: 10px;
        padding: 15px;
        margin: 10px 0;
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
    
    .agent-recommendation {
        background: linear-gradient(135deg, #d4edda 0%, #c3e6cb 100%);
        border: 1px solid #b8dacc;
        border-radius: 10px;
        padding: 20px;
        margin: 15px 0;
        border-left: 4px solid #28a745;
    }
    
    .emotional-intelligence-panel {
        background: linear-gradient(135deg, #f3e5f5 0%, #e1bee7 100%);
        border: 1px solid #ce93d8;
        border-radius: 10px;
        padding: 15px;
        margin: 10px 0;
    }
</style>
""", unsafe_allow_html=True)

def initialize_session_state():
    """Initialize enhanced session state variables"""
    if 'analyzer' not in st.session_state:
        if imports_available:
            st.session_state.analyzer = EnhancedConversationalRequirementAnalyzer()
        else:
            st.session_state.analyzer = ConversationalRequirementAnalyzer()
    
    if 'tone_manager' not in st.session_state and imports_available:
        st.session_state.tone_manager = ConversationToneManager()
    
    if 'module_registry' not in st.session_state and imports_available:
        st.session_state.module_registry = EnhancedModuleRegistry()
    
    # Initialize visual progress tracker
    if 'progress_tracker' not in st.session_state and imports_available:
        config = VisualizationConfig(
            show_emotional_overlay=True,
            show_engagement_metrics=True,
            show_tone_adaptations=True,
            animation_enabled=True,
            color_scheme="emotional"
        )
        st.session_state.progress_tracker = initialize_progress_tracker(config)
    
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
    
    if 'emotional_journey' not in st.session_state:
        st.session_state.emotional_journey = []
    
    if 'selected_modules' not in st.session_state:
        st.session_state.selected_modules = []
    
    if 'module_preview' not in st.session_state:
        st.session_state.module_preview = None
    
    if 'user_preferences' not in st.session_state:
        st.session_state.user_preferences = {
            'communication_style': 'balanced',
            'detail_level': 'medium',
            'interaction_pace': 'normal'
        }

def display_emotional_context(emotional_state: Dict[str, Any]):
    """Display emotional intelligence context"""
    if not emotional_state:
        return
    
    emotion = emotional_state.get('dominant_emotion', 'neutral')
    stress_level = emotional_state.get('stress_level', 0.0)
    
    emoji_map = {
        'excited': '😊',
        'frustrated': '😤',
        'confused': '🤔',
        'anxious': '😰',
        'confident': '😎',
        'uncertain': '🤷',
        'neutral': '😐'
    }
    
    st.markdown(f'''
    <div class="emotional-context">
        {emoji_map.get(emotion, '😐')} Emotional context: {emotion.title()} 
        {'⚡ High stress' if stress_level > 0.6 else '✨ Balanced' if stress_level < 0.3 else '⚖️ Moderate stress'}
    </div>
    ''', unsafe_allow_html=True)

def display_enhanced_chat_message(message: str, is_user: bool = False, stage_info: Dict = None, 
                                emotional_context: Dict = None, tone: str = "friendly"):
    """Display enhanced chat message with emotional intelligence"""
    if is_user:
        st.markdown(f'<div class="user-message">{message}</div>', unsafe_allow_html=True)
    else:
        if stage_info:
            st.markdown(f'''
            <div class="stage-indicator">
                Stage {stage_info['stage_number']}/8: {stage_info['stage_title']}
            </div>
            ''', unsafe_allow_html=True)
        
        # Apply tone-based styling
        tone_class = ""
        if tone in ["empathetic", "calming", "encouraging"]:
            tone_class = f" {tone}"
        
        st.markdown(f'<div class="agent-message{tone_class}">{message}</div>', unsafe_allow_html=True)
        
        # Show emotional context if available
        if emotional_context:
            display_emotional_context(emotional_context)

def display_module_browser():
    """Display interactive module browser"""
    if not imports_available:
        return
    
    st.markdown('<div class="module-browser">', unsafe_allow_html=True)
    st.subheader("🧩 Available Modules")
    
    # Module categories
    categories = {
        "Core Intelligence": ["reasoning_engine", "memory_recall", "critical_evaluation"],
        "Execution & Planning": ["goal_planner", "task_executor", "workflow_orchestration"],
        "Data & Analysis": ["data_retrieval", "report_generation", "observability_monitoring"],
        "User Interaction": ["interaction_manager", "user_profiling", "feedback_loop_manager"],
        "Safety & Ethics": ["ai_safety_enforcer", "security_compliance", "ethical_scaffolding"],
        "Specialized": ["creative_thinking", "performance_optimization", "realtime_responsiveness"]
    }
    
    # Display modules by category
    for category, modules in categories.items():
        with st.expander(f"📂 {category}", expanded=False):
            cols = st.columns(3)
            for i, module in enumerate(modules):
                with cols[i % 3]:
                    if st.button(f"🔧 {module.replace('_', ' ').title()}", key=f"module_{module}"):
                        if module not in st.session_state.selected_modules:
                            st.session_state.selected_modules.append(module)
                        st.rerun()
    
    # Show selected modules
    if st.session_state.selected_modules:
        st.markdown("**Selected Modules:**")
        for module in st.session_state.selected_modules:
            col1, col2 = st.columns([3, 1])
            with col1:
                st.markdown(f"✅ {module.replace('_', ' ').title()}")
            with col2:
                if st.button("❌", key=f"remove_{module}"):
                    st.session_state.selected_modules.remove(module)
                    st.rerun()
        
        # Preview combination
        if st.button("🔍 Preview Module Combination"):
            st.session_state.module_preview = generate_module_preview(st.session_state.selected_modules)
            st.rerun()
    
    st.markdown('</div>', unsafe_allow_html=True)

def generate_module_preview(modules: List[str]) -> Dict[str, Any]:
    """Generate preview of module combination"""
    return {
        "modules": modules,
        "synergies": identify_module_synergies(modules),
        "capabilities": analyze_combined_capabilities(modules),
        "performance_estimate": estimate_performance_impact(modules),
        "resource_requirements": calculate_resource_needs(modules)
    }

def identify_module_synergies(modules: List[str]) -> List[Dict[str, str]]:
    """Identify synergies between selected modules"""
    synergies = []
    
    # Define synergy patterns
    synergy_patterns = {
        ("reasoning_engine", "critical_evaluation"): "Enhanced analytical thinking",
        ("goal_planner", "task_executor"): "Seamless planning to execution",
        ("data_retrieval", "report_generation"): "Complete data pipeline",
        ("interaction_manager", "user_profiling"): "Personalized user experience",
        ("memory_recall", "reasoning_engine"): "Knowledge-powered reasoning",
        ("workflow_orchestration", "task_executor"): "Automated workflow execution"
    }
    
    for (mod1, mod2), benefit in synergy_patterns.items():
        if mod1 in modules and mod2 in modules:
            synergies.append({
                "modules": f"{mod1} + {mod2}",
                "benefit": benefit
            })
    
    return synergies

def analyze_combined_capabilities(modules: List[str]) -> Dict[str, float]:
    """Analyze the combined capabilities of selected modules"""
    capabilities = {
        "reasoning": 0.0,
        "execution": 0.0,
        "memory": 0.0,
        "interaction": 0.0,
        "safety": 0.0,
        "creativity": 0.0
    }
    
    # Module capability mappings
    capability_map = {
        "reasoning_engine": {"reasoning": 0.9, "memory": 0.3},
        "memory_recall": {"memory": 0.9, "reasoning": 0.2},
        "goal_planner": {"execution": 0.8, "reasoning": 0.4},
        "task_executor": {"execution": 0.9},
        "interaction_manager": {"interaction": 0.9},
        "creative_thinking": {"creativity": 0.9, "reasoning": 0.3},
        "ai_safety_enforcer": {"safety": 0.9},
        "critical_evaluation": {"reasoning": 0.7, "safety": 0.4}
    }
    
    for module in modules:
        if module in capability_map:
            for cap, score in capability_map[module].items():
                capabilities[cap] = min(1.0, capabilities[cap] + score)
    
    return capabilities

def estimate_performance_impact(modules: List[str]) -> Dict[str, str]:
    """Estimate performance impact of module combination"""
    complexity_scores = {
        "reasoning_engine": 0.8,
        "memory_recall": 0.6,
        "goal_planner": 0.7,
        "task_executor": 0.5,
        "interaction_manager": 0.4,
        "creative_thinking": 0.9,
        "ai_safety_enforcer": 0.6
    }
    
    total_complexity = sum(complexity_scores.get(module, 0.5) for module in modules)
    avg_complexity = total_complexity / len(modules) if modules else 0
    
    if avg_complexity < 0.5:
        performance = "Excellent - Fast response times"
    elif avg_complexity < 0.7:
        performance = "Good - Balanced performance"
    else:
        performance = "Moderate - Rich capabilities may impact speed"
    
    return {
        "overall": performance,
        "latency_estimate": f"{int(avg_complexity * 200 + 100)}ms",
        "resource_usage": "Medium" if avg_complexity < 0.7 else "High"
    }

def calculate_resource_needs(modules: List[str]) -> Dict[str, str]:
    """Calculate estimated resource requirements"""
    base_memory = 512  # MB
    base_cpu = 0.5     # cores
    
    memory_per_module = 128
    cpu_per_module = 0.1
    
    estimated_memory = base_memory + (len(modules) * memory_per_module)
    estimated_cpu = base_cpu + (len(modules) * cpu_per_module)
    
    return {
        "memory": f"{estimated_memory}MB",
        "cpu": f"{estimated_cpu:.1f} cores",
        "storage": f"{len(modules) * 50}MB"
    }

def display_module_preview():
    """Display module combination preview"""
    if not st.session_state.module_preview:
        return
    
    preview = st.session_state.module_preview
    
    st.markdown('<div class="preview-mode">', unsafe_allow_html=True)
    st.subheader("🔍 Module Combination Preview")
    
    # Capabilities radar chart
    capabilities = preview["capabilities"]
    
    fig = go.Figure()
    fig.add_trace(go.Scatterpolar(
        r=list(capabilities.values()),
        theta=list(capabilities.keys()),
        fill='toself',
        name='Capabilities'
    ))
    
    fig.update_layout(
        polar=dict(
            radialaxis=dict(
                visible=True,
                range=[0, 1]
            )),
        showlegend=False,
        title="Capability Profile",
        height=300
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Synergies
    if preview["synergies"]:
        st.markdown("**✨ Module Synergies:**")
        for synergy in preview["synergies"]:
            st.markdown(f"• {synergy['benefit']} ({synergy['modules']})")
    
    # Performance estimate
    perf = preview["performance_estimate"]
    st.markdown("**⚡ Performance Estimate:**")
    st.markdown(f"• {perf['overall']}")
    st.markdown(f"• Estimated latency: {perf['latency_estimate']}")
    
    # Resource requirements
    resources = preview["resource_requirements"]
    st.markdown("**💻 Resource Requirements:**")
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Memory", resources["memory"])
    with col2:
        st.metric("CPU", resources["cpu"])
    with col3:
        st.metric("Storage", resources["storage"])
    
    st.markdown('</div>', unsafe_allow_html=True)

def display_emotional_intelligence_panel():
    """Display emotional intelligence insights"""
    if not imports_available or not st.session_state.emotional_journey:
        return
    
    st.markdown('<div class="emotional-intelligence-panel">', unsafe_allow_html=True)
    st.subheader("🎭 Conversation Emotional Intelligence")
    
    # Emotional journey chart
    journey = st.session_state.emotional_journey
    
    if len(journey) > 1:
        timestamps = [entry["timestamp"] for entry in journey]
        stress_levels = [entry["emotional_state"].get("stress_level", 0) for entry in journey]
        engagement_levels = [entry.get("engagement_level", 0.5) for entry in journey]
        
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=list(range(len(journey))),
            y=stress_levels,
            mode='lines+markers',
            name='Stress Level',
            line=dict(color='red')
        ))
        fig.add_trace(go.Scatter(
            x=list(range(len(journey))),
            y=engagement_levels,
            mode='lines+markers',
            name='Engagement',
            line=dict(color='green')
        ))
        
        fig.update_layout(
            title="Emotional Journey",
            xaxis_title="Conversation Progress",
            yaxis_title="Level (0-1)",
            height=250
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    # Current emotional state
    if journey:
        current_state = journey[-1]["emotional_state"]
        dominant_emotion = current_state.get("dominant_emotion", "neutral")
        stress_level = current_state.get("stress_level", 0.0)
        
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Current Emotion", dominant_emotion.title())
        with col2:
            st.metric("Stress Level", f"{stress_level:.1%}")
    
    st.markdown('</div>', unsafe_allow_html=True)

def display_capability_matching_visualization(requirements: Dict, agent_capabilities: Dict):
    """Display real-time capability matching visualization"""
    st.subheader("🎯 Capability Matching")
    
    # Create capability match visualization
    matches = []
    for req_name, req_details in requirements.items():
        for agent_name, agent_caps in agent_capabilities.items():
            match_score = calculate_capability_match(req_details, agent_caps)
            matches.append({
                "requirement": req_name,
                "agent": agent_name,
                "match_score": match_score
            })
    
    # Display as heatmap
    if matches:
        agents = list(set(match["agent"] for match in matches))[:10]  # Top 10
        requirements = list(set(match["requirement"] for match in matches))
        
        # Create matrix
        matrix = []
        for req in requirements:
            row = []
            for agent in agents:
                score = next((m["match_score"] for m in matches 
                            if m["requirement"] == req and m["agent"] == agent), 0)
                row.append(score)
            matrix.append(row)
        
        fig = px.imshow(
            matrix,
            x=agents,
            y=requirements,
            color_continuous_scale="RdYlGn",
            title="Agent-Requirement Compatibility"
        )
        
        st.plotly_chart(fig, use_container_width=True)

def calculate_capability_match(requirement: Dict, agent_capabilities: Dict) -> float:
    """Calculate how well an agent matches a requirement"""
    # Simplified matching algorithm
    req_keywords = set(str(requirement).lower().split())
    cap_keywords = set(str(agent_capabilities).lower().split())
    
    overlap = len(req_keywords.intersection(cap_keywords))
    total = len(req_keywords.union(cap_keywords))
    
    return overlap / total if total > 0 else 0.0

def display_progress_bar_enhanced(progress: float, emotional_state: Dict = None):
    """Display enhanced progress bar with emotional indicators"""
    # Base progress bar
    st.markdown(f'''
    <div class="progress-container">
        <div class="progress-bar" style="width: {progress}%"></div>
    </div>
    <p style="text-align: center; margin-top: 5px; color: #666;">
        Progress: {progress:.1f}%
    </p>
    ''', unsafe_allow_html=True)
    
    # Emotional indicators
    if emotional_state and imports_available:
        col1, col2, col3 = st.columns(3)
        
        with col1:
            stress = emotional_state.get("stress_level", 0.0)
            stress_color = "red" if stress > 0.6 else "orange" if stress > 0.3 else "green"
            st.markdown(f'<div style="text-align: center; color: {stress_color};">⚡ Stress: {stress:.1%}</div>', 
                       unsafe_allow_html=True)
        
        with col2:
            engagement = emotional_state.get("engagement_level", 0.5)
            eng_color = "green" if engagement > 0.7 else "orange" if engagement > 0.4 else "red"
            st.markdown(f'<div style="text-align: center; color: {eng_color};">💡 Engagement: {engagement:.1%}</div>', 
                       unsafe_allow_html=True)
        
        with col3:
            emotion = emotional_state.get("dominant_emotion", "neutral")
            st.markdown(f'<div style="text-align: center;">😊 {emotion.title()}</div>', 
                       unsafe_allow_html=True)

async def handle_enhanced_user_input(user_input: str):
    """Handle user input with enhanced emotional intelligence"""
    if not st.session_state.conversation_started:
        # Start conversation
        if imports_available:
            response = await st.session_state.analyzer.start_conversation(user_input)
        else:
            response = st.session_state.analyzer.start_conversation(user_input)
        st.session_state.conversation_started = True
    else:
        # Process user input
        if imports_available:
            response = await st.session_state.analyzer.process_user_input(user_input)
        else:
            response = st.session_state.analyzer.process_user_input(user_input)
    
    # Update visual progress tracker
    if imports_available and 'progress_tracker' in st.session_state:
        stage = ConversationStage(response.get("stage_number", 1))
        stage_progress = 100.0 if response.get("progress", 0) > (stage.value - 1) * 12.5 else response.get("progress", 0) % 12.5 * 8
        overall_progress = response.get("progress", 0)
        
        # Get emotional and engagement data
        emotional_state = response.get("emotional_context", {})
        engagement_level = response.get("engagement_level", 0.5)
        
        # Calculate collected data count
        collected_data_count = 0
        if hasattr(st.session_state.analyzer, 'conversation_state') and st.session_state.analyzer.conversation_state:
            data = st.session_state.analyzer.conversation_state.collected_data
            collected_data_count = (
                len(data.get("goals", [])) + 
                len(data.get("constraints", [])) + 
                len(data.get("success_criteria", [])) + 
                (1 if data.get("initial_problem") else 0) +
                (1 if data.get("root_cause") else 0)
            )
        
        # Update progress tracker
        update_conversation_progress(
            stage=stage,
            stage_progress=stage_progress,
            overall_progress=overall_progress,
            emotional_state=emotional_state,
            collected_data_count=collected_data_count,
            user_engagement=engagement_level,
            tone_adaptations=len(getattr(st.session_state.analyzer, 'tone_adaptations', [])),
            clarifications_requested=getattr(st.session_state.analyzer, 'clarification_requests', 0),
            confidence_level=response.get("confidence_level", 0.5)
        )
    
    # Add to chat history with emotional context
    chat_entry = {
        "message": user_input,
        "is_user": True,
        "timestamp": datetime.now()
    }
    
    if imports_available and hasattr(st.session_state.analyzer, 'emotional_journey'):
        if st.session_state.analyzer.emotional_journey:
            chat_entry["emotional_context"] = st.session_state.analyzer.emotional_journey[-1]
            st.session_state.emotional_journey = st.session_state.analyzer.emotional_journey
    
    st.session_state.chat_history.append(chat_entry)
    
    # Handle response
    if response.get("conversation_complete"):
        st.session_state.conversation_complete = True
        st.session_state.recommendations = response.get("recommendations")
        
        # Add completion message
        completion_message = "Great! I've analyzed all your requirements with emotional intelligence. Here are my recommendations:"
        agent_entry = {
            "message": completion_message,
            "is_user": False,
            "timestamp": datetime.now(),
            "stage_info": {
                "stage_number": 8,
                "stage_title": "Agent Recommendations",
                "progress": 100
            },
            "tone": response.get("current_tone", "friendly")
        }
        
        if imports_available:
            agent_entry["emotional_context"] = response.get("emotional_context", {})
        
        st.session_state.chat_history.append(agent_entry)
    else:
        # Add agent response with emotional intelligence
        agent_entry = {
            "message": response["question"],
            "is_user": False,
            "timestamp": datetime.now(),
            "stage_info": {
                "stage_number": response["stage_number"],
                "stage_title": response["stage_title"],
                "progress": response["progress"]
            },
            "tone": response.get("current_tone", "friendly")
        }
        
        if imports_available:
            agent_entry["emotional_context"] = response.get("emotional_context", {})
        
        st.session_state.chat_history.append(agent_entry)
        st.session_state.current_stage = response

def display_collected_requirements_enhanced():
    """Display enhanced collected requirements with emotional insights"""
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
            
            # Enhanced progress with emotional indicators
            if st.session_state.current_stage:
                progress = st.session_state.current_stage.get("progress", 0)
                st.markdown("**Progress:**")
                st.progress(progress / 100)
                
                # Emotional intelligence metrics
                if imports_available and st.session_state.emotional_journey:
                    latest_emotion = st.session_state.emotional_journey[-1]
                    emotional_state = latest_emotion.get("emotional_state", {})
                    
                    st.markdown("**Emotional Intelligence:**")
                    st.metric("Engagement", f"{emotional_state.get('engagement_level', 0.5):.1%}")
                    st.metric("Stress Level", f"{emotional_state.get('stress_level', 0.0):.1%}")
                    st.metric("Current Tone", emotional_state.get('dominant_emotion', 'neutral').title())

def main():
    """Enhanced main chat interface"""
    initialize_session_state()
    
    # Header with emotional intelligence branding
    st.markdown("""
    <div style="background: linear-gradient(90deg, #667eea 0%, #764ba2 100%); 
                padding: 30px; border-radius: 15px; color: white; text-align: center; margin-bottom: 30px;">
        <h1>🧠✨ Enhanced Intelligent Agent Consultant</h1>
        <p>8-step conversational workflow with emotional intelligence and advanced module selection</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Check if enhanced features are available
    if not imports_available:
        st.warning(f"⚠️ Enhanced features not available. Running in basic mode. Error: {import_error}")
    
    # Sidebar with enhanced requirements
    display_collected_requirements_enhanced()
    
    # Main layout
    tab1, tab2, tab3, tab4 = st.tabs(["💬 Conversation", "🧩 Module Browser", "🎭 Emotional Intelligence", "📊 Progress Dashboard"])
    
    with tab1:
        # Main chat area
        col1, col2 = st.columns([3, 1])
        
        with col1:
            st.subheader("💬 Enhanced Conversation")
            
            # Chat container
            chat_container = st.container()
            
            with chat_container:
                if not st.session_state.chat_history:
                    # Enhanced welcome message
                    welcome_msg = """Hello! I'm your enhanced intelligent agent consultant with emotional intelligence. I'll help you find the perfect AI agent for your needs using our comprehensive 8-step analysis process.

I'll adapt my communication style to your emotional state and provide:
1. Empathetic problem understanding
2. Context-aware guidance  
3. Goal clarification with emotional support
4. Constraint identification
5. Success criteria definition
6. First principles analysis
7. Intelligent agent recommendations
8. Module combination optimization

To get started, please describe what you'd like to accomplish or what challenge you're facing."""
                    
                    display_enhanced_chat_message(welcome_msg, is_user=False, stage_info={
                        "stage_number": 1,
                        "stage_title": "Welcome & Initial Understanding"
                    })
                else:
                    # Display chat history with enhanced features
                    for chat in st.session_state.chat_history:
                        display_enhanced_chat_message(
                            chat["message"], 
                            chat["is_user"], 
                            chat.get("stage_info"),
                            chat.get("emotional_context"),
                            chat.get("tone", "friendly")
                        )
            
            # Display recommendations if conversation is complete
            if st.session_state.conversation_complete and st.session_state.recommendations:
                st.markdown("---")
                display_agent_recommendation_enhanced(st.session_state.recommendations)
                
                # Enhanced action buttons
                st.markdown("### 🚀 Next Steps")
                col_create, col_preview, col_learn, col_restart = st.columns(4)
                
                with col_create:
                    if st.button("✨ Create Agent", type="primary"):
                        st.success("🎉 Agent creation initiated with emotional intelligence!")
                
                with col_preview:
                    if st.button("🔍 Preview Agent"):
                        st.session_state.module_preview = generate_agent_preview()
                        st.rerun()
                
                with col_learn:
                    if st.button("📚 Learn More"):
                        st.info("📖 Opening enhanced agent documentation...")
                
                with col_restart:
                    if st.button("🔄 New Analysis"):
                        reset_conversation()
                        st.rerun()
            
            # Enhanced input area
            if not st.session_state.conversation_complete:
                st.markdown("---")
                
                # Enhanced progress bar
                if st.session_state.current_stage:
                    emotional_state = None
                    if imports_available and st.session_state.emotional_journey:
                        emotional_state = st.session_state.emotional_journey[-1].get("emotional_state", {})
                    
                    display_progress_bar_enhanced(
                        st.session_state.current_stage.get("progress", 0),
                        emotional_state
                    )
                
                # Enhanced input form
                with st.form("enhanced_input_form", clear_on_submit=True):
                    user_input = st.text_area(
                        "Your response:",
                        placeholder="I understand your emotional state and will adapt my responses accordingly...",
                        height=100,
                        key="enhanced_user_input"
                    )
                    
                    col_submit, col_skip, col_emotion = st.columns([2, 1, 1])
                    
                    with col_submit:
                        submit_button = st.form_submit_button("Send Message", type="primary")
                    
                    with col_skip:
                        skip_button = st.form_submit_button("Skip Question")
                    
                    with col_emotion:
                        emotion_button = st.form_submit_button("😤 I'm Frustrated")
                    
                    if submit_button and user_input.strip():
                        if imports_available:
                            asyncio.run(handle_enhanced_user_input(user_input.strip()))
                        else:
                            handle_user_input(user_input.strip())
                        st.rerun()
                    
                    if skip_button:
                        skip_message = "I'd prefer to skip this question and move forward."
                        if imports_available:
                            asyncio.run(handle_enhanced_user_input(skip_message))
                        else:
                            handle_user_input(skip_message)
                        st.rerun()
                    
                    if emotion_button:
                        frustrated_message = "I'm feeling frustrated with this process. Can we simplify things?"
                        if imports_available:
                            asyncio.run(handle_enhanced_user_input(frustrated_message))
                        else:
                            handle_user_input(frustrated_message)
                        st.rerun()
        
        with col2:
            st.subheader("ℹ️ Enhanced Process")
            
            st.markdown("""
            **🧠 Emotional Intelligence Features:**
            
            • **Adaptive Communication** - Tone adjusts to your emotional state
            • **Stress Detection** - Identifies and responds to user stress
            • **Engagement Tracking** - Monitors conversation effectiveness
            • **Cultural Sensitivity** - Adapts to communication preferences
            """)
            
            st.markdown("""
            **🎯 Enhanced Analysis:**
            
            1. **Emotional Understanding** - Empathetic problem analysis
            2. **Adaptive Discovery** - Context-sensitive questioning
            3. **Intelligent Gathering** - Smart environment mapping
            4. **Supportive Clarification** - Encouraging goal setting
            5. **Gentle Constraints** - Understanding limitations
            6. **Confident Criteria** - Building success metrics
            7. **Wise Principles** - Core problem breakdown
            8. **Perfect Matching** - Optimal agent selection
            """)
    
    with tab2:
        display_module_browser()
        if st.session_state.module_preview:
            display_module_preview()
    
    with tab3:
        display_emotional_intelligence_panel()
        
        # User preference controls
        st.subheader("🎛️ Communication Preferences")
        
        col1, col2 = st.columns(2)
        with col1:
            communication_style = st.selectbox(
                "Communication Style",
                ["formal", "balanced", "casual"],
                index=1
            )
            
            detail_level = st.selectbox(
                "Detail Level",
                ["minimal", "medium", "comprehensive"],
                index=1
            )
        
        with col2:
            interaction_pace = st.selectbox(
                "Interaction Pace",
                ["slow", "normal", "fast"],
                index=1
            )
        
        # Update preferences
        st.session_state.user_preferences.update({
            'communication_style': communication_style,
            'detail_level': detail_level,
            'interaction_pace': interaction_pace
        })
    
    with tab4:
        st.subheader("📊 Visual Progress Dashboard")
        
        if imports_available and 'progress_tracker' in st.session_state:
            # Render the comprehensive progress dashboard
            st.session_state.progress_tracker.render_progress_dashboard()
            
            # Additional progress controls
            col1, col2, col3 = st.columns(3)
            
            with col1:
                if st.button("📈 Export Progress Data"):
                    if st.session_state.progress_tracker.progress_history:
                        progress_data = st.session_state.progress_tracker.export_progress_data()
                        st.download_button(
                            "Download Progress Report",
                            data=json.dumps(progress_data, indent=2),
                            file_name=f"conversation_progress_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                            mime="application/json"
                        )
            
            with col2:
                visualization_type = st.selectbox(
                    "Visualization Style",
                    ["emotional", "professional", "vibrant"],
                    index=0
                )
                # Update color scheme
                if 'progress_tracker' in st.session_state:
                    st.session_state.progress_tracker.config.color_scheme = visualization_type
            
            with col3:
                if st.button("🔄 Reset Progress Tracking"):
                    if 'progress_tracker' in st.session_state:
                        # Clear progress history but keep tracker
                        st.session_state.progress_tracker.progress_history = []
                        st.session_state.progress_tracker.current_snapshot = None
                    st.success("Progress tracking reset!")
                    st.rerun()
            
            # Show sidebar progress visualization
            if st.checkbox("Show Progress in Sidebar", value=True):
                render_progress_sidebar()
        else:
            st.info("📊 Visual progress tracking requires enhanced imports to be available.")
            st.markdown("""
            **Progress Dashboard Features:**
            - 🎯 Circular progress visualization
            - 📈 Linear timeline tracking  
            - 🎭 Emotional journey mapping
            - 🧩 Capability building radar
            - 🌊 Engagement flow analysis
            - 🌳 Decision tree progress
            - 📊 Real-time metrics display
            - 📁 Progress data export
            """)
            
            if not imports_available:
                st.warning(f"⚠️ Enhanced features not available: {import_error}")

def display_agent_recommendation_enhanced(recommendations: Dict):
    """Display enhanced agent recommendations with emotional intelligence"""
    st.markdown('<div class="agent-recommendation">', unsafe_allow_html=True)
    
    primary = recommendations["primary_agent"]
    
    st.markdown(f'''
    <div class="recommendation-header">
        🎯 Emotionally-Intelligent Recommendation: {primary["name"]}
        <span class="confidence-score">{primary["confidence"]:.1%} Confidence</span>
    </div>
    ''', unsafe_allow_html=True)
    
    st.markdown(f"**Why this agent?** {', '.join(primary['reasons'])}")
    
    # Enhanced emotional considerations
    if "emotional_considerations" in recommendations:
        emotional = recommendations["emotional_considerations"]
        st.markdown("**🎭 Emotional Intelligence Match:**")
        st.markdown(f"• Support level: {emotional.get('recommended_support_level', 'standard').title()}")
        st.markdown(f"• Conversation effectiveness: {emotional.get('conversation_effectiveness', 0.8):.1%}")
        if emotional.get("next_steps_guidance"):
            st.markdown(f"• Next steps: {emotional['next_steps_guidance']}")
    
    # Alternative agents
    if recommendations["alternative_agents"]:
        st.markdown("**Alternative options:**")
        for alt in recommendations["alternative_agents"]:
            emotional_fit = "✅" if alt.get("emotional_fit") else "⚡"
            st.markdown(f"• {emotional_fit} {alt['name']} ({alt['confidence']:.1%} confidence)")
    
    st.markdown("</div>", unsafe_allow_html=True)

def generate_agent_preview() -> Dict[str, Any]:
    """Generate agent preview with selected modules"""
    return {
        "agent_name": "Custom Intelligent Agent",
        "capabilities": ["reasoning", "execution", "interaction"],
        "modules": st.session_state.selected_modules,
        "emotional_intelligence": True,
        "estimated_performance": "High"
    }

def reset_conversation():
    """Reset conversation state"""
    keys_to_reset = [
        'analyzer', 'conversation_started', 'chat_history', 
        'current_stage', 'conversation_complete', 'recommendations',
        'emotional_journey', 'selected_modules', 'module_preview'
    ]
    for key in keys_to_reset:
        if key in st.session_state:
            del st.session_state[key]

def handle_user_input(user_input: str):
    """Fallback handler for basic mode"""
    if not st.session_state.conversation_started:
        response = st.session_state.analyzer.start_conversation(user_input)
        st.session_state.conversation_started = True
    else:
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
        
        completion_message = "Great! I've analyzed your requirements. Here are my recommendations:"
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

if __name__ == "__main__":
    main()