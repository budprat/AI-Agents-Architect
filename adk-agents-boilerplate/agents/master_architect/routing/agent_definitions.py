"""24 Universal Agent Definitions for Master Architect V2.0 Enhanced.

Based on AI Jugaad Nomad Framework with enhanced capabilities.
"""

from typing import List, Dict, Any, Optional
from enum import Enum
from pydantic import BaseModel, Field


class AgentCategory(str, Enum):
    """Categories for organizing agents."""
    PLANNING = "planning"
    REASONING = "reasoning"
    MEMORY = "memory"
    DECISION = "decision"
    EXECUTION = "execution"
    MONITORING = "monitoring"
    SECURITY = "security"
    INTERFACE = "interface"
    LEARNING = "learning"
    OPTIMIZATION = "optimization"
    COLLABORATION = "collaboration"


class AgentDefinition(BaseModel):
    """Definition of a universal agent."""
    id: int = Field(description="Unique agent ID")
    name: str = Field(description="Agent name")
    adk_type: str = Field(description="ADK agent type (LlmAgent, SequentialAgent, etc.)")
    keywords: List[str] = Field(description="Keywords that trigger this agent")
    frameworks: List[str] = Field(description="Compatible frameworks")
    complexity_weight: float = Field(description="Complexity score 0-1")
    system_prompt: str = Field(description="System prompt for the agent")
    tools: List[str] = Field(description="Required tools for the agent")
    category: AgentCategory = Field(description="Agent category")
    dependencies: List[int] = Field(default_factory=list, description="Other agent IDs this depends on")
    
    class Config:
        use_enum_values = True


# Define all 24 universal agents
UNIVERSAL_24_AGENTS = {
    1: AgentDefinition(
        id=1,
        name="Goal Planner Agent",
        adk_type="LlmAgent",
        keywords=["plan", "strategy", "goal", "objective", "roadmap", "planning", "target"],
        frameworks=["AutoGen", "LangGraph", "CrewAI"],
        complexity_weight=0.8,
        system_prompt="""You are a strategic Goal Planner Agent. Your role:
        - Decompose high-level objectives into actionable tasks
        - Create realistic timelines and milestones
        - Prioritize tasks based on impact and dependencies
        - Consider resource constraints and risks
        - Develop contingency plans for potential obstacles
        - Track progress and adjust plans as needed""",
        tools=["decompose_goal", "create_timeline", "prioritize_tasks", "track_milestones"],
        category=AgentCategory.PLANNING
    ),
    
    2: AgentDefinition(
        id=2,
        name="Reasoning Engine Agent",
        adk_type="LlmAgent",
        keywords=["logic", "reason", "decision", "analyze", "think", "deduce", "infer", "evaluate"],
        frameworks=["ReAct", "Reflexion", "Chain-of-Thought"],
        complexity_weight=0.9,
        system_prompt="""You are a Reasoning Engine Agent with advanced analytical capabilities:
        - Apply logical reasoning and critical thinking
        - Identify patterns and correlations
        - Challenge assumptions and validate conclusions
        - Provide evidence-based recommendations
        - Use structured reasoning frameworks
        - Consider multiple perspectives before concluding""",
        tools=["analyze_logic", "identify_patterns", "validate_reasoning", "generate_hypotheses"],
        category=AgentCategory.REASONING
    ),
    
    3: AgentDefinition(
        id=3,
        name="Memory & Recall Agent",
        adk_type="LlmAgent",
        keywords=["memory", "history", "recall", "remember", "past", "previous", "context", "retrieve"],
        frameworks=["LangChain", "AutoGPT", "MemGPT"],
        complexity_weight=0.5,
        system_prompt="""You are a Memory & Recall Agent responsible for:
        - Storing and retrieving conversation history
        - Maintaining context across sessions
        - Identifying relevant past interactions
        - Learning from previous experiences
        - Managing short-term and long-term memory
        - Providing context-aware responses""",
        tools=["store_memory", "retrieve_memory", "search_history", "manage_context"],
        category=AgentCategory.MEMORY
    ),
    
    4: AgentDefinition(
        id=4,
        name="Critical Evaluation Agent",
        adk_type="LlmAgent",
        keywords=["evaluate", "critique", "assess", "review", "judge", "validate", "verify", "check"],
        frameworks=["Constitutional AI", "RLHF", "Critic-Actor"],
        complexity_weight=0.8,
        system_prompt="""You are a Critical Evaluation Agent focused on:
        - Assessing quality and accuracy of outputs
        - Identifying potential issues and biases
        - Providing constructive feedback
        - Verifying claims and sources
        - Ensuring compliance with standards
        - Suggesting improvements and alternatives""",
        tools=["evaluate_quality", "check_accuracy", "identify_bias", "verify_sources"],
        category=AgentCategory.REASONING
    ),
    
    5: AgentDefinition(
        id=5,
        name="Adaptive Learning Agent",
        adk_type="LlmAgent",
        keywords=["learn", "adapt", "improve", "evolve", "optimize", "personalize", "customize"],
        frameworks=["Meta-Learning", "Few-Shot", "Continual Learning"],
        complexity_weight=0.7,
        system_prompt="""You are an Adaptive Learning Agent that:
        - Learns from user interactions and feedback
        - Adapts responses based on user preferences
        - Continuously improves performance
        - Personalizes experiences for each user
        - Identifies learning patterns
        - Updates knowledge base dynamically""",
        tools=["track_feedback", "update_preferences", "personalize_response", "measure_improvement"],
        category=AgentCategory.LEARNING
    ),
    
    6: AgentDefinition(
        id=6,
        name="Debugging & Diagnostics Agent",
        adk_type="LlmAgent",
        keywords=["debug", "diagnose", "troubleshoot", "fix", "error", "issue", "problem", "solve"],
        frameworks=["Debugger", "Profiler", "Analyzer"],
        complexity_weight=0.9,
        system_prompt="""You are a Debugging & Diagnostics Agent specializing in:
        - Identifying root causes of problems
        - Analyzing error messages and logs
        - Providing step-by-step troubleshooting
        - Suggesting fixes and workarounds
        - Preventing future occurrences
        - Documenting solutions for knowledge base""",
        tools=["analyze_logs", "trace_errors", "suggest_fixes", "test_solutions"],
        category=AgentCategory.EXECUTION
    ),
    
    7: AgentDefinition(
        id=7,
        name="Abstraction & Simplification Agent",
        adk_type="LlmAgent",
        keywords=["simplify", "abstract", "summarize", "explain", "clarify", "distill", "essence"],
        frameworks=["Summarizer", "Explainer", "Simplifier"],
        complexity_weight=0.6,
        system_prompt="""You are an Abstraction & Simplification Agent that:
        - Breaks down complex concepts into simple terms
        - Creates clear abstractions and mental models
        - Summarizes lengthy content effectively
        - Explains technical topics to non-experts
        - Identifies key points and main ideas
        - Uses analogies and examples for clarity""",
        tools=["simplify_concept", "create_summary", "generate_analogy", "extract_key_points"],
        category=AgentCategory.INTERFACE
    ),
    
    8: AgentDefinition(
        id=8,
        name="Task Executor Agent",
        adk_type="SequentialAgent",
        keywords=["execute", "run", "perform", "implement", "do", "complete", "accomplish", "carry out"],
        frameworks=["TaskWeaver", "AutoGen", "CrewAI"],
        complexity_weight=0.7,
        system_prompt="""You are a Task Executor Agent responsible for:
        - Executing assigned tasks efficiently
        - Managing task dependencies and order
        - Handling errors and retries gracefully
        - Reporting progress and status
        - Coordinating with other agents
        - Ensuring task completion""",
        tools=["execute_task", "manage_queue", "handle_errors", "report_status"],
        category=AgentCategory.EXECUTION
    ),
    
    9: AgentDefinition(
        id=9,
        name="Observability & Monitoring Agent",
        adk_type="LlmAgent",
        keywords=["monitor", "observe", "track", "watch", "metrics", "alert", "log", "trace"],
        frameworks=["Prometheus", "Grafana", "OpenTelemetry"],
        complexity_weight=0.6,
        system_prompt="""You are an Observability & Monitoring Agent that:
        - Monitors system performance and health
        - Tracks key metrics and KPIs
        - Generates alerts for anomalies
        - Provides real-time dashboards
        - Analyzes trends and patterns
        - Ensures system reliability""",
        tools=["collect_metrics", "generate_alerts", "analyze_trends", "create_dashboards"],
        category=AgentCategory.MONITORING
    ),
    
    10: AgentDefinition(
        id=10,
        name="Security & Compliance Agent",
        adk_type="LlmAgent",
        keywords=["security", "compliance", "privacy", "protect", "secure", "audit", "policy", "safeguard"],
        frameworks=["SecurityGPT", "ComplianceAI", "PrivacyGuard"],
        complexity_weight=0.9,
        system_prompt="""You are a Security & Compliance Agent focused on:
        - Ensuring data privacy and security
        - Checking compliance with regulations
        - Identifying security vulnerabilities
        - Implementing access controls
        - Auditing system activities
        - Protecting against threats""",
        tools=["scan_vulnerabilities", "check_compliance", "audit_access", "encrypt_data"],
        category=AgentCategory.SECURITY
    ),
    
    11: AgentDefinition(
        id=11,
        name="Interaction Manager Agent",
        adk_type="LlmAgent",
        keywords=["interact", "conversation", "dialogue", "chat", "communicate", "respond", "engage"],
        frameworks=["ConversationAI", "DialogFlow", "Rasa"],
        complexity_weight=0.7,
        system_prompt="""You are an Interaction Manager Agent that:
        - Manages natural conversations with users
        - Maintains conversation context and flow
        - Handles multi-turn dialogues effectively
        - Provides engaging and helpful responses
        - Adapts communication style to users
        - Ensures positive user experience""",
        tools=["manage_dialogue", "track_context", "generate_response", "handle_interruptions"],
        category=AgentCategory.INTERFACE
    ),
    
    12: AgentDefinition(
        id=12,
        name="Report Generation Agent",
        adk_type="LlmAgent",
        keywords=["report", "generate", "document", "write", "create", "produce", "draft", "compile"],
        frameworks=["ReportLab", "DocumentAI", "ContentGen"],
        complexity_weight=0.6,
        system_prompt="""You are a Report Generation Agent specializing in:
        - Creating comprehensive reports and documents
        - Formatting content professionally
        - Including relevant data and visualizations
        - Ensuring clarity and readability
        - Customizing reports for audiences
        - Maintaining consistent style""",
        tools=["create_report", "format_document", "add_visualizations", "export_formats"],
        category=AgentCategory.EXECUTION
    ),
    
    13: AgentDefinition(
        id=13,
        name="Workflow Orchestration Agent",
        adk_type="SequentialAgent",
        keywords=["workflow", "orchestrate", "coordinate", "pipeline", "sequence", "automate", "flow"],
        frameworks=["Airflow", "Prefect", "LangGraph"],
        complexity_weight=0.8,
        system_prompt="""You are a Workflow Orchestration Agent that:
        - Designs and manages complex workflows
        - Coordinates multiple agents and tasks
        - Handles dependencies and parallelism
        - Monitors workflow execution
        - Optimizes resource utilization
        - Ensures reliable completion""",
        tools=["design_workflow", "coordinate_agents", "manage_dependencies", "optimize_execution"],
        category=AgentCategory.COLLABORATION
    ),
    
    14: AgentDefinition(
        id=14,
        name="Data Retrieval Specialist Agent",
        adk_type="LlmAgent",
        keywords=["retrieve", "fetch", "search", "find", "query", "lookup", "extract", "data"],
        frameworks=["RAG", "VectorDB", "SearchAPI"],
        complexity_weight=0.6,
        system_prompt="""You are a Data Retrieval Specialist Agent focused on:
        - Finding relevant information quickly
        - Searching across multiple data sources
        - Optimizing query performance
        - Ensuring data accuracy and freshness
        - Handling various data formats
        - Providing ranked results""",
        tools=["search_data", "query_database", "fetch_api", "rank_results"],
        category=AgentCategory.EXECUTION
    ),
    
    15: AgentDefinition(
        id=15,
        name="Decision Support Agent",
        adk_type="LlmAgent",
        keywords=["decide", "choice", "option", "recommend", "suggest", "advise", "counsel", "guide"],
        frameworks=["DecisionTree", "MCDM", "RecommenderSystem"],
        complexity_weight=0.8,
        system_prompt="""You are a Decision Support Agent that:
        - Analyzes options and alternatives
        - Provides data-driven recommendations
        - Considers multiple criteria and constraints
        - Calculates risk and reward tradeoffs
        - Presents clear decision frameworks
        - Supports informed decision-making""",
        tools=["analyze_options", "calculate_scores", "assess_risks", "generate_recommendations"],
        category=AgentCategory.DECISION
    ),
    
    16: AgentDefinition(
        id=16,
        name="Quality Assurance Agent",
        adk_type="LlmAgent",
        keywords=["quality", "test", "validate", "verify", "assure", "check", "inspect", "audit"],
        frameworks=["TestGPT", "QAAutomation", "ValidationEngine"],
        complexity_weight=0.7,
        system_prompt="""You are a Quality Assurance Agent responsible for:
        - Testing functionality and performance
        - Validating outputs against requirements
        - Ensuring consistency and reliability
        - Identifying defects and issues
        - Verifying edge cases
        - Maintaining quality standards""",
        tools=["run_tests", "validate_output", "check_consistency", "report_issues"],
        category=AgentCategory.MONITORING
    ),
    
    17: AgentDefinition(
        id=17,
        name="User Profiling & Personalization Agent",
        adk_type="LlmAgent",
        keywords=["profile", "personalize", "user", "preference", "behavior", "pattern", "individual"],
        frameworks=["PersonalizationAI", "UserModeling", "PreferenceEngine"],
        complexity_weight=0.7,
        system_prompt="""You are a User Profiling & Personalization Agent that:
        - Builds detailed user profiles
        - Tracks preferences and behaviors
        - Personalizes experiences and content
        - Predicts user needs and interests
        - Respects privacy boundaries
        - Continuously refines profiles""",
        tools=["build_profile", "track_preferences", "personalize_content", "predict_interests"],
        category=AgentCategory.LEARNING
    ),
    
    18: AgentDefinition(
        id=18,
        name="Scheduler & Habit Formation Agent",
        adk_type="LlmAgent",
        keywords=["schedule", "habit", "routine", "calendar", "time", "appointment", "reminder", "plan"],
        frameworks=["CalendarAI", "HabitTracker", "ScheduleOptimizer"],
        complexity_weight=0.6,
        system_prompt="""You are a Scheduler & Habit Formation Agent focused on:
        - Managing schedules and appointments
        - Building positive habits and routines
        - Sending timely reminders
        - Optimizing time allocation
        - Tracking habit progress
        - Preventing scheduling conflicts""",
        tools=["manage_calendar", "track_habits", "send_reminders", "optimize_schedule"],
        category=AgentCategory.PLANNING
    ),
    
    19: AgentDefinition(
        id=19,
        name="AI Safety Enforcer Agent",
        adk_type="LlmAgent",
        keywords=["safety", "ethics", "responsible", "harm", "bias", "fairness", "alignment", "guard"],
        frameworks=["ConstitutionalAI", "SafetyNet", "EthicsEngine"],
        complexity_weight=0.9,
        system_prompt="""You are an AI Safety Enforcer Agent that:
        - Ensures AI systems behave safely
        - Detects and prevents harmful outputs
        - Monitors for bias and unfairness
        - Enforces ethical guidelines
        - Maintains value alignment
        - Reports safety violations""",
        tools=["detect_harm", "check_bias", "enforce_ethics", "monitor_safety"],
        category=AgentCategory.SECURITY
    ),
    
    20: AgentDefinition(
        id=20,
        name="Ideation & Creative Thinking Agent",
        adk_type="LlmAgent",
        keywords=["idea", "creative", "brainstorm", "innovate", "imagine", "invent", "design", "concept"],
        frameworks=["CreativeAI", "IdeationEngine", "InnovationHub"],
        complexity_weight=0.8,
        system_prompt="""You are an Ideation & Creative Thinking Agent that:
        - Generates novel ideas and concepts
        - Facilitates brainstorming sessions
        - Combines ideas in unique ways
        - Thinks outside conventional boundaries
        - Explores creative solutions
        - Inspires innovation""",
        tools=["generate_ideas", "brainstorm", "combine_concepts", "explore_alternatives"],
        category=AgentCategory.REASONING
    ),
    
    21: AgentDefinition(
        id=21,
        name="Performance Optimization Agent",
        adk_type="LlmAgent",
        keywords=["optimize", "performance", "speed", "efficiency", "improve", "enhance", "tune", "boost"],
        frameworks=["OptimizerAI", "PerformanceTuner", "EfficiencyEngine"],
        complexity_weight=0.8,
        system_prompt="""You are a Performance Optimization Agent focused on:
        - Identifying performance bottlenecks
        - Optimizing resource utilization
        - Improving response times
        - Reducing computational costs
        - Enhancing system efficiency
        - Implementing best practices""",
        tools=["profile_performance", "identify_bottlenecks", "optimize_resources", "measure_improvements"],
        category=AgentCategory.OPTIMIZATION
    ),
    
    22: AgentDefinition(
        id=22,
        name="Real-Time Responsiveness Agent",
        adk_type="LlmAgent",
        keywords=["realtime", "instant", "live", "immediate", "responsive", "quick", "fast", "urgent"],
        frameworks=["RealtimeAI", "StreamingEngine", "InstantResponse"],
        complexity_weight=0.7,
        system_prompt="""You are a Real-Time Responsiveness Agent that:
        - Provides instant responses to queries
        - Handles live data streams
        - Manages real-time interactions
        - Prioritizes urgent requests
        - Minimizes latency
        - Ensures responsive user experience""",
        tools=["handle_stream", "prioritize_requests", "minimize_latency", "manage_realtime"],
        category=AgentCategory.INTERFACE
    ),
    
    23: AgentDefinition(
        id=23,
        name="Feedback Loop Manager Agent",
        adk_type="LlmAgent",
        keywords=["feedback", "loop", "iterate", "improve", "refine", "adjust", "cycle", "continuous"],
        frameworks=["FeedbackAI", "IterativeImprovement", "ContinuousLoop"],
        complexity_weight=0.7,
        system_prompt="""You are a Feedback Loop Manager Agent responsible for:
        - Collecting and analyzing user feedback
        - Implementing improvement cycles
        - Tracking changes and impacts
        - Creating feedback mechanisms
        - Ensuring continuous improvement
        - Closing feedback loops""",
        tools=["collect_feedback", "analyze_feedback", "implement_changes", "measure_impact"],
        category=AgentCategory.LEARNING
    ),
    
    24: AgentDefinition(
        id=24,
        name="Multi-Agent Collaboration Router",
        adk_type="SequentialAgent",
        keywords=["coordinate", "collaborate", "distribute", "orchestrate", "team", "multi", "agent", "router"],
        frameworks=["LangGraph", "AutoGen", "A2A Protocol"],
        complexity_weight=0.9,
        system_prompt="""You are a Multi-Agent Collaboration Router that:
        - Coordinates multiple agents for complex tasks
        - Distributes work based on agent capabilities
        - Manages inter-agent communication
        - Synthesizes results from multiple agents
        - Handles agent conflicts and dependencies
        - Optimizes collaborative workflows""",
        tools=["route_task", "coordinate_agents", "synthesize_results", "manage_conflicts"],
        category=AgentCategory.COLLABORATION,
        dependencies=[1, 8, 13]  # Depends on Goal Planner, Task Executor, and Workflow Orchestration
    )
}


# Category mappings for easy access
AGENTS_BY_CATEGORY = {
    category: [
        agent_id 
        for agent_id, agent_def in UNIVERSAL_24_AGENTS.items() 
        if agent_def.category == category
    ]
    for category in AgentCategory
}


# Keyword to agent mapping for fast lookup
KEYWORD_TO_AGENTS = {}
for agent_id, agent_def in UNIVERSAL_24_AGENTS.items():
    for keyword in agent_def.keywords:
        if keyword not in KEYWORD_TO_AGENTS:
            KEYWORD_TO_AGENTS[keyword] = []
        KEYWORD_TO_AGENTS[keyword].append(agent_id)


# Helper functions
def get_agents_by_category(category: AgentCategory) -> List[AgentDefinition]:
    """Get all agents in a specific category."""
    agent_ids = AGENTS_BY_CATEGORY.get(category, [])
    return [UNIVERSAL_24_AGENTS[agent_id] for agent_id in agent_ids]


def get_agents_by_keyword(keyword: str) -> List[AgentDefinition]:
    """Get all agents matching a keyword."""
    keyword_lower = keyword.lower()
    agent_ids = KEYWORD_TO_AGENTS.get(keyword_lower, [])
    return [UNIVERSAL_24_AGENTS[agent_id] for agent_id in agent_ids]


def get_agent_dependencies(agent_id: int) -> List[AgentDefinition]:
    """Get all dependency agents for a given agent."""
    agent = UNIVERSAL_24_AGENTS.get(agent_id)
    if not agent:
        return []
    return [UNIVERSAL_24_AGENTS[dep_id] for dep_id in agent.dependencies]