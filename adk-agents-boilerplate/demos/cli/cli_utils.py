"""
CLI Utilities for Agent Demo
Helper functions for formatting, metrics, and agent management
"""

import json
import time
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Tuple

def format_execution_time(seconds: float) -> str:
    """Format execution time in human-readable format"""
    if seconds < 1:
        return f"{seconds*1000:.0f}ms"
    elif seconds < 60:
        return f"{seconds:.2f}s"
    else:
        minutes = int(seconds // 60)
        secs = seconds % 60
        return f"{minutes}m {secs:.1f}s"

def calculate_performance_stats(metrics: Dict) -> Dict:
    """Calculate performance statistics from metrics"""
    if not metrics:
        return {}
    
    execution_times = [m['execution_time'] for m in metrics.values()]
    success_count = sum(1 for m in metrics.values() if m['status'] == 'success')
    
    return {
        'total_agents': len(metrics),
        'successful_agents': success_count,
        'success_rate': (success_count / len(metrics)) * 100,
        'avg_execution_time': sum(execution_times) / len(execution_times),
        'min_execution_time': min(execution_times),
        'max_execution_time': max(execution_times),
        'total_execution_time': sum(execution_times)
    }

def load_agent_tasks(file_path: Optional[str] = None) -> Dict:
    """Load agent tasks configuration"""
    if not file_path:
        file_path = Path(__file__).parent / "agent_tasks.json"
    
    try:
        with open(file_path, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        return {}

def save_benchmark_results(metrics: Dict, filename: Optional[str] = None) -> str:
    """Save benchmark results to file"""
    if not filename:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"agent_benchmark_{timestamp}.json"
    
    results = {
        'timestamp': datetime.now().isoformat(),
        'metrics': metrics,
        'statistics': calculate_performance_stats(metrics)
    }
    
    with open(filename, 'w') as f:
        json.dump(results, f, indent=2)
    
    return filename

def get_agent_aliases() -> Dict[str, List[str]]:
    """Get all agent aliases mapping"""
    return {
        "Goal Planner Agent": ["calculator", "planner"],
        "Reasoning Engine Agent": ["research_assistant", "reasoner"],
        "Memory & Recall Agent": ["memory"],
        "Critical Evaluation Agent": ["evaluator"],
        "Adaptive Learning Agent": ["learner"],
        "Debugging & Diagnostics Agent": ["debugger"],
        "Abstraction & Simplification Agent": ["code_tutor", "simplifier"],
        "Task Executor Agent": ["translator", "executor"],
        "Observability & Monitoring Agent": ["vision_analyst", "monitor"],
        "Security & Compliance Agent": ["security"],
        "Interaction Manager Agent": ["weather", "interface"],
        "Report Generation Agent": ["reporter"],
        "Workflow Orchestration Agent": ["coordinator", "workflow", "mcp_orchestrator"],
        "Data Retrieval Specialist Agent": ["data_analyst", "web_research", "data"],
        "Decision Support Agent": ["decision"],
        "Quality Assurance Agent": ["qa"],
        "User Profiling & Personalization Agent": ["customer", "user"],
        "Scheduler & Habit Formation Agent": ["scheduler"],
        "AI Safety Enforcer Agent": ["safety"],
        "Ideation & Creative Thinking Agent": ["creative"],
        "Performance Optimization Agent": ["market_analyst", "performance"],
        "Real-Time Responsiveness Agent": ["realtime_assistant", "realtime"],
        "Feedback Loop Manager Agent": ["feedback"],
        "Multi-Agent Collaboration Router": ["router", "collaboration"]
    }

def find_agent_by_name_or_alias(search_term: str) -> Optional[str]:
    """Find agent by exact name or alias"""
    aliases = get_agent_aliases()
    
    # Check exact name match first
    if search_term in aliases:
        return search_term
    
    # Check alias match
    for agent_name, agent_aliases in aliases.items():
        if search_term.lower() in [alias.lower() for alias in agent_aliases]:
            return agent_name
    
    # Check partial name match
    for agent_name in aliases.keys():
        if search_term.lower() in agent_name.lower():
            return agent_name
    
    return None

def get_agent_category(agent_name: str) -> str:
    """Get category for an agent"""
    category_mapping = {
        "Goal Planner Agent": "Planning",
        "Reasoning Engine Agent": "Reasoning",
        "Memory & Recall Agent": "Memory",
        "Critical Evaluation Agent": "Evaluation",
        "Adaptive Learning Agent": "Learning",
        "Debugging & Diagnostics Agent": "Technical",
        "Abstraction & Simplification Agent": "Technical",
        "Task Executor Agent": "Execution",
        "Observability & Monitoring Agent": "Monitoring",
        "Security & Compliance Agent": "Security",
        "Interaction Manager Agent": "Interface",
        "Report Generation Agent": "Output",
        "Workflow Orchestration Agent": "Orchestration",
        "Data Retrieval Specialist Agent": "Data",
        "Decision Support Agent": "Decision",
        "Quality Assurance Agent": "Quality",
        "User Profiling & Personalization Agent": "Personalization",
        "Scheduler & Habit Formation Agent": "Scheduling",
        "AI Safety Enforcer Agent": "Safety",
        "Ideation & Creative Thinking Agent": "Creative",
        "Performance Optimization Agent": "Optimization",
        "Real-Time Responsiveness Agent": "Real-time",
        "Feedback Loop Manager Agent": "Feedback",
        "Multi-Agent Collaboration Router": "Routing"
    }
    return category_mapping.get(agent_name, "Unknown")

def validate_cli_environment() -> Tuple[bool, List[str]]:
    """Validate CLI environment and dependencies"""
    issues = []
    
    # Check for required directories
    required_dirs = [
        "agents/master_architect",
        "agents/master_architect/routing",
        "agents/master_architect/adk_integration"
    ]
    
    for dir_path in required_dirs:
        if not Path(dir_path).exists():
            issues.append(f"Missing directory: {dir_path}")
    
    # Check for required files
    required_files = [
        "agents/master_architect/routing/agent_name_mappings.py",
        "agents/master_architect/adk_integration/agent_factory.py"
    ]
    
    for file_path in required_files:
        if not Path(file_path).exists():
            issues.append(f"Missing file: {file_path}")
    
    return len(issues) == 0, issues

def create_simple_progress_bar(current: int, total: int, width: int = 50) -> str:
    """Create a simple ASCII progress bar"""
    if total == 0:
        return "[]"
    
    progress = current / total
    filled = int(width * progress)
    bar = "=" * filled + "-" * (width - filled)
    percentage = progress * 100
    
    return f"[{bar}] {percentage:.1f}% ({current}/{total})"

def format_agent_info(agent_name: str, include_aliases: bool = True) -> str:
    """Format agent information for display"""
    category = get_agent_category(agent_name)
    info = f"{agent_name} ({category})"
    
    if include_aliases:
        aliases = get_agent_aliases().get(agent_name, [])
        if aliases:
            info += f" - Aliases: {', '.join(aliases)}"
    
    return info

def get_workflow_suggestions(agent_name: str) -> List[str]:
    """Get workflow suggestions for an agent"""
    workflows = {
        "Goal Planner Agent": [
            "Create project roadmap",
            "Break down complex tasks",
            "Prioritize feature backlog"
        ],
        "Data Retrieval Specialist Agent": [
            "Analyze customer behavior",
            "Process financial reports",
            "Query system metrics"
        ],
        "Performance Optimization Agent": [
            "Optimize database queries",
            "Tune system parameters",
            "Improve response times"
        ]
    }
    
    return workflows.get(agent_name, [
        "Execute core agent functions",
        "Process specialized tasks",
        "Generate insights and reports"
    ])

class CLIColors:
    """ANSI color codes for terminal output"""
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'

def colored_text(text: str, color: str) -> str:
    """Apply color to text if not using rich"""
    colors = {
        'header': CLIColors.HEADER,
        'blue': CLIColors.BLUE,
        'cyan': CLIColors.CYAN,
        'green': CLIColors.GREEN,
        'warning': CLIColors.WARNING,
        'fail': CLIColors.FAIL,
        'bold': CLIColors.BOLD
    }
    
    color_code = colors.get(color.lower(), '')
    return f"{color_code}{text}{CLIColors.ENDC}" if color_code else text