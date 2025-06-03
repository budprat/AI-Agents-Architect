import sys
from pathlib import Path

# Add project root to path for imports
project_root = Path(__file__).parent.parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from typing import List, Dict, Any, Optional, Tuple
from google.adk.agents import Agent
from agents.base_agent import BaseAgent
from agents.agent_factory import AgentFactory
from common.models import AgentStatus
from tools.tool_registry import ToolRegistry
import logging
import asyncio
import re
from dataclasses import dataclass
from enum import Enum

logger = logging.getLogger(__name__)


class TaskComplexity(Enum):
    SIMPLE = "simple"
    MODERATE = "moderate"
    COMPLEX = "complex"


@dataclass
class TaskAnalysis:
    """Analysis of a task for routing decisions."""
    complexity: TaskComplexity
    required_agents: List[str]
    required_tools: List[str]
    subtasks: List[Dict[str, Any]]
    parallel_capable: bool
    estimated_duration: float  # seconds


class RouterAgent(BaseAgent):
    """
    Advanced router agent inspired by Google's router pattern.
    Intelligently analyzes tasks and routes to appropriate sub-agents.
    """
    
    def __init__(self, sub_agent_names: List[str] = None, **kwargs):
        # Create sub-agents dynamically
        self.sub_agent_instances = []
        self.agent_capabilities = {}
        
        # Default sub-agents if none specified
        sub_agent_names = sub_agent_names or ["calculator", "weather", "translator", "vision", "web_research", "data_analysis"]
        
        # Load agents and their capabilities
        for agent_name in sub_agent_names:
            agent_wrapper = AgentFactory.create(agent_name)
            if agent_wrapper:
                self.sub_agent_instances.append(agent_wrapper.agent)
                self.agent_capabilities[agent_name] = agent_wrapper.get_capabilities()
                logger.info(f"Loaded agent: {agent_name} with capabilities: {self.agent_capabilities[agent_name]}")
            else:
                logger.warning(f"Failed to create sub-agent: {agent_name}")
        
        # Initialize router
        super().__init__(
            name="router",
            description="Intelligent router agent that analyzes tasks and delegates to specialized agents",
            sub_agents=self.sub_agent_instances,
            **kwargs
        )
        
        # Task patterns for routing
        self.task_patterns = {
            "calculation": {
                "patterns": [r"calculate", r"compute", r"math", r"solve", r"\d+\s*[\+\-\*/]\s*\d+"],
                "agent": "calculator",
                "complexity": TaskComplexity.SIMPLE
            },
            "weather": {
                "patterns": [r"weather", r"temperature", r"forecast", r"climate"],
                "agent": "weather",
                "complexity": TaskComplexity.SIMPLE
            },
            "translation": {
                "patterns": [r"translate", r"language", r"say.*in", r"convert.*to"],
                "agent": "translator",
                "complexity": TaskComplexity.SIMPLE
            },
            "web_search": {
                "patterns": [r"search", r"find.*online", r"google", r"look up"],
                "agent": "web_research",
                "complexity": TaskComplexity.MODERATE
            },
            "data_analysis": {
                "patterns": [r"analyze", r"data", r"statistics", r"insights"],
                "agent": "data_analysis",
                "complexity": TaskComplexity.COMPLEX
            },
            "vision": {
                "patterns": [r"image", r"picture", r"photo", r"visual", r"chart", r"graph", r"document", r"ocr", r"analyze.*jpg", r"analyze.*png"],
                "agent": "vision",
                "complexity": TaskComplexity.MODERATE
            }
        }

    def get_default_instruction(self) -> str:
        return f"""You are an intelligent router assistant that analyzes user requests and delegates to specialized agents.

You have access to the following agents:
{self._format_agent_list()}

Your role is to:
1. Analyze the user's request to understand intent and complexity
2. Break down complex tasks into subtasks if needed
3. Determine which agent(s) to use for each task
4. Execute tasks in parallel when possible
5. Synthesize results into a coherent response

Task Analysis Process:
- Identify keywords and patterns in the request
- Assess task complexity (simple/moderate/complex)
- Determine if multiple agents are needed
- Check if tasks can run in parallel
- Create an execution plan

When routing:
- Simple tasks: Direct to single agent
- Moderate tasks: May use multiple agents sequentially
- Complex tasks: Break down and use multiple agents in parallel

Always provide clear, well-structured responses that combine results from all involved agents."""
    
    def _format_agent_list(self) -> str:
        """Format the list of available agents and their capabilities."""
        agent_list = []
        for name, caps in self.agent_capabilities.items():
            agent_list.append(f"- {name}: {', '.join(caps)}")
        
        # Add any missing agents that should be documented
        default_agents = {
            "calculator": "mathematical calculations and expressions",
            "weather": "weather information and forecasts", 
            "translator": "language translation and detection",
            "vision": "image analysis, document processing, OCR",
            "web_research": "web search, scraping, and analysis",
            "data_analysis": "statistical analysis and insights"
        }
        
        # Add any missing agents
        for agent_name, description in default_agents.items():
            if agent_name not in self.agent_capabilities:
                agent_list.append(f"- {agent_name}: {description}")
        
        return "\n".join(agent_list)
    
    def get_capabilities(self) -> List[str]:
        """Aggregate capabilities from all sub-agents plus router capabilities."""
        capabilities = ["intelligent_routing", "task_analysis", "parallel_execution", "complex_query_handling"]
        
        # Add all sub-agent capabilities
        for caps in self.agent_capabilities.values():
            capabilities.extend(caps)
        
        return list(set(capabilities))
    
    async def analyze_task(self, message: str) -> TaskAnalysis:
        """Analyze a task to determine routing strategy."""
        message_lower = message.lower()
        
        # Detect required agents based on patterns
        required_agents = []
        complexity_scores = []
        
        for task_type, config in self.task_patterns.items():
            for pattern in config["patterns"]:
                if re.search(pattern, message_lower):
                    agent_name = config["agent"]
                    if agent_name in self.agent_capabilities:
                        required_agents.append(agent_name)
                        complexity_scores.append(config["complexity"])
                    break
        
        # Determine overall complexity
        if not complexity_scores:
            complexity = TaskComplexity.MODERATE
        elif all(c == TaskComplexity.SIMPLE for c in complexity_scores):
            complexity = TaskComplexity.SIMPLE
        elif any(c == TaskComplexity.COMPLEX for c in complexity_scores):
            complexity = TaskComplexity.COMPLEX
        else:
            complexity = TaskComplexity.MODERATE
        
        # Check for multi-part queries
        subtasks = []
        if " and " in message_lower or "," in message:
            parts = re.split(r'\s+and\s+|,', message)
            for part in parts:
                part = part.strip()
                if part:
                    subtasks.append({"task": part, "agents": self._detect_agents_for_task(part)})
        else:
            subtasks.append({"task": message, "agents": required_agents})
        
        # Determine if tasks can run in parallel
        parallel_capable = len(subtasks) > 1 and complexity != TaskComplexity.COMPLEX
        
        # Estimate duration based on complexity
        duration_map = {
            TaskComplexity.SIMPLE: 1.0,
            TaskComplexity.MODERATE: 3.0,
            TaskComplexity.COMPLEX: 5.0
        }
        estimated_duration = duration_map[complexity] * len(subtasks)
        
        # Get required tools
        required_tools = []
        if "web" in message_lower or "search" in message_lower:
            required_tools.extend(["web_scraper", "url_navigator"])
        if "data" in message_lower or "analyze" in message_lower:
            required_tools.extend(["data_processor", "database"])
        
        return TaskAnalysis(
            complexity=complexity,
            required_agents=list(set(required_agents)),
            required_tools=list(set(required_tools)),
            subtasks=subtasks,
            parallel_capable=parallel_capable,
            estimated_duration=estimated_duration
        )
    
    def _detect_agents_for_task(self, task: str) -> List[str]:
        """Detect which agents are needed for a specific task."""
        task_lower = task.lower()
        agents = []
        
        for task_type, config in self.task_patterns.items():
            for pattern in config["patterns"]:
                if re.search(pattern, task_lower):
                    agent_name = config["agent"]
                    if agent_name in self.agent_capabilities:
                        agents.append(agent_name)
                    break
        
        return agents
    
    async def _run_agent(self, message: str, context: Dict[str, Any], session_id: str) -> Dict[str, Any]:
        """Run the router with intelligent task analysis and delegation."""
        # Analyze the task
        analysis = await self.analyze_task(message)
        
        logger.info(f"Task analysis: complexity={analysis.complexity.value}, "
                   f"agents={analysis.required_agents}, parallel={analysis.parallel_capable}")
        
        # Store analysis in context
        context["task_analysis"] = {
            "complexity": analysis.complexity.value,
            "required_agents": analysis.required_agents,
            "required_tools": analysis.required_tools,
            "subtasks": analysis.subtasks,
            "parallel_capable": analysis.parallel_capable
        }
        
        # Execute based on complexity
        if analysis.complexity == TaskComplexity.SIMPLE and len(analysis.required_agents) == 1:
            # Simple single-agent task
            result = await super()._run_agent(message, context, session_id)
        elif analysis.parallel_capable and len(analysis.subtasks) > 1:
            # Run subtasks in parallel
            result = await self._run_parallel_tasks(analysis.subtasks, context, session_id)
        else:
            # Complex or sequential task
            result = await self._run_sequential_tasks(message, analysis, context, session_id)
        
        # Add routing metadata
        result["data"]["routing"] = {
            "complexity": analysis.complexity.value,
            "agents_used": analysis.required_agents,
            "tools_used": analysis.required_tools,
            "execution_mode": "parallel" if analysis.parallel_capable else "sequential",
            "estimated_duration": analysis.estimated_duration
        }
        
        # Track tool usage if any
        if analysis.required_tools:
            result["data"]["tools_used"] = analysis.required_tools
        
        return result
    
    async def _run_parallel_tasks(self, subtasks: List[Dict[str, Any]], context: Dict[str, Any], 
                                  session_id: str) -> Dict[str, Any]:
        """Run multiple subtasks in parallel."""
        logger.info(f"Running {len(subtasks)} subtasks in parallel")
        
        # Create tasks for parallel execution
        tasks = []
        for subtask in subtasks:
            task_context = context.copy()
            task_context["subtask"] = True
            tasks.append(super()._run_agent(subtask["task"], task_context, session_id))
        
        # Execute in parallel
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Combine results
        combined_message = []
        combined_data = {"parallel_results": []}
        errors = []
        
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                errors.append(f"Subtask {i+1} failed: {str(result)}")
            else:
                combined_message.append(f"**Task {i+1}**: {result.get('message', '')}")
                combined_data["parallel_results"].append(result.get("data", {}))
        
        # Format response
        if errors:
            status = AgentStatus.PARTIAL_SUCCESS if combined_message else AgentStatus.ERROR
            error_msg = "\n".join(errors)
        else:
            status = AgentStatus.SUCCESS
            error_msg = None
        
        return {
            "message": "\n\n".join(combined_message),
            "status": status,
            "error": error_msg,
            "data": combined_data,
            "metadata": {
                "execution_mode": "parallel",
                "num_subtasks": len(subtasks),
                "successful_tasks": len(combined_message)
            }
        }
    
    async def _run_sequential_tasks(self, message: str, analysis: TaskAnalysis, 
                                    context: Dict[str, Any], session_id: str) -> Dict[str, Any]:
        """Run tasks sequentially for complex queries."""
        logger.info("Running tasks sequentially for complex query")
        
        # For now, delegate to parent implementation
        # In a full implementation, this would handle complex multi-step workflows
        result = await super()._run_agent(message, context, session_id)
        
        result["metadata"]["execution_mode"] = "sequential"
        result["metadata"]["complexity"] = analysis.complexity.value
        
        return result


# Register the router agent
AgentFactory.register("router", RouterAgent)