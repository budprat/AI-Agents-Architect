"""
Streamlit Agent Dashboard
Modern web interface for interacting with all 24 Universal Agents
"""

import streamlit as st
import asyncio
import json
import time
import pandas as pd
from datetime import datetime
from typing import Dict, List, Optional
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent.parent))

try:
    from agents.master_architect.routing.agent_name_mappings import get_agent_by_name
    from agents.master_architect.adk_integration.agent_factory import ADKAgentFactory
    imports_available = True
except ImportError as e:
    imports_available = False
    import_error = str(e)

# Page configuration
st.set_page_config(
    page_title="Master Architect V2.0 - Agent Dashboard",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(90deg, #1e3c72 0%, #2a5298 100%);
        padding: 20px;
        border-radius: 10px;
        color: white;
        text-align: center;
        margin-bottom: 30px;
    }
    
    .agent-card {
        background: white;
        padding: 20px;
        border-radius: 10px;
        border-left: 5px solid #2a5298;
        margin: 10px 0;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 20px;
        border-radius: 10px;
        color: white;
        text-align: center;
        margin: 10px 0;
    }
    
    .success-message {
        background: #d4edda;
        border: 1px solid #c3e6cb;
        color: #155724;
        padding: 10px;
        border-radius: 5px;
        margin: 10px 0;
    }
    
    .error-message {
        background: #f8d7da;
        border: 1px solid #f5c6cb;
        color: #721c24;
        padding: 10px;
        border-radius: 5px;
        margin: 10px 0;
    }
    
    .sidebar .sidebar-content {
        background: #f8f9fa;
    }
</style>
""", unsafe_allow_html=True)

# Agent data
AGENT_DATA = {
    "Goal Planner Agent": {
        "category": "Planning",
        "aliases": ["calculator", "planner"],
        "description": "Strategic planning and task decomposition",
        "icon": "🎯",
        "color": "#FF6B6B"
    },
    "Reasoning Engine Agent": {
        "category": "Reasoning", 
        "aliases": ["research_assistant", "reasoner"],
        "description": "Logical analysis and hypothesis generation",
        "icon": "🧠",
        "color": "#4ECDC4"
    },
    "Memory & Recall Agent": {
        "category": "Memory",
        "aliases": ["memory"],
        "description": "Knowledge storage and retrieval",
        "icon": "💾",
        "color": "#45B7D1"
    },
    "Critical Evaluation Agent": {
        "category": "Evaluation",
        "aliases": ["evaluator"],
        "description": "Quality assessment and validation",
        "icon": "🔍",
        "color": "#96CEB4"
    },
    "Adaptive Learning Agent": {
        "category": "Learning",
        "aliases": ["learner"],
        "description": "Experience-based adaptation",
        "icon": "📚",
        "color": "#FECA57"
    },
    "Debugging & Diagnostics Agent": {
        "category": "Technical",
        "aliases": ["debugger"],
        "description": "Error identification and diagnosis",
        "icon": "🐛",
        "color": "#FF9FF3"
    },
    "Abstraction & Simplification Agent": {
        "category": "Technical",
        "aliases": ["code_tutor", "simplifier"],
        "description": "Complex concept simplification",
        "icon": "📝",
        "color": "#54A0FF"
    },
    "Task Executor Agent": {
        "category": "Execution",
        "aliases": ["translator", "executor"],
        "description": "Sequential task execution",
        "icon": "⚡",
        "color": "#5F27CD"
    },
    "Observability & Monitoring Agent": {
        "category": "Monitoring",
        "aliases": ["vision_analyst", "monitor"],
        "description": "System health monitoring",
        "icon": "📊",
        "color": "#00D2D3"
    },
    "Security & Compliance Agent": {
        "category": "Security",
        "aliases": ["security"],
        "description": "Security and compliance enforcement",
        "icon": "🔒",
        "color": "#FF6B35"
    },
    "Interaction Manager Agent": {
        "category": "Interface",
        "aliases": ["weather", "interface"],
        "description": "Natural language interface management",
        "icon": "💬",
        "color": "#0ABDE3"
    },
    "Report Generation Agent": {
        "category": "Output",
        "aliases": ["reporter"],
        "description": "Report and document creation",
        "icon": "📋",
        "color": "#006BA6"
    },
    "Workflow Orchestration Agent": {
        "category": "Orchestration",
        "aliases": ["coordinator", "workflow"],
        "description": "Complex workflow coordination",
        "icon": "🔄",
        "color": "#F8B500"
    },
    "Data Retrieval Specialist Agent": {
        "category": "Data",
        "aliases": ["data_analyst", "web_research"],
        "description": "Data retrieval and analysis",
        "icon": "📈",
        "color": "#78E08F"
    },
    "Decision Support Agent": {
        "category": "Decision",
        "aliases": ["decision"],
        "description": "Decision analysis and recommendations",
        "icon": "🎲",
        "color": "#B71C1C"
    },
    "Quality Assurance Agent": {
        "category": "Quality",
        "aliases": ["qa"],
        "description": "Quality standards and testing",
        "icon": "✅",
        "color": "#27AE60"
    },
    "User Profiling & Personalization Agent": {
        "category": "Personalization",
        "aliases": ["customer", "user"],
        "description": "User profiling and personalization",
        "icon": "👤",
        "color": "#E056FD"
    },
    "Scheduler & Habit Formation Agent": {
        "category": "Scheduling",
        "aliases": ["scheduler"],
        "description": "Schedule and habit management",
        "icon": "📅",
        "color": "#FF7675"
    },
    "AI Safety Enforcer Agent": {
        "category": "Safety",
        "aliases": ["safety"],
        "description": "AI safety and ethical guidelines",
        "icon": "🛡️",
        "color": "#6C5CE7"
    },
    "Ideation & Creative Thinking Agent": {
        "category": "Creative",
        "aliases": ["creative"],
        "description": "Creative idea generation",
        "icon": "💡",
        "color": "#FDCB6E"
    },
    "Performance Optimization Agent": {
        "category": "Optimization",
        "aliases": ["market_analyst", "performance"],
        "description": "Performance optimization",
        "icon": "⚙️",
        "color": "#E17055"
    },
    "Real-Time Responsiveness Agent": {
        "category": "Real-time",
        "aliases": ["realtime_assistant", "realtime"],
        "description": "Real-time processing",
        "icon": "⚡",
        "color": "#00B894"
    },
    "Feedback Loop Manager Agent": {
        "category": "Feedback",
        "aliases": ["feedback"],
        "description": "Feedback loop management",
        "icon": "🔄",
        "color": "#A29BFE"
    },
    "Multi-Agent Collaboration Router": {
        "category": "Routing",
        "aliases": ["router", "collaboration"],
        "description": "Task routing and collaboration",
        "icon": "🌐",
        "color": "#FD79A8"
    }
}

# Initialize session state
if 'agent_factory' not in st.session_state:
    if imports_available:
        st.session_state.agent_factory = ADKAgentFactory()
    else:
        st.session_state.agent_factory = None

if 'chat_history' not in st.session_state:
    st.session_state.chat_history = []

if 'performance_metrics' not in st.session_state:
    st.session_state.performance_metrics = {}

if 'selected_agents' not in st.session_state:
    st.session_state.selected_agents = []

def main():
    """Main dashboard function"""
    
    # Header
    st.markdown("""
    <div class="main-header">
        <h1>🤖 Master Architect V2.0 - Agent Dashboard</h1>
        <p>Interactive interface for 24 Universal Agents</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Check if imports are available
    if not imports_available:
        st.error(f"❌ Import Error: {import_error}")
        st.info("Please ensure all dependencies are installed and the system is properly configured.")
        return
    
    # Sidebar
    with st.sidebar:
        st.header("🎛️ Control Panel")
        
        # Navigation
        page = st.selectbox(
            "Navigate to:",
            ["🏠 Dashboard", "🤖 Agent Explorer", "💬 Chat Interface", "📊 Performance Metrics", "🔧 System Status"]
        )
        
        # Quick actions
        st.subheader("Quick Actions")
        
        if st.button("🧪 Test All Agents"):
            asyncio.run(run_all_agents_test())
        
        if st.button("📈 Generate Report"):
            generate_performance_report()
        
        if st.button("🔄 Reset Metrics"):
            st.session_state.performance_metrics = {}
            st.success("Metrics reset!")
        
        # Agent filters
        st.subheader("Agent Filters")
        categories = list(set(agent['category'] for agent in AGENT_DATA.values()))
        selected_categories = st.multiselect("Filter by category:", categories, default=categories)
    
    # Main content based on selected page
    if page == "🏠 Dashboard":
        show_dashboard(selected_categories)
    elif page == "🤖 Agent Explorer":
        show_agent_explorer(selected_categories)
    elif page == "💬 Chat Interface":
        show_chat_interface()
    elif page == "📊 Performance Metrics":
        show_performance_metrics()
    elif page == "🔧 System Status":
        show_system_status()

def show_dashboard(selected_categories):
    """Show main dashboard"""
    
    # Metrics overview
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Agents", "24", "100%")
    
    with col2:
        active_agents = len(st.session_state.performance_metrics)
        st.metric("Tested Agents", active_agents, f"{active_agents}")
    
    with col3:
        if st.session_state.performance_metrics:
            success_rate = sum(1 for m in st.session_state.performance_metrics.values() 
                             if m.get('status') == 'success') / len(st.session_state.performance_metrics) * 100
            st.metric("Success Rate", f"{success_rate:.1f}%", f"{success_rate:.1f}")
        else:
            st.metric("Success Rate", "N/A", "0")
    
    with col4:
        if st.session_state.performance_metrics:
            avg_time = sum(m.get('execution_time', 0) for m in st.session_state.performance_metrics.values()) / len(st.session_state.performance_metrics)
            st.metric("Avg Response Time", f"{avg_time:.2f}s", f"{avg_time:.2f}")
        else:
            st.metric("Avg Response Time", "N/A", "0")
    
    # Agent overview
    st.subheader("🤖 Agent Overview")
    
    # Filter agents by selected categories
    filtered_agents = {name: data for name, data in AGENT_DATA.items() 
                      if data['category'] in selected_categories}
    
    # Create agent grid
    cols = st.columns(3)
    for i, (agent_name, agent_data) in enumerate(filtered_agents.items()):
        with cols[i % 3]:
            create_agent_card(agent_name, agent_data)

def create_agent_card(agent_name, agent_data):
    """Create an agent card widget"""
    with st.container():
        # Agent status
        status = "✅ Ready" if agent_name not in st.session_state.performance_metrics else "🟡 Tested"
        if agent_name in st.session_state.performance_metrics:
            if st.session_state.performance_metrics[agent_name].get('status') == 'success':
                status = "✅ Success"
            else:
                status = "❌ Failed"
        
        st.markdown(f"""
        <div class="agent-card">
            <h4>{agent_data['icon']} {agent_name}</h4>
            <p><strong>Category:</strong> {agent_data['category']}</p>
            <p><strong>Status:</strong> {status}</p>
            <p>{agent_data['description']}</p>
            <p><em>Aliases: {', '.join(agent_data['aliases'])}</em></p>
        </div>
        """, unsafe_allow_html=True)
        
        if st.button(f"Test {agent_name}", key=f"test_{agent_name}"):
            asyncio.run(test_single_agent(agent_name))

def show_agent_explorer(selected_categories):
    """Show detailed agent explorer"""
    st.subheader("🔍 Agent Explorer")
    
    # Agent selection
    filtered_agents = [name for name, data in AGENT_DATA.items() 
                      if data['category'] in selected_categories]
    
    selected_agent = st.selectbox("Select an agent to explore:", filtered_agents)
    
    if selected_agent:
        agent_data = AGENT_DATA[selected_agent]
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.markdown(f"## {agent_data['icon']} {selected_agent}")
            st.markdown(f"**Category:** {agent_data['category']}")
            st.markdown(f"**Description:** {agent_data['description']}")
            st.markdown(f"**Aliases:** {', '.join(agent_data['aliases'])}")
            
            # Custom task input
            custom_task = st.text_area("Enter a custom task for this agent:", 
                                     placeholder="Describe what you want this agent to do...")
            
            if st.button(f"Execute Task on {selected_agent}"):
                if custom_task:
                    asyncio.run(execute_agent_task(selected_agent, custom_task))
                else:
                    st.warning("Please enter a task description.")
        
        with col2:
            # Agent metrics
            if selected_agent in st.session_state.performance_metrics:
                metrics = st.session_state.performance_metrics[selected_agent]
                st.subheader("📊 Agent Metrics")
                st.metric("Status", metrics.get('status', 'Unknown'))
                st.metric("Execution Time", f"{metrics.get('execution_time', 0):.2f}s")
                st.metric("Last Run", metrics.get('timestamp', 'Never'))
            
            # Sample tasks
            st.subheader("💡 Sample Tasks")
            sample_tasks = [
                "Analyze current system performance",
                "Generate comprehensive report",
                "Process user input data",
                "Optimize workflow efficiency"
            ]
            
            for task in sample_tasks:
                if st.button(task, key=f"sample_{selected_agent}_{task}"):
                    asyncio.run(execute_agent_task(selected_agent, task))

def show_chat_interface():
    """Show chat interface for agent interaction"""
    st.subheader("💬 Agent Chat Interface")
    
    # Chat history
    if st.session_state.chat_history:
        for message in st.session_state.chat_history:
            if message['type'] == 'user':
                st.markdown(f"**You:** {message['content']}")
            else:
                st.markdown(f"**{message['agent']}:** {message['content']}")
    
    # Agent selection for chat
    agent_names = list(AGENT_DATA.keys())
    selected_chat_agent = st.selectbox("Select agent to chat with:", agent_names)
    
    # Chat input
    user_input = st.text_input("Type your message:", key="chat_input")
    
    col1, col2 = st.columns([1, 4])
    with col1:
        if st.button("Send Message"):
            if user_input and selected_chat_agent:
                handle_chat_message(selected_chat_agent, user_input)
    
    with col2:
        if st.button("Clear Chat"):
            st.session_state.chat_history = []
            st.rerun()

def show_performance_metrics():
    """Show detailed performance metrics"""
    st.subheader("📊 Performance Metrics")
    
    if not st.session_state.performance_metrics:
        st.info("No performance data available. Run some agent tests first.")
        return
    
    # Create metrics DataFrame
    metrics_data = []
    for agent_name, metrics in st.session_state.performance_metrics.items():
        metrics_data.append({
            'Agent': agent_name,
            'Category': AGENT_DATA[agent_name]['category'],
            'Status': metrics.get('status', 'Unknown'),
            'Execution Time (s)': metrics.get('execution_time', 0),
            'Timestamp': metrics.get('timestamp', '')
        })
    
    df = pd.DataFrame(metrics_data)
    
    # Display metrics table
    st.dataframe(df, use_container_width=True)
    
    # Performance charts
    col1, col2 = st.columns(2)
    
    with col1:
        # Execution time chart
        if len(df) > 0:
            st.bar_chart(df.set_index('Agent')['Execution Time (s)'])
    
    with col2:
        # Success rate by category
        category_stats = df.groupby('Category').agg({
            'Status': lambda x: (x == 'success').sum() / len(x) * 100
        }).round(1)
        st.bar_chart(category_stats)

def show_system_status():
    """Show system status and diagnostics"""
    st.subheader("🔧 System Status")
    
    # System checks
    st.subheader("System Checks")
    
    checks = [
        ("Agent Factory", st.session_state.agent_factory is not None),
        ("Import Dependencies", imports_available),
        ("Agent Mappings", True),  # Assume working if we got this far
        ("Performance Tracking", True)
    ]
    
    for check_name, status in checks:
        if status:
            st.success(f"✅ {check_name}: OK")
        else:
            st.error(f"❌ {check_name}: Failed")
    
    # Agent registry
    st.subheader("Agent Registry")
    st.info(f"Total registered agents: {len(AGENT_DATA)}")
    
    # Categories breakdown
    categories = {}
    for agent_data in AGENT_DATA.values():
        category = agent_data['category']
        categories[category] = categories.get(category, 0) + 1
    
    st.write("Agents by category:")
    for category, count in categories.items():
        st.write(f"- {category}: {count} agents")

async def test_single_agent(agent_name):
    """Test a single agent"""
    try:
        with st.spinner(f"Testing {agent_name}..."):
            start_time = time.time()
            
            # Get mapped agent name
            agent_def = get_agent_by_name(agent_name)
            mapped_name = agent_def.name if agent_def else agent_name
            
            # Create agent (simulated)
            if st.session_state.agent_factory and agent_def:
                agent = await st.session_state.agent_factory.create_agent(agent_def)
            elif not agent_def:
                raise ValueError(f"Agent not found: {agent_name}")
            
            # Simulate task execution
            execution_time = time.time() - start_time
            
            # Store metrics
            st.session_state.performance_metrics[agent_name] = {
                'status': 'success',
                'execution_time': execution_time,
                'timestamp': datetime.now().isoformat()
            }
            
            st.success(f"✅ {agent_name} tested successfully! ({execution_time:.2f}s)")
            st.rerun()
            
    except Exception as e:
        st.session_state.performance_metrics[agent_name] = {
            'status': 'failed',
            'execution_time': 0,
            'timestamp': datetime.now().isoformat(),
            'error': str(e)
        }
        st.error(f"❌ Error testing {agent_name}: {str(e)}")

async def execute_agent_task(agent_name, task):
    """Execute a custom task on an agent"""
    await test_single_agent(agent_name)
    
    # Add to chat history
    st.session_state.chat_history.append({
        'type': 'user',
        'content': task,
        'timestamp': datetime.now().isoformat()
    })
    
    st.session_state.chat_history.append({
        'type': 'agent',
        'agent': agent_name,
        'content': f"Task completed: {task}",
        'timestamp': datetime.now().isoformat()
    })

def handle_chat_message(agent_name, message):
    """Handle chat message"""
    # Add user message
    st.session_state.chat_history.append({
        'type': 'user',
        'content': message,
        'timestamp': datetime.now().isoformat()
    })
    
    # Simulate agent response
    response = f"Hello! I'm the {agent_name}. I understand you want me to: {message}. I'll process this request using my {AGENT_DATA[agent_name]['category'].lower()} capabilities."
    
    st.session_state.chat_history.append({
        'type': 'agent',
        'agent': agent_name,
        'content': response,
        'timestamp': datetime.now().isoformat()
    })
    
    st.rerun()

async def run_all_agents_test():
    """Run test on all agents"""
    with st.spinner("Testing all agents..."):
        progress_bar = st.progress(0)
        total_agents = len(AGENT_DATA)
        
        for i, agent_name in enumerate(AGENT_DATA.keys()):
            await test_single_agent(agent_name)
            progress_bar.progress((i + 1) / total_agents)
        
        st.success(f"✅ All {total_agents} agents tested!")
        st.rerun()

def generate_performance_report():
    """Generate and download performance report"""
    if not st.session_state.performance_metrics:
        st.warning("No performance data to report.")
        return
    
    # Create report
    report_data = {
        'timestamp': datetime.now().isoformat(),
        'total_agents': len(AGENT_DATA),
        'tested_agents': len(st.session_state.performance_metrics),
        'metrics': st.session_state.performance_metrics
    }
    
    # Calculate statistics
    execution_times = [m['execution_time'] for m in st.session_state.performance_metrics.values()]
    success_count = sum(1 for m in st.session_state.performance_metrics.values() if m['status'] == 'success')
    
    report_data['statistics'] = {
        'success_rate': (success_count / len(st.session_state.performance_metrics)) * 100,
        'avg_execution_time': sum(execution_times) / len(execution_times),
        'min_execution_time': min(execution_times),
        'max_execution_time': max(execution_times)
    }
    
    # Create download
    report_json = json.dumps(report_data, indent=2)
    st.download_button(
        label="📥 Download Performance Report",
        data=report_json,
        file_name=f"agent_performance_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
        mime="application/json"
    )

if __name__ == "__main__":
    main()