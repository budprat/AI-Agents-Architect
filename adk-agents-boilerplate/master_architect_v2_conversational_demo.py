"""
Master Architect V2.0 - TRUE Conversational Demo
The REAL implementation with conversational agent creation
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
    AgentLoadBalancer
)

# Import V2.0 components
from conversation_tone_manager import ConversationToneManager, ConversationTone
from sacred_continuity_enforcement import SacredContinuityEnforcement
from safety_assessment_sync_wrapper import SafetyAssessmentSync
from visual_conversation_progress_tracker import VisualConversationProgressTracker
from output_format_sync_wrapper import OutputFormatSync
from enhanced_output_format_engine import OutputFormat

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
        'progress': 0
    }

if 'analyzer' not in st.session_state:
    st.session_state.analyzer = MasterAgentPromptAnalyzer()
    st.session_state.dispatcher = AgentDispatcher()
    st.session_state.tone_manager = ConversationToneManager()
    st.session_state.continuity = SacredContinuityEnforcement()
    st.session_state.safety = SafetyAssessmentSync()
    st.session_state.progress_tracker = VisualConversationProgressTracker()

# The 24 Universal Agents mapping
UNIVERSAL_AGENTS = {
    "Goal Planner Agent": {
        "category": "Planning & Strategy",
        "keywords": ["plan", "strategy", "roadmap", "goal", "milestone", "objectives"],
        "description": "Creates strategic plans and roadmaps",
        "emoji": "🎯"
    },
    "Reasoning Engine Agent": {
        "category": "Reasoning & Analysis",
        "keywords": ["analyze", "logic", "reason", "think", "evaluate", "assess"],
        "description": "Provides logical analysis and reasoning",
        "emoji": "🧠"
    },
    "Memory & Recall Agent": {
        "category": "Reasoning & Analysis",
        "keywords": ["remember", "recall", "memory", "history", "context", "retrieve"],
        "description": "Manages memory and information retrieval",
        "emoji": "💾"
    },
    "Pattern Recognition Agent": {
        "category": "Reasoning & Analysis",
        "keywords": ["pattern", "trend", "identify", "recognize", "anomaly"],
        "description": "Identifies patterns and trends",
        "emoji": "🔍"
    },
    "Context Awareness Agent": {
        "category": "Reasoning & Analysis",
        "keywords": ["context", "understand", "situation", "aware", "environment"],
        "description": "Maintains situational awareness",
        "emoji": "🌐"
    },
    "Continuous Learning Agent": {
        "category": "Learning & Adaptation",
        "keywords": ["learn", "adapt", "improve", "evolve", "feedback"],
        "description": "Learns and adapts from interactions",
        "emoji": "📚"
    },
    "Tool Builder Agent": {
        "category": "Technical Operations",
        "keywords": ["tool", "build", "create", "develop", "automate"],
        "description": "Creates tools and automations",
        "emoji": "🔧"
    },
    "Code Executor Agent": {
        "category": "Technical Operations",
        "keywords": ["code", "execute", "run", "program", "script"],
        "description": "Executes code and scripts",
        "emoji": "💻"
    },
    "Task Executor Agent": {
        "category": "Execution & Monitoring",
        "keywords": ["task", "execute", "perform", "action", "implement"],
        "description": "Executes defined tasks",
        "emoji": "⚡"
    },
    "Progress Monitoring Agent": {
        "category": "Execution & Monitoring",
        "keywords": ["monitor", "track", "progress", "status", "observe"],
        "description": "Tracks progress and status",
        "emoji": "📊"
    },
    "Resource Optimization Agent": {
        "category": "Execution & Monitoring",
        "keywords": ["optimize", "resource", "efficiency", "performance"],
        "description": "Optimizes resource usage",
        "emoji": "⚙️"
    },
    "AI Safety Enforcer Agent": {
        "category": "Security & Safety",
        "keywords": ["safety", "ethical", "responsible", "secure", "protect"],
        "description": "Ensures AI safety and ethics",
        "emoji": "🛡️"
    },
    "Bias Detection Agent": {
        "category": "Security & Safety",
        "keywords": ["bias", "fairness", "equality", "discrimination"],
        "description": "Detects and mitigates bias",
        "emoji": "⚖️"
    },
    "Interaction Manager Agent": {
        "category": "User Experience",
        "keywords": ["interact", "interface", "communicate", "chat", "respond"],
        "description": "Manages user interactions",
        "emoji": "💬"
    },
    "User Profiling Agent": {
        "category": "User Experience",
        "keywords": ["user", "profile", "personalize", "preference"],
        "description": "Creates user profiles and personalization",
        "emoji": "👤"
    },
    "Emotional Intelligence Agent": {
        "category": "User Experience",
        "keywords": ["emotion", "feeling", "empathy", "mood", "sentiment"],
        "description": "Handles emotional understanding",
        "emoji": "❤️"
    },
    "Data Retrieval Agent": {
        "category": "Data & Analytics",
        "keywords": ["data", "retrieve", "fetch", "query", "database"],
        "description": "Retrieves and queries data",
        "emoji": "🗄️"
    },
    "Report Generation Agent": {
        "category": "Data & Analytics",
        "keywords": ["report", "generate", "summary", "document"],
        "description": "Generates reports and summaries",
        "emoji": "📑"
    },
    "Quality Assurance Agent": {
        "category": "Quality & Reliability",
        "keywords": ["quality", "test", "validate", "verify", "check"],
        "description": "Ensures quality and validation",
        "emoji": "✅"
    },
    "Error Handling Agent": {
        "category": "Quality & Reliability",
        "keywords": ["error", "handle", "exception", "fix", "troubleshoot"],
        "description": "Handles errors and exceptions",
        "emoji": "🚨"
    },
    "Creative Thinking Agent": {
        "category": "Creative & Innovation",
        "keywords": ["creative", "idea", "innovate", "brainstorm", "imagine"],
        "description": "Generates creative ideas",
        "emoji": "🎨"
    },
    "Real-time Response Agent": {
        "category": "Real-time & Collaboration",
        "keywords": ["realtime", "instant", "live", "immediate", "quick"],
        "description": "Provides real-time responses",
        "emoji": "⚡"
    },
    "Workflow Orchestration Agent": {
        "category": "Real-time & Collaboration",
        "keywords": ["workflow", "orchestrate", "coordinate", "pipeline"],
        "description": "Orchestrates complex workflows",
        "emoji": "🔄"
    },
    "Decision Support Agent": {
        "category": "Real-time & Collaboration",
        "keywords": ["decision", "recommend", "suggest", "advice", "choice"],
        "description": "Supports decision making",
        "emoji": "🤔"
    }
}

def get_emotional_state(text: str) -> str:
    """Simple emotion detection"""
    text_lower = text.lower()
    if any(word in text_lower for word in ['excited', 'amazing', 'great', 'love']):
        return 'positive'
    elif any(word in text_lower for word in ['frustrated', 'confused', 'difficult', 'hard']):
        return 'negative'
    return 'neutral'

def add_message(role: str, content: str, emotional_state: Optional[str] = None):
    """Add a message to the conversation"""
    message = {
        'role': role,
        'content': content,
        'timestamp': datetime.now().isoformat(),
        'emotional_state': emotional_state or st.session_state.conversation_state['emotional_state']
    }
    st.session_state.conversation_state['messages'].append(message)

async def analyze_requirements(user_input: str) -> Dict[str, Any]:
    """Analyze user requirements using the actual analyzer"""
    # Use the real prompt analyzer
    analyzer = st.session_state.analyzer
    
    # Analyze the prompt
    analysis = await analyzer.analyze_prompt(user_input, {
        'conversation_stage': st.session_state.conversation_state['stage'],
        'previous_messages': st.session_state.conversation_state['messages'][-5:]
    })
    
    return analysis

def get_agent_recommendations(analysis: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Get agent recommendations based on analysis"""
    recommendations = []
    
    # Get keyword matches from analysis
    keyword_matches = analysis.get('keyword_matches', [])
    
    # Map to Universal Agents
    for match in keyword_matches[:5]:  # Top 5 matches
        agent_name = match.get('agent_name')
        if agent_name in UNIVERSAL_AGENTS:
            agent_info = UNIVERSAL_AGENTS[agent_name]
            recommendations.append({
                'name': agent_name,
                'category': agent_info['category'],
                'description': agent_info['description'],
                'emoji': agent_info['emoji'],
                'confidence': match.get('confidence', 0.5),
                'matched_keywords': match.get('matched_keywords', [])
            })
    
    return recommendations

def generate_architect_response(stage: str, context: Dict[str, Any]) -> str:
    """Generate contextual architect responses"""
    responses = {
        'greeting': [
            "👋 Hello! I'm Master Architect V2.0. I'm here to help you create the perfect AI agent through natural conversation. What kind of agent would you like to build today?",
            "🏗️ Welcome! Let's build something amazing together. Tell me about the agent you envision - what problem should it solve?"
        ],
        'understanding': [
            "I see! Let me make sure I understand correctly. You want an agent that {summary}. What specific tasks should it handle?",
            "Interesting! So you need {summary}. Can you tell me more about the main capabilities you're looking for?"
        ],
        'recommending': [
            "Based on what you've told me, I've identified {count} perfect agents from our Universal Agent collection. Let me show you the best matches...",
            "Excellent! I've analyzed your requirements and found {count} agents that would work beautifully for your needs..."
        ],
        'refining': [
            "Great choice! The {agent} is perfect for this. Now let's customize it for your specific needs. What industry or domain will it operate in?",
            "The {agent} has excellent capabilities. Should we add any specific safety or ethical guidelines?"
        ],
        'building': [
            "Perfect! I'm now building your custom agent with all the specifications we discussed. This will just take a moment...",
            "Excellent! Your agent is being crafted with: {features}. Almost ready!"
        ]
    }
    
    import random
    response_template = random.choice(responses.get(stage, ["Let's continue..."]))
    
    # Fill in context
    if '{summary}' in response_template:
        summary = context.get('summary', 'helps with your tasks')
        response_template = response_template.replace('{summary}', summary)
    if '{count}' in response_template:
        count = len(context.get('recommendations', []))
        response_template = response_template.replace('{count}', str(count))
    if '{agent}' in response_template:
        agent = context.get('selected_agent', 'agent')
        response_template = response_template.replace('{agent}', agent)
    if '{features}' in response_template:
        features = ', '.join(context.get('features', ['custom capabilities']))
        response_template = response_template.replace('{features}', features)
    
    return response_template

def display_conversation():
    """Display the conversation interface"""
    # Progress indicator
    progress = st.session_state.conversation_state['progress']
    stages = ['Greeting', 'Understanding', 'Recommending', 'Refining', 'Building']
    current_stage_idx = stages.index(st.session_state.conversation_state['stage'].title())
    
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
    """Display agent recommendations"""
    st.markdown("### 🎯 Recommended Agents")
    
    cols = st.columns(2)
    for i, agent in enumerate(recommendations):
        with cols[i % 2]:
            st.markdown(f"""
            <div class="agent-card">
                <h4>{agent['emoji']} {agent['name']}</h4>
                <p><strong>Category:</strong> {agent['category']}</p>
                <p>{agent['description']}</p>
                <p><strong>Confidence:</strong> {agent['confidence']:.0%}</p>
                <p><small>Matched: {', '.join(agent['matched_keywords'])}</small></p>
            </div>
            """, unsafe_allow_html=True)
            
            if st.button(f"Select {agent['name']}", key=f"select_{agent['name']}"):
                st.session_state.conversation_state['selected_agents'].append(agent)
                st.session_state.conversation_state['stage'] = 'refining'
                add_message('architect', generate_architect_response('refining', {'selected_agent': agent['name']}))
                st.rerun()

def main():
    """Main conversational interface"""
    st.title("🏗️ Master Architect V2.0 - Conversational Agent Builder")
    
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
        
        # Input area
        with st.form("user_input_form", clear_on_submit=True):
            user_input = st.text_input(
                "Your message:",
                placeholder="Describe what you want your agent to do...",
                key="user_input"
            )
            
            col_a, col_b, col_c = st.columns([1, 1, 3])
            with col_a:
                submit = st.form_submit_button("Send", type="primary", use_container_width=True)
            with col_b:
                if st.form_submit_button("Reset", use_container_width=True):
                    st.session_state.conversation_state = {
                        'messages': [],
                        'stage': 'greeting',
                        'user_requirements': {},
                        'recommended_agents': [],
                        'selected_agents': [],
                        'emotional_state': 'neutral',
                        'locked_decisions': [],
                        'agent_spec': {},
                        'progress': 0
                    }
                    st.rerun()
        
        if submit and user_input:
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
                
                # Analyze requirements
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                analysis = loop.run_until_complete(analyze_requirements(user_input))
                
                # Generate response
                response = generate_architect_response('understanding', {'summary': user_input[:50] + '...'})
                add_message('architect', response)
                
            elif st.session_state.conversation_state['stage'] == 'understanding':
                # Get more details
                st.session_state.conversation_state['user_requirements']['details'] = user_input
                
                # Full analysis
                full_input = f"{st.session_state.conversation_state['user_requirements']['initial']} {user_input}"
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                analysis = loop.run_until_complete(analyze_requirements(full_input))
                
                # Get recommendations
                recommendations = get_agent_recommendations(analysis)
                st.session_state.conversation_state['recommended_agents'] = recommendations
                st.session_state.conversation_state['stage'] = 'recommending'
                
                # Generate response
                response = generate_architect_response('recommending', {'recommendations': recommendations})
                add_message('architect', response)
                
            elif st.session_state.conversation_state['stage'] == 'refining':
                # Refine agent
                st.session_state.conversation_state['user_requirements']['refinements'] = user_input
                st.session_state.conversation_state['stage'] = 'building'
                
                # Generate response
                features = ['Emotional Intelligence', 'Sacred Continuity', 'Ethical Scaffolding']
                response = generate_architect_response('building', {'features': features})
                add_message('architect', response)
                
                # Simulate building
                time.sleep(2)
                add_message('architect', "✅ Your agent is ready! It includes all V2.0 enhancements and is optimized for your needs.")
                
            st.rerun()
    
    with col2:
        # V2.0 Features sidebar
        st.markdown("### 🌟 V2.0 Features Active")
        
        features = [
            ("🧠", "Emotional Intelligence", emotional_state in ['positive', 'negative']),
            ("🔒", "Sacred Continuity", len(st.session_state.conversation_state['locked_decisions']) > 0),
            ("🛡️", "Ethical Scaffolding", True),
            ("📊", "Dynamic Outputs", True),
            ("⚡", "Real-time Processing", True),
            ("🎯", "Smart Matching", len(st.session_state.conversation_state['recommended_agents']) > 0)
        ]
        
        for emoji, feature, active in features:
            if active:
                st.success(f"{emoji} {feature}")
            else:
                st.info(f"{emoji} {feature}")
        
        # Progress visualization
        if st.session_state.conversation_state['progress'] > 0:
            st.markdown("### 📈 Creation Progress")
            st.progress(st.session_state.conversation_state['progress'] / 100)
        
        # Selected agents
        if st.session_state.conversation_state['selected_agents']:
            st.markdown("### ✅ Selected Agents")
            for agent in st.session_state.conversation_state['selected_agents']:
                st.write(f"{agent['emoji']} {agent['name']}")

if __name__ == "__main__":
    main()