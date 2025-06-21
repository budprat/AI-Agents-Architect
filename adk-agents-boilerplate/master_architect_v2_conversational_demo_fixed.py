"""
Master Architect V2.0 - FIXED Conversational Demo
This version properly integrates with AgentDispatcher and uses real keyword mappings
"""

import streamlit as st
import asyncio
import time
import json
from datetime import datetime
from typing import Dict, List, Optional, Any, Tuple
import plotly.graph_objects as go
from pathlib import Path
import sys

# Add parent directory to path
sys.path.append(str(Path(__file__).parent))

# Import the ACTUAL agent recommendation system
from agent_recommendation_simulation import (
    MasterAgentPromptAnalyzer, 
    AgentDispatcher,
    RecommendationTrigger,
    PromptAnalysisResult
)

# Import agent definitions for proper mapping
from agents.master_architect.routing.agent_definitions_v2 import (
    UNIVERSAL_24_AGENTS,
    get_agents_by_keyword,
    AgentDefinition
)

# Import V2.0 components (with error handling)
try:
    from conversation_tone_manager import ConversationToneManager, ConversationTone
    from sacred_continuity_enforcement import SacredContinuityEnforcement
    from visual_conversation_progress_tracker import VisualConversationProgressTracker
    from enhanced_output_format_engine import OutputFormat
except ImportError as e:
    print(f"Warning: Some V2.0 components not available: {e}")
    # Create minimal stubs
    class ConversationToneManager:
        def __init__(self): pass
    class SacredContinuityEnforcement:
        def __init__(self): pass
    class VisualConversationProgressTracker:
        def __init__(self): pass

# Page config
st.set_page_config(
    page_title="Master Architect V2.0 - Conversational Agent Builder",
    page_icon="🏗️",
    layout="wide"
)

# Custom CSS for conversational interface
st.markdown("""
<style>
    .chat-message {
        padding: 1.5rem;
        border-radius: 15px;
        margin-bottom: 1rem;
        display: flex;
        align-items: flex-start;
        gap: 1rem;
        animation: fadeIn 0.5s ease;
    }
    
    .user-message {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        margin-left: 20%;
    }
    
    .architect-message {
        background: #f7f7f7;
        border: 2px solid #667eea;
        margin-right: 20%;
    }
    
    .message-avatar {
        width: 40px;
        height: 40px;
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 20px;
        background: white;
        box-shadow: 0 2px 10px rgba(0,0,0,0.1);
    }
    
    .progress-indicator {
        background: white;
        padding: 20px;
        border-radius: 15px;
        box-shadow: 0 5px 20px rgba(0,0,0,0.1);
        margin-bottom: 20px;
    }
    
    .agent-card {
        background: white;
        padding: 20px;
        border-radius: 15px;
        box-shadow: 0 5px 20px rgba(0,0,0,0.1);
        margin: 10px 0;
        transition: all 0.3s ease;
        border-left: 4px solid #667eea;
    }
    
    .agent-card:hover {
        transform: translateX(5px);
        box-shadow: 0 8px 25px rgba(0,0,0,0.15);
    }
    
    .emotional-indicator {
        display: inline-block;
        padding: 5px 15px;
        background: #e9ecef;
        border-radius: 20px;
        font-size: 12px;
        margin-left: 10px;
    }
    
    .emotional-indicator.positive {
        background: #48bb78;
        color: white;
    }
    
    .emotional-indicator.neutral {
        background: #667eea;
        color: white;
    }
    
    .emotional-indicator.negative {
        background: #f56565;
        color: white;
    }
    
    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(10px); }
        to { opacity: 1; transform: translateY(0); }
    }
    
    .typing-indicator {
        display: flex;
        gap: 5px;
        padding: 10px;
    }
    
    .typing-dot {
        width: 8px;
        height: 8px;
        border-radius: 50%;
        background: #667eea;
        animation: typing 1.4s infinite;
    }
    
    .typing-dot:nth-child(2) { animation-delay: 0.2s; }
    .typing-dot:nth-child(3) { animation-delay: 0.4s; }
    
    @keyframes typing {
        0%, 60%, 100% { transform: translateY(0); }
        30% { transform: translateY(-10px); }
    }
    
    .keyword-match {
        display: inline-block;
        background: #e3f2fd;
        color: #1976d2;
        padding: 2px 8px;
        border-radius: 12px;
        font-size: 12px;
        margin: 2px;
    }
    
    .confidence-bar {
        background: #e0e0e0;
        height: 8px;
        border-radius: 4px;
        overflow: hidden;
        margin-top: 5px;
    }
    
    .confidence-fill {
        height: 100%;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        transition: width 0.3s ease;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'conversation_state' not in st.session_state:
    st.session_state.conversation_state = {
        'messages': [],
        'stage': 'greeting',  # greeting, understanding, recommending, refining, building
        'user_requirements': {},
        'recommended_agents': [],
        'selected_agents': [],
        'emotional_state': 'neutral',
        'locked_decisions': [],
        'agent_spec': {},
        'progress': 0,
        'dispatch_results': [],
        'analysis_history': []
    }

if 'dispatcher' not in st.session_state:
    st.session_state.dispatcher = AgentDispatcher()
    st.session_state.tone_manager = ConversationToneManager()
    st.session_state.continuity = SacredContinuityEnforcement()
    st.session_state.progress_tracker = VisualConversationProgressTracker()

# Agent emoji mapping based on categories
CATEGORY_EMOJIS = {
    "planning": "🎯",
    "reasoning": "🧠",
    "memory": "💾",
    "decision": "🤔",
    "execution": "⚡",
    "monitoring": "📊",
    "security": "🛡️",
    "interface": "💬",
    "learning": "📚",
    "optimization": "⚙️",
    "collaboration": "🤝"
}

def get_emotional_state(text: str) -> str:
    """Enhanced emotion detection"""
    text_lower = text.lower()
    
    positive_words = ['excited', 'amazing', 'great', 'love', 'wonderful', 'perfect', 'excellent']
    negative_words = ['frustrated', 'confused', 'difficult', 'hard', 'annoying', 'stuck', 'problem']
    
    positive_count = sum(1 for word in positive_words if word in text_lower)
    negative_count = sum(1 for word in negative_words if word in text_lower)
    
    if positive_count > negative_count:
        return 'positive'
    elif negative_count > positive_count:
        return 'negative'
    return 'neutral'

def add_message(role: str, content: str, emotional_state: Optional[str] = None, metadata: Optional[Dict] = None):
    """Add a message to the conversation"""
    message = {
        'role': role,
        'content': content,
        'timestamp': datetime.now().isoformat(),
        'emotional_state': emotional_state or st.session_state.conversation_state['emotional_state'],
        'metadata': metadata or {}
    }
    st.session_state.conversation_state['messages'].append(message)

async def dispatch_user_request(user_input: str, context: Dict[str, Any]) -> Dict[str, Any]:
    """Use the real AgentDispatcher to process user request"""
    dispatcher = st.session_state.dispatcher
    
    # Add conversation context
    enhanced_context = {
        **context,
        'conversation_stage': st.session_state.conversation_state['stage'],
        'previous_messages': st.session_state.conversation_state['messages'][-5:],
        'user_expertise': 'general',  # Could be enhanced with user profiling
        'session_duration': len(st.session_state.conversation_state['messages'])
    }
    
    # Dispatch the request
    dispatch_result = await dispatcher.dispatch_request(
        prompt=user_input,
        context=enhanced_context,
        trigger=RecommendationTrigger.CONVERSATION_COMPLETE
    )
    
    # Store dispatch result
    st.session_state.conversation_state['dispatch_results'].append(dispatch_result)
    
    return dispatch_result

def format_agent_recommendation(agent_info: Dict[str, Any], agent_def: Optional[AgentDefinition]) -> Dict[str, Any]:
    """Format agent recommendation for display"""
    if not agent_def:
        # Fallback if definition not found
        return {
            'name': agent_info['agent_name'],
            'category': 'General',
            'description': 'AI Assistant',
            'emoji': '🤖',
            'confidence': agent_info.get('confidence', 0.5),
            'matched_keywords': agent_info.get('reasoning', {}).get('keyword_matches', []),
            'suitability': agent_info.get('suitability_explanation', '')
        }
    
    return {
        'name': agent_def.name,
        'category': agent_def.category,  # Already a string due to use_enum_values
        'description': agent_def.description,
        'emoji': CATEGORY_EMOJIS.get(agent_def.category, '🤖'),
        'confidence': agent_info.get('confidence', 0.5),
        'matched_keywords': agent_info.get('reasoning', {}).get('keyword_matches', []),
        'suitability': agent_info.get('suitability_explanation', ''),
        'tools': agent_def.tools,
        'complexity': agent_def.complexity_weight
    }

def get_agent_recommendations_from_dispatch(dispatch_result: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Extract and format agent recommendations from dispatch result"""
    recommendations = []
    
    selected_agents = dispatch_result.get('selected_agents', [])
    
    for agent_info in selected_agents:
        agent_name = agent_info.get('agent_name', '')
        
        # Find the agent definition
        agent_def = None
        for agent_id, definition in UNIVERSAL_24_AGENTS.items():
            if definition.name == agent_name:
                agent_def = definition
                break
        
        recommendation = format_agent_recommendation(agent_info, agent_def)
        recommendations.append(recommendation)
    
    return recommendations

def generate_architect_response(stage: str, context: Dict[str, Any]) -> str:
    """Generate contextual architect responses based on dispatch results"""
    
    if stage == 'greeting':
        return """👋 Hello! I'm Master Architect V2.0, powered by an intelligent agent recommendation system.

I can help you create the perfect AI agent by understanding your needs and matching them with our 24 Universal Agents.

**Tell me**: What kind of task or problem would you like your agent to solve? Be as specific as you can - I'll analyze your requirements and find the best agents for you!"""
    
    elif stage == 'understanding':
        summary = context.get('summary', 'your requirements')
        intent = context.get('intent', 'general task')
        complexity = context.get('complexity', 0.5)
        
        complexity_desc = "straightforward" if complexity < 0.5 else "moderately complex" if complexity < 0.8 else "complex"
        
        return f"""I'm analyzing your requirements now... 

📋 **What I understand**:
- You need help with: *{summary}*
- Primary intent: *{intent}*
- Task complexity: *{complexity_desc}*

Let me search through our 24 Universal Agents to find the perfect matches for your needs. Can you tell me more about:
- Any specific features or capabilities you need?
- The expected workflow or process?
- Any constraints or special requirements?"""
    
    elif stage == 'recommending':
        count = len(context.get('recommendations', []))
        confidence = context.get('confidence', 'medium')
        
        return f"""🎯 **Excellent!** Based on my analysis, I've identified **{count} perfect agents** from our Universal Agent collection.

My confidence level: **{confidence}**

Here are your recommended agents with their match scores and capabilities. Each one has been selected based on your specific keywords and requirements.

Please review these options and select the one(s) that best fit your needs:"""
    
    elif stage == 'refining':
        agent = context.get('selected_agent', 'your chosen agent')
        return f"""Great choice! **{agent}** is an excellent selection for your needs.

Now let's customize it to work perfectly for your specific use case:

1. **Domain/Industry**: What field will this agent operate in?
2. **Integration needs**: Any specific tools or systems to connect with?
3. **Safety requirements**: Any ethical guidelines or constraints?
4. **Performance expectations**: Response time, accuracy needs?

Share any additional requirements and I'll configure your agent accordingly."""
    
    elif stage == 'building':
        features = context.get('features', [])
        agent = context.get('agent_name', 'your agent')
        
        features_list = '\n'.join([f"- {f}" for f in features])
        
        return f"""🚀 **Perfect!** I'm now building your custom **{agent}** with all the specifications we discussed.

**Configuration includes**:
{features_list}

Your agent is being crafted with V2.0 enhancements including:
- 🧠 Emotional Intelligence integration
- 🔒 Sacred Continuity protocols
- 🛡️ Enhanced safety scaffolding
- 📊 Dynamic output formatting
- ⚡ Real-time processing capabilities

Building your agent now... This will just take a moment!"""
    
    return "Let's continue building your perfect agent..."

def display_conversation():
    """Display the conversation interface"""
    # Progress indicator
    stages = ['Greeting', 'Understanding', 'Recommending', 'Refining', 'Building']
    current_stage = st.session_state.conversation_state['stage']
    stage_map = {
        'greeting': 0,
        'understanding': 1,
        'recommending': 2,
        'refining': 3,
        'building': 4
    }
    current_stage_idx = stage_map.get(current_stage, 0)
    
    # Progress bar
    st.markdown('<div class="progress-indicator">', unsafe_allow_html=True)
    progress_cols = st.columns(5)
    for i, stage in enumerate(stages):
        with progress_cols[i]:
            if i < current_stage_idx:
                st.success(f"✅ {stage}")
            elif i == current_stage_idx:
                st.info(f"🔄 {stage}")
            else:
                st.text(f"⏳ {stage}")
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Conversation display
    chat_container = st.container()
    
    with chat_container:
        for message in st.session_state.conversation_state['messages']:
            if message['role'] == 'user':
                st.markdown(f"""
                <div class="chat-message user-message">
                    <div class="message-avatar">👤</div>
                    <div>
                        <div>{message['content']}</div>
                        <span class="emotional-indicator {message.get('emotional_state', 'neutral')}">
                            Mood: {message.get('emotional_state', 'neutral')}
                        </span>
                    </div>
                </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown(f"""
                <div class="chat-message architect-message">
                    <div class="message-avatar">🏗️</div>
                    <div>{message['content']}</div>
                </div>
                """, unsafe_allow_html=True)

def display_agent_recommendations(recommendations: List[Dict[str, Any]]):
    """Display agent recommendations with proper formatting"""
    st.markdown("### 🎯 Recommended Agents")
    
    # Sort by confidence
    recommendations.sort(key=lambda x: x['confidence'], reverse=True)
    
    cols = st.columns(2)
    for i, agent in enumerate(recommendations):
        with cols[i % 2]:
            # Confidence bar HTML
            confidence_html = f"""
            <div class="confidence-bar">
                <div class="confidence-fill" style="width: {agent['confidence'] * 100}%"></div>
            </div>
            """
            
            # Keywords HTML
            keywords_html = ' '.join([
                f'<span class="keyword-match">{kw}</span>' 
                for kw in agent['matched_keywords'][:5]
            ])
            
            st.markdown(f"""
            <div class="agent-card">
                <h4>{agent['emoji']} {agent['name']}</h4>
                <p><strong>Category:</strong> {agent['category']}</p>
                <p>{agent['description']}</p>
                <p><strong>Match Score:</strong> {agent['confidence']:.0%}</p>
                {confidence_html}
                <p><strong>Why this agent?</strong><br/><small>{agent['suitability']}</small></p>
                <p><strong>Matched Keywords:</strong><br/>{keywords_html}</p>
                <p><small>Complexity: {agent.get('complexity', 0.5):.1f}/1.0</small></p>
            </div>
            """, unsafe_allow_html=True)
            
            if st.button(f"Select {agent['name']}", key=f"select_{agent['name']}_{i}"):
                st.session_state.conversation_state['selected_agents'].append(agent)
                st.session_state.conversation_state['stage'] = 'refining'
                add_message('architect', generate_architect_response('refining', {
                    'selected_agent': agent['name']
                }))
                st.rerun()

def display_dispatch_analysis(dispatch_result: Dict[str, Any]):
    """Display dispatch analysis details"""
    with st.expander("🔍 Analysis Details", expanded=False):
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Confidence", 
                     dispatch_result['analysis_summary']['confidence'].upper(),
                     help="Analysis confidence level")
        
        with col2:
            st.metric("Complexity", 
                     f"{dispatch_result['analysis_summary']['complexity']:.1%}",
                     help="Task complexity score")
        
        with col3:
            st.metric("Processing Time", 
                     f"{dispatch_result['processing_time_ms']:.0f}ms",
                     help="Analysis processing time")
        
        # Routing decision
        routing = dispatch_result.get('routing_decision', {})
        st.write(f"**Routing Strategy**: {routing.get('rule_applied', 'default')}")
        st.write(f"**Reasoning**: {routing.get('reasoning', 'N/A')}")
        
        # Next steps
        if dispatch_result.get('recommended_next_steps'):
            st.write("**Recommended Next Steps**:")
            for step in dispatch_result['recommended_next_steps']:
                st.write(f"- {step}")

def main():
    """Main conversational interface"""
    st.title("🏗️ Master Architect V2.0 - Conversational Agent Builder")
    st.markdown("*Powered by the 24 Universal Agents Framework with Real-time Dispatch Analysis*")
    
    # Initialize conversation
    if not st.session_state.conversation_state['messages']:
        add_message('architect', generate_architect_response('greeting', {}))
    
    # Main layout
    col1, col2 = st.columns([2, 1])
    
    with col1:
        # Display conversation
        display_conversation()
        
        # Show recommendations if available
        if st.session_state.conversation_state['recommended_agents'] and st.session_state.conversation_state['stage'] == 'recommending':
            display_agent_recommendations(st.session_state.conversation_state['recommended_agents'])
            
            # Show dispatch analysis
            if st.session_state.conversation_state['dispatch_results']:
                latest_dispatch = st.session_state.conversation_state['dispatch_results'][-1]
                display_dispatch_analysis(latest_dispatch)
        
        # Input area
        with st.form("user_input_form", clear_on_submit=True):
            user_input = st.text_area(
                "Your message:",
                placeholder="Describe what you want your agent to do... (Be specific about the tasks, data, or problems you need to solve)",
                key="user_input",
                height=100
            )
            
            col_a, col_b, col_c = st.columns([1, 1, 3])
            with col_a:
                submit = st.form_submit_button("Send", type="primary", use_container_width=True)
            with col_b:
                if st.form_submit_button("Reset", use_container_width=True):
                    # Clear all state
                    for key in list(st.session_state.keys()):
                        if key != 'dispatcher':  # Keep dispatcher instance
                            del st.session_state[key]
                    st.rerun()
        
        if submit and user_input:
            # Show typing indicator
            with st.spinner("🤔 Analyzing your requirements..."):
                # Detect emotional state
                emotional_state = get_emotional_state(user_input)
                st.session_state.conversation_state['emotional_state'] = emotional_state
                
                # Add user message
                add_message('user', user_input, emotional_state)
                
                # Process based on stage
                if st.session_state.conversation_state['stage'] == 'greeting':
                    # Move to understanding
                    st.session_state.conversation_state['stage'] = 'understanding'
                    st.session_state.conversation_state['user_requirements']['initial'] = user_input
                    
                    # Dispatch the request
                    loop = asyncio.new_event_loop()
                    asyncio.set_event_loop(loop)
                    dispatch_result = loop.run_until_complete(
                        dispatch_user_request(user_input, {})
                    )
                    
                    # Extract key information
                    analysis_summary = dispatch_result.get('analysis_summary', {})
                    
                    # Generate response
                    response = generate_architect_response('understanding', {
                        'summary': user_input[:100] + '...' if len(user_input) > 100 else user_input,
                        'intent': analysis_summary.get('primary_intent', 'general'),
                        'complexity': analysis_summary.get('complexity', 0.5)
                    })
                    add_message('architect', response)
                    
                elif st.session_state.conversation_state['stage'] == 'understanding':
                    # Get more details
                    st.session_state.conversation_state['user_requirements']['details'] = user_input
                    
                    # Full analysis with all context
                    full_context = ' '.join([
                        st.session_state.conversation_state['user_requirements'].get('initial', ''),
                        user_input
                    ])
                    
                    loop = asyncio.new_event_loop()
                    asyncio.set_event_loop(loop)
                    dispatch_result = loop.run_until_complete(
                        dispatch_user_request(full_context, st.session_state.conversation_state['user_requirements'])
                    )
                    
                    # Get recommendations
                    recommendations = get_agent_recommendations_from_dispatch(dispatch_result)
                    st.session_state.conversation_state['recommended_agents'] = recommendations
                    st.session_state.conversation_state['stage'] = 'recommending'
                    
                    # Generate response
                    analysis_summary = dispatch_result.get('analysis_summary', {})
                    response = generate_architect_response('recommending', {
                        'recommendations': recommendations,
                        'confidence': analysis_summary.get('confidence', 'medium')
                    })
                    add_message('architect', response)
                    
                elif st.session_state.conversation_state['stage'] == 'refining':
                    # Refine agent
                    st.session_state.conversation_state['user_requirements']['refinements'] = user_input
                    st.session_state.conversation_state['stage'] = 'building'
                    
                    # Get selected agent details
                    selected_agent = st.session_state.conversation_state['selected_agents'][-1] if st.session_state.conversation_state['selected_agents'] else None
                    
                    # Generate response
                    features = [
                        '🧠 Emotional Intelligence Integration',
                        '🔒 Sacred Continuity Protocols',
                        '🛡️ Enhanced Safety Scaffolding',
                        '📊 Dynamic Output Formatting',
                        '⚡ Real-time Processing'
                    ]
                    
                    if selected_agent:
                        # Add agent-specific features
                        if selected_agent.get('tools'):
                            features.append(f"🔧 Tools: {', '.join(selected_agent['tools'][:3])}")
                    
                    response = generate_architect_response('building', {
                        'features': features,
                        'agent_name': selected_agent['name'] if selected_agent else 'Custom Agent'
                    })
                    add_message('architect', response)
                    
                    # Simulate building
                    time.sleep(2)
                    
                    # Final message
                    completion_msg = f"""✅ **Success!** Your **{selected_agent['name'] if selected_agent else 'custom agent'}** is ready!

**What's included:**
- Full V2.0 enhancement suite
- Optimized for your specific requirements
- Ready for immediate deployment
- Continuous learning capabilities

**Next steps:**
1. Test your agent with sample tasks
2. Fine-tune based on initial results
3. Deploy to production when ready

Would you like to create another agent or need help with deployment?"""
                    
                    add_message('architect', completion_msg)
                    st.session_state.conversation_state['progress'] = 100
                    
                st.rerun()
    
    with col2:
        # V2.0 Features sidebar
        st.markdown("### 🌟 V2.0 Features Active")
        
        # Dynamic feature status based on conversation
        emotional_active = st.session_state.conversation_state['emotional_state'] in ['positive', 'negative']
        has_selections = len(st.session_state.conversation_state['selected_agents']) > 0
        has_analysis = len(st.session_state.conversation_state['dispatch_results']) > 0
        
        features = [
            ("🧠", "Emotional Intelligence", emotional_active),
            ("🔒", "Sacred Continuity", len(st.session_state.conversation_state['locked_decisions']) > 0),
            ("🛡️", "Ethical Scaffolding", True),
            ("📊", "Dynamic Outputs", True),
            ("⚡", "Real-time Dispatch", has_analysis),
            ("🎯", "Smart Agent Matching", len(st.session_state.conversation_state['recommended_agents']) > 0),
            ("🤖", "24 Universal Agents", True),
            ("🔍", "Keyword Analysis", has_analysis)
        ]
        
        for emoji, feature, active in features:
            if active:
                st.success(f"{emoji} {feature}")
            else:
                st.info(f"{emoji} {feature}")
        
        # Analysis metrics
        if st.session_state.conversation_state['dispatch_results']:
            st.markdown("### 📊 Analysis Metrics")
            
            latest_dispatch = st.session_state.conversation_state['dispatch_results'][-1]
            metrics = latest_dispatch.get('analysis_summary', {})
            
            st.metric("Confidence", metrics.get('confidence', 'N/A').upper())
            st.metric("Complexity", f"{metrics.get('complexity', 0):.0%}")
            st.metric("Processing Time", f"{latest_dispatch.get('processing_time_ms', 0):.0f}ms")
        
        # Selected agents summary
        if st.session_state.conversation_state['selected_agents']:
            st.markdown("### ✅ Selected Agents")
            for agent in st.session_state.conversation_state['selected_agents']:
                st.write(f"{agent['emoji']} **{agent['name']}**")
                st.caption(f"Category: {agent['category']}")
                st.caption(f"Match: {agent['confidence']:.0%}")
        
        # Progress visualization
        if st.session_state.conversation_state['progress'] > 0:
            st.markdown("### 📈 Build Progress")
            st.progress(st.session_state.conversation_state['progress'] / 100)
            st.caption(f"{st.session_state.conversation_state['progress']}% Complete")

if __name__ == "__main__":
    main()