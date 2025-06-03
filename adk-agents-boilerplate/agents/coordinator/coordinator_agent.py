import sys
from pathlib import Path

# Add project root to path for imports
project_root = Path(__file__).parent.parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from typing import List, Dict, Any, Optional
from google.adk.agents import Agent
from agents.base_agent import BaseAgent
from agents.agent_factory import AgentFactory
from agents.calculator import CalculatorAgent
from agents.weather import WeatherAgent
from agents.translator import TranslatorAgent
import logging

logger = logging.getLogger(__name__)


class CoordinatorAgent(BaseAgent):
    def __init__(self, sub_agent_names: List[str] = None, **kwargs):
        # Create sub-agents
        self.sub_agent_instances = []
        sub_agent_names = sub_agent_names or ["calculator", "weather", "translator"]
        
        for agent_name in sub_agent_names:
            agent = AgentFactory.create(agent_name)
            if agent:
                self.sub_agent_instances.append(agent.agent)
                logger.info(f"Added sub-agent: {agent_name}")
            else:
                logger.warning(f"Failed to create sub-agent: {agent_name}")
        
        super().__init__(
            name="coordinator",
            description="A coordinator agent that orchestrates multiple specialized agents",
            sub_agents=self.sub_agent_instances,
            **kwargs
        )

    def get_default_instruction(self) -> str:
        return """You are a helpful coordinator assistant that manages multiple specialized agents. 

You have access to the following sub-agents:
1. Calculator Agent - For mathematical calculations and expressions
2. Weather Agent - For weather information and forecasts
3. Translator Agent - For language translation and detection

Your role is to:
1. Understand the user's request
2. Determine which sub-agent(s) to use
3. Delegate tasks to the appropriate sub-agents
4. Combine and present the results in a coherent way
5. Handle complex queries that require multiple agents

When handling requests:
- Break down complex queries into sub-tasks
- Use multiple agents when needed
- Provide comprehensive responses
- Maintain context across agent interactions
- Handle errors gracefully

Examples:
- "What's 25% of 180 and what's the weather in Paris?" → Use calculator and weather agents
- "Translate 'hello world' to Spanish and calculate 2^10" → Use translator and calculator agents
- "How do you say 'it's raining' in French?" → Use translator agent

Always aim to provide the most helpful and complete response possible."""

    def get_capabilities(self) -> List[str]:
        # Aggregate capabilities from all sub-agents
        capabilities = ["multi_agent_coordination", "complex_query_handling"]
        
        for agent in self.sub_agent_instances:
            if hasattr(agent, "capabilities"):
                capabilities.extend(agent.capabilities)
        
        return list(set(capabilities))  # Remove duplicates

    async def _run_agent(self, message: str, context: Dict[str, Any], session_id: str) -> Dict[str, Any]:
        # Track which agents were used
        agents_used = context.get("agents_used", {})
        
        # Run the coordinator
        result = await super()._run_agent(message, context, session_id)
        
        # Extract which sub-agents were mentioned in the response
        response_lower = result.get("message", "").lower()
        used_in_query = []
        
        if any(word in response_lower for word in ["calculat", "math", "comput"]):
            used_in_query.append("calculator")
        if any(word in response_lower for word in ["weather", "temperature", "forecast"]):
            used_in_query.append("weather")
        if any(word in response_lower for word in ["translat", "language", "say"]):
            used_in_query.append("translator")
        
        # Update usage statistics
        for agent in used_in_query:
            agents_used[agent] = agents_used.get(agent, 0) + 1
        
        # Add coordination metadata
        result["data"]["coordination"] = {
            "agents_involved": used_in_query,
            "total_agents": len(self.sub_agent_instances),
            "usage_stats": agents_used
        }
        
        result["context_update"] = {"agents_used": agents_used}
        
        return result


# Register the agent
AgentFactory.register("coordinator", CoordinatorAgent)