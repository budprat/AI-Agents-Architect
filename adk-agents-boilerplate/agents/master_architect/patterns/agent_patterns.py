"""Pre-defined agent patterns for common use cases."""

from typing import Dict, List, Optional
from dataclasses import dataclass, field
from enum import Enum


class AgentType(Enum):
    """ADK agent types."""
    LLM_AGENT = "LlmAgent"
    SEQUENTIAL_AGENT = "SequentialAgent"
    PARALLEL_AGENT = "ParallelAgent"
    LOOP_AGENT = "LoopAgent"
    CUSTOM_BASE_AGENT = "BaseAgent"


@dataclass
class AgentPattern:
    """Defines a reusable agent pattern."""
    name: str
    display_name: str
    description: str
    base_type: AgentType
    category: str
    
    # Pattern-specific configurations
    requires_sub_agents: bool = False
    workflow_stages: List[str] = field(default_factory=list)
    recommended_modules: List[str] = field(default_factory=list)
    required_tools: List[str] = field(default_factory=list)
    
    # Example use cases
    example_uses: List[str] = field(default_factory=list)
    
    # Template configuration
    default_model: str = "gemini-2.0-flash"
    supports_streaming: bool = True
    supports_memory: bool = True
    
    # Code generation hints
    imports_needed: List[str] = field(default_factory=list)
    base_instruction_template: str = ""


class PatternLibrary:
    """Library of pre-defined agent patterns."""
    
    def __init__(self):
        self.patterns = self._initialize_patterns()
    
    def _initialize_patterns(self) -> Dict[str, AgentPattern]:
        """Initialize the pattern library with common patterns."""
        return {
            "simple_conversational": AgentPattern(
                name="simple_conversational",
                display_name="Simple Conversational Agent",
                description="A basic LLM-powered agent for straightforward conversations",
                base_type=AgentType.LLM_AGENT,
                category="basic",
                recommended_modules=["dialogue_tone_manager", "emotional_tone_engine"],
                example_uses=[
                    "Basic chatbot",
                    "FAQ assistant",
                    "Simple Q&A bot"
                ],
                base_instruction_template="You are a helpful assistant that {purpose}."
            ),
            
            "router_dispatcher": AgentPattern(
                name="router_dispatcher",
                display_name="Router/Dispatcher Agent",
                description="Routes requests to specialized sub-agents based on intent",
                base_type=AgentType.LLM_AGENT,
                category="orchestration",
                requires_sub_agents=True,
                recommended_modules=["workflow_orchestration", "analytics_module"],
                example_uses=[
                    "Customer service system",
                    "Multi-department assistant",
                    "Help desk coordinator"
                ],
                base_instruction_template=(
                    "You are a coordinator agent. Analyze user requests and delegate to:\n"
                    "{sub_agent_descriptions}\n"
                    "Use transfer_to_agent when appropriate."
                )
            ),
            
            "sequential_pipeline": AgentPattern(
                name="sequential_pipeline",
                display_name="Sequential Pipeline",
                description="Processes tasks through a series of stages",
                base_type=AgentType.SEQUENTIAL_AGENT,
                category="workflow",
                workflow_stages=["input_validation", "processing", "output_generation"],
                recommended_modules=["data_validation_module", "workflow_orchestration"],
                example_uses=[
                    "Data processing pipeline",
                    "Document analysis workflow",
                    "Multi-step form processor"
                ],
                imports_needed=["from google.adk.agents import SequentialAgent"]
            ),
            
            "parallel_processor": AgentPattern(
                name="parallel_processor",
                display_name="Parallel Processor",
                description="Executes multiple tasks concurrently",
                base_type=AgentType.PARALLEL_AGENT,
                category="workflow",
                recommended_modules=["workflow_orchestration", "analytics_module"],
                example_uses=[
                    "Multi-source data aggregator",
                    "Concurrent API caller",
                    "Parallel analysis system"
                ],
                imports_needed=["from google.adk.agents import ParallelAgent"]
            ),
            
            "research_assistant": AgentPattern(
                name="research_assistant",
                display_name="Research Assistant",
                description="Multi-stage research workflow with search, analysis, and synthesis",
                base_type=AgentType.SEQUENTIAL_AGENT,
                category="specialized",
                workflow_stages=["search", "analyze", "synthesize", "report"],
                recommended_modules=[
                    "web_search_module",
                    "data_validation_module",
                    "citation_module",
                    "memory_module"
                ],
                required_tools=["web_search", "document_analyzer"],
                example_uses=[
                    "Academic research helper",
                    "Market research analyst",
                    "Competitive intelligence"
                ]
            ),
            
            "code_assistant": AgentPattern(
                name="code_assistant",
                display_name="Code Assistant",
                description="Helps with coding tasks using tools and code execution",
                base_type=AgentType.LLM_AGENT,
                category="specialized",
                recommended_modules=[
                    "code_execution_module",
                    "security_module",
                    "data_validation_module"
                ],
                required_tools=["code_executor", "file_manager", "git_tool"],
                example_uses=[
                    "Code review assistant",
                    "Debugging helper",
                    "Code generation tool"
                ],
                supports_streaming=True
            ),
            
            "customer_service": AgentPattern(
                name="customer_service",
                display_name="Customer Service Agent",
                description="Comprehensive customer support system with routing and escalation",
                base_type=AgentType.LLM_AGENT,
                category="business",
                requires_sub_agents=True,
                workflow_stages=["greeting", "issue_identification", "resolution", "followup"],
                recommended_modules=[
                    "emotional_tone_engine",
                    "memory_module",
                    "analytics_module",
                    "escalation_module"
                ],
                example_uses=[
                    "Tech support system",
                    "E-commerce assistant",
                    "Service desk bot"
                ],
                base_instruction_template=(
                    "You are a professional customer service agent. "
                    "Help users with {domain} issues. Be empathetic and solution-focused."
                )
            ),
            
            "data_analyst": AgentPattern(
                name="data_analyst",
                display_name="Data Analysis Agent",
                description="Analyzes data and generates insights",
                base_type=AgentType.LLM_AGENT,
                category="analytical",
                recommended_modules=[
                    "data_validation_module",
                    "visualization_module",
                    "statistical_module"
                ],
                required_tools=["data_processor", "chart_generator", "sql_executor"],
                example_uses=[
                    "Business intelligence",
                    "Data exploration",
                    "Report generation"
                ]
            ),
            
            "creative_writer": AgentPattern(
                name="creative_writer",
                display_name="Creative Writing Assistant",
                description="Helps with creative writing tasks",
                base_type=AgentType.LLM_AGENT,
                category="creative",
                recommended_modules=[
                    "worldbuilding_continuity",
                    "subplot_manager",
                    "emotional_tone_engine",
                    "character_development"
                ],
                example_uses=[
                    "Story writing assistant",
                    "Content creator",
                    "Narrative designer"
                ],
                supports_memory=True
            ),
            
            "loop_processor": AgentPattern(
                name="loop_processor",
                display_name="Iterative Processor",
                description="Repeatedly processes data until conditions are met",
                base_type=AgentType.LOOP_AGENT,
                category="workflow",
                recommended_modules=["workflow_orchestration", "conditional_logic"],
                example_uses=[
                    "Iterative refinement",
                    "Quality checker",
                    "Optimization loop"
                ],
                imports_needed=["from google.adk.agents import LoopAgent"]
            )
        }
    
    def get_pattern(self, name: str) -> Optional[AgentPattern]:
        """Get a specific pattern by name."""
        return self.patterns.get(name)
    
    def get_patterns_by_category(self, category: str) -> List[AgentPattern]:
        """Get all patterns in a category."""
        return [p for p in self.patterns.values() if p.category == category]
    
    def get_patterns_by_type(self, agent_type: AgentType) -> List[AgentPattern]:
        """Get all patterns using a specific agent type."""
        return [p for p in self.patterns.values() if p.base_type == agent_type]
    
    def list_categories(self) -> List[str]:
        """List all available categories."""
        return list(set(p.category for p in self.patterns.values()))
    
    def search_patterns(self, query: str) -> List[AgentPattern]:
        """Search patterns by name, description, or use cases."""
        query_lower = query.lower()
        results = []
        
        for pattern in self.patterns.values():
            if (query_lower in pattern.name.lower() or
                query_lower in pattern.display_name.lower() or
                query_lower in pattern.description.lower() or
                any(query_lower in use.lower() for use in pattern.example_uses)):
                results.append(pattern)
        
        return results