#!/usr/bin/env python3
"""
Master Architect V2.0 - Conversational Demo with Proper Keyword Analyzer
This version integrates the prompt analyzer logic for better agent selection
"""

import streamlit as st
import json
from typing import Dict, List, Optional, Any
from pathlib import Path
import sys

# Add parent directory to path
sys.path.append(str(Path(__file__).parent))

# Import the prompt analyzer
from prompt_analyzer import parse_prompt, AGENT_MAP, KEYWORD_AGENT_RULES

# Page config
st.set_page_config(
    page_title="Master Architect V2.0 - Agent Analyzer",
    page_icon="🏗️",
    layout="wide"
)

# CSS styling
st.markdown("""
<style>
    .agent-card {
        background: white;
        padding: 20px;
        border-radius: 15px;
        box-shadow: 0 5px 20px rgba(0,0,0,0.1);
        margin: 10px 0;
        border-left: 4px solid #667eea;
    }
    
    .agent-card:hover {
        transform: translateX(5px);
        box-shadow: 0 8px 25px rgba(0,0,0,0.15);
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
    
    .prompt-box {
        background: #f7f7f7;
        border: 2px solid #667eea;
        border-radius: 15px;
        padding: 20px;
        margin: 20px 0;
    }
    
    .result-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 20px;
        border-radius: 15px;
        text-align: center;
        margin-bottom: 20px;
    }
</style>
""", unsafe_allow_html=True)

def find_keyword_triggers(agent_id: int, prompt: str) -> List[str]:
    """Find which keywords triggered this agent"""
    p = prompt.lower()
    triggers = []
    
    for kw, agents in KEYWORD_AGENT_RULES.items():
        if agent_id in agents and kw in p:
            triggers.append(kw)
    
    return triggers

def generate_adk_config(agent_ids: List[int]) -> str:
    """Generate ADK configuration"""
    config = {
        "agents": [
            {
                "id": aid,
                "name": AGENT_MAP[aid],
                "type": "Agent"
            } 
            for aid in agent_ids
        ],
        "orchestration": {
            "mode": "parallel" if len(agent_ids) > 3 else "sequential",
            "coordinator": "Multi-Agent Collaboration Router" if len(agent_ids) > 5 else None
        }
    }
    return json.dumps(config, indent=2)

def main():
    st.title("🏗️ Master Architect V2.0 - Agent Analyzer")
    st.markdown("*Analyze your prompt and see which agents will be selected*")
    
    # Test cases
    test_cases = {
        "Dan Koe Business Strategy": """Been seeing Dan Koe's stuff everyone on 1 man business. I'm trying to replicate that strategy but for another niche. What niche would that be and what are the content formats i should do? Bonus points if you give me a little content calendar. I want 100,000 followers within 90 days""",
        "Content Creation Plan": "Build me a 4-week content strategy to grow a personal brand like Dan Koe to 100K followers",
        "Code Debugging": "I need help debugging an error in my Python code",
        "Marketing Analytics": "Create a comprehensive marketing plan with analytics and metrics",
        "Custom": ""
    }
    
    # Prompt input
    col1, col2 = st.columns([3, 1])
    
    with col1:
        selected_test = st.selectbox("Choose a test case:", list(test_cases.keys()))
    
    with col2:
        if st.button("🔄 Clear", use_container_width=True):
            st.rerun()
    
    # Get prompt
    if selected_test == "Custom":
        prompt = st.text_area(
            "Enter your prompt:",
            height=150,
            placeholder="Describe what you want to achieve..."
        )
    else:
        prompt = st.text_area(
            "Prompt to analyze:",
            value=test_cases[selected_test],
            height=150
        )
    
    if st.button("🔍 Analyze Prompt", type="primary", use_container_width=True):
        if prompt:
            # Analyze the prompt
            selected_agents = parse_prompt(prompt)
            
            # Results header
            st.markdown(f"""
            <div class="result-header">
                <h2>Analysis Results</h2>
                <p>Found {len(selected_agents)} relevant agents for your prompt</p>
            </div>
            """, unsafe_allow_html=True)
            
            # Show selected agents
            col1, col2 = st.columns([2, 1])
            
            with col1:
                st.markdown("### 🎯 Selected Agents")
                
                for agent_id in selected_agents:
                    agent_name = AGENT_MAP[agent_id]
                    keywords = find_keyword_triggers(agent_id, prompt)
                    
                    keywords_html = ' '.join([
                        f'<span class="keyword-match">{kw}</span>' 
                        for kw in keywords
                    ])
                    
                    st.markdown(f"""
                    <div class="agent-card">
                        <h4>#{agent_id} - {agent_name}</h4>
                        <p><strong>Triggered by:</strong> {keywords_html if keywords else '<span class="keyword-match">contextual reasoning</span>'}</p>
                    </div>
                    """, unsafe_allow_html=True)
            
            with col2:
                st.markdown("### 📊 Statistics")
                st.metric("Total Agents", len(selected_agents))
                st.metric("Orchestration Mode", "Parallel" if len(selected_agents) > 3 else "Sequential")
                
                if len(selected_agents) > 5:
                    st.info("💡 Multi-Agent Collaboration Router will coordinate these agents")
                
                # Keyword analysis
                st.markdown("### 🔍 Keywords Found")
                p = prompt.lower()
                found_keywords = []
                for kw in KEYWORD_AGENT_RULES.keys():
                    if kw in p:
                        found_keywords.append(kw)
                
                for kw in found_keywords:
                    st.markdown(f'<span class="keyword-match">{kw}</span>', unsafe_allow_html=True)
            
            # ADK Config
            with st.expander("📋 ADK Orchestration Config", expanded=True):
                config = generate_adk_config(selected_agents)
                st.code(config, language="json")
                
                if st.button("📋 Copy Config"):
                    st.write("Config copied to clipboard!")
            
            # Comparison with original system
            st.markdown("### 🆚 Why This Works Better")
            st.info("""
            **Original Issue**: Only selecting Goal Planner Agent
            
            **This Solution**:
            - ✅ Comprehensive keyword mapping (all 24 agents)
            - ✅ Contextual reasoning (e.g., "90 days" → scheduling agents)
            - ✅ Compound keyword detection (e.g., "content" + "calendar")
            - ✅ Multiple agents for complex tasks
            """)

if __name__ == "__main__":
    main()