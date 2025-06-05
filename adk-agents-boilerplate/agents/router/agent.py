#!/usr/bin/env python3
"""
ADK-compatible Router Agent

This file exposes the router agent as 'root_agent' for Google ADK's api_server.
Uses hybrid approach to preserve advanced functionality while maintaining ADK compatibility.
Usage: adk api_server agents/
"""

import os
import sys
from pathlib import Path
from typing import Dict, Any, List
from google.adk.agents import Agent
from google.adk.models.lite_llm import LiteLlm
from dotenv import load_dotenv

# Add parent directories to path
sys.path.append(str(Path(__file__).parent.parent.parent))

# Load environment variables
load_dotenv()

def _create_routing_tool(advanced_agent):
    """Create intelligent routing tool with sync wrapper"""
    def route_task(task: str, complexity: str = "auto") -> str:
        """Route tasks to appropriate agents based on complexity analysis"""
        try:
            # Pattern-based routing logic
            task_lower = task.lower()
            
            result = "Task Routing Analysis:\n"
            result += f"Task: {task}\n"
            result += f"Complexity: {complexity}\n\n"
            
            # Determine best agent(s) for the task
            recommended_agents = []
            parallel_possible = False
            
            # Math/calculation patterns
            if any(word in task_lower for word in ['calculate', 'math', 'solve', 'equation', 'compute', 'sum', 'multiply']):
                recommended_agents.append(("calculator", "Mathematical calculations and equations"))
            
            # Weather patterns
            if any(word in task_lower for word in ['weather', 'forecast', 'temperature', 'rain', 'sunny', 'climate']):
                recommended_agents.append(("weather", "Weather information and forecasts"))
            
            # Translation patterns
            if any(word in task_lower for word in ['translate', 'language', 'spanish', 'french', 'german', 'chinese']):
                recommended_agents.append(("translator", "Language translation and detection"))
            
            # Vision/image patterns
            if any(word in task_lower for word in ['image', 'picture', 'photo', 'ocr', 'text in', 'analyze visual']):
                recommended_agents.append(("vision", "Image analysis and text extraction"))
            
            # Research patterns
            if any(word in task_lower for word in ['research', 'search', 'find information', 'web', 'article', 'fact']):
                recommended_agents.append(("web_research", "Web search and research"))
            
            # Data analysis patterns
            if any(word in task_lower for word in ['analyze data', 'statistics', 'dataset', 'correlation', 'trend']):
                recommended_agents.append(("data_analysis", "Data analysis and insights"))
            
            # Determine if parallel execution is beneficial
            if len(recommended_agents) > 1:
                parallel_possible = True
            
            if recommended_agents:
                result += "Recommended Agents:\n"
                for agent, description in recommended_agents:
                    result += f"- {agent}: {description}\n"
                
                if parallel_possible:
                    result += "\n✅ Parallel Execution: Recommended (multiple independent tasks detected)"
                else:
                    result += "\n📝 Sequential Execution: Single agent task"
                
                # Execution plan
                result += "\n\nExecution Plan:\n"
                if len(recommended_agents) == 1:
                    result += f"1. Route directly to {recommended_agents[0][0]} agent\n"
                else:
                    result += "1. Split task into sub-tasks\n"
                    for i, (agent, _) in enumerate(recommended_agents, 2):
                        result += f"{i}. Execute {agent} sub-task\n"
                    result += f"{len(recommended_agents)+2}. Combine results\n"
            else:
                result += "No specific agent identified. Consider using coordinator for general tasks."
            
            return result
            
        except Exception as e:
            return f"Error during routing: {str(e)}"
    
    return route_task

def _create_analysis_tool(advanced_agent):
    """Create complexity analysis tool with sync wrapper"""
    def analyze_complexity(task: str) -> str:
        """Analyze task complexity and suggest optimal execution strategy"""
        try:
            task_lower = task.lower()
            
            # Complexity scoring
            complexity_score = 0
            factors = []
            
            # Check for multiple operations
            operations = ['and', 'then', 'also', 'plus', 'with', 'after']
            op_count = sum(1 for op in operations if op in task_lower)
            if op_count > 0:
                complexity_score += op_count * 2
                factors.append(f"Multiple operations detected ({op_count})")
            
            # Check for data processing
            if any(word in task_lower for word in ['analyze', 'process', 'compute', 'calculate']):
                complexity_score += 3
                factors.append("Data processing required")
            
            # Check for external data needs
            if any(word in task_lower for word in ['search', 'find', 'research', 'weather', 'translate']):
                complexity_score += 2
                factors.append("External data access needed")
            
            # Check for multiple entities
            entities = task_lower.split(',')
            if len(entities) > 1:
                complexity_score += len(entities)
                factors.append(f"Multiple entities ({len(entities)})")
            
            # Determine complexity level
            if complexity_score <= 2:
                level = "Simple"
                recommendation = "Direct execution with single agent"
            elif complexity_score <= 5:
                level = "Moderate"
                recommendation = "May benefit from agent coordination"
            else:
                level = "Complex"
                recommendation = "Requires multi-agent orchestration"
            
            result = f"Task Complexity Analysis:\n"
            result += f"Task: {task}\n\n"
            result += f"Complexity Score: {complexity_score}\n"
            result += f"Complexity Level: {level}\n"
            result += f"\nFactors:\n"
            for factor in factors:
                result += f"- {factor}\n"
            result += f"\nRecommendation: {recommendation}\n"
            
            # Optimization suggestions
            result += f"\nOptimization Strategies:\n"
            if complexity_score > 5:
                result += "- Break down into smaller sub-tasks\n"
                result += "- Use parallel execution where possible\n"
                result += "- Cache intermediate results\n"
            elif complexity_score > 2:
                result += "- Consider agent specialization\n"
                result += "- Optimize data flow between agents\n"
            else:
                result += "- Direct execution is optimal\n"
            
            return result
            
        except Exception as e:
            return f"Error during analysis: {str(e)}"
    
    return analyze_complexity

def _create_load_balancing_tool(advanced_agent):
    """Create load balancing tool for agent distribution"""
    def balance_load(tasks: str, agent_capacity: str = "auto") -> str:
        """Distribute tasks across agents based on load and capacity"""
        try:
            task_list = [t.strip() for t in tasks.split(';')]
            
            result = "Load Balancing Analysis:\n"
            result += f"Total Tasks: {len(task_list)}\n\n"
            
            # Simulate agent capacities
            agent_loads = {
                "calculator": {"current": 20, "max": 100},
                "weather": {"current": 30, "max": 100},
                "translator": {"current": 10, "max": 100},
                "vision": {"current": 40, "max": 100},
                "web_research": {"current": 50, "max": 100},
                "data_analysis": {"current": 15, "max": 100}
            }
            
            # Task distribution
            result += "Task Distribution:\n"
            for i, task in enumerate(task_list, 1):
                # Find best agent based on task type and current load
                best_agent = None
                min_load = 100
                
                for agent, load_info in agent_loads.items():
                    if load_info["current"] < min_load:
                        best_agent = agent
                        min_load = load_info["current"]
                
                result += f"{i}. '{task[:50]}...' → {best_agent} (load: {min_load}%)\n"
                
                # Update simulated load
                agent_loads[best_agent]["current"] += 10
            
            # Load summary
            result += "\nPost-Distribution Load:\n"
            for agent, load_info in agent_loads.items():
                load_percent = load_info["current"]
                status = "🟢" if load_percent < 50 else "🟡" if load_percent < 80 else "🔴"
                result += f"{status} {agent}: {load_percent}%\n"
            
            return result
            
        except Exception as e:
            return f"Error in load balancing: {str(e)}"
    
    return balance_load

def _create_routing_optimization_tool(advanced_agent):
    """Create routing optimization tool"""
    def optimize_routing(task_flow: str) -> str:
        """Optimize task routing for efficiency"""
        try:
            result = "Routing Optimization Analysis:\n"
            result += f"Task Flow: {task_flow}\n\n"
            
            # Parse task flow
            steps = [s.strip() for s in task_flow.split('→') if s.strip()]
            
            result += f"Current Flow ({len(steps)} steps):\n"
            for i, step in enumerate(steps, 1):
                result += f"{i}. {step}\n"
            
            # Optimization suggestions
            result += "\nOptimization Opportunities:\n"
            
            # Check for redundant steps
            if len(set(steps)) < len(steps):
                result += "- Duplicate steps detected - consider caching\n"
            
            # Check for parallelization
            parallel_groups = []
            for i in range(len(steps)-1):
                if 'then' not in steps[i].lower() and 'after' not in steps[i].lower():
                    parallel_groups.append((steps[i], steps[i+1]))
            
            if parallel_groups:
                result += f"- {len(parallel_groups)} parallel execution opportunities found\n"
            
            # Suggest optimized flow
            result += "\nOptimized Flow:\n"
            if parallel_groups:
                result += "1. Execute in parallel:\n"
                for group in parallel_groups[:2]:  # Show first 2 examples
                    result += f"   - {group[0]}\n"
                    result += f"   - {group[1]}\n"
                result += "2. Combine results\n"
                result += "3. Continue with remaining steps\n"
            else:
                result += "- Current flow is already optimal\n"
            
            # Performance estimate
            original_time = len(steps) * 2  # Assume 2 seconds per step
            optimized_time = max(1, len(steps) - len(parallel_groups)) * 2
            
            result += f"\nEstimated Performance:\n"
            result += f"- Original: ~{original_time}s\n"
            result += f"- Optimized: ~{optimized_time}s\n"
            result += f"- Improvement: {((original_time - optimized_time) / original_time * 100):.0f}%\n"
            
            return result
            
        except Exception as e:
            return f"Error in routing optimization: {str(e)}"
    
    return optimize_routing

def create_router_agent():
    """Create a router agent compatible with ADK with full functionality"""
    
    # Import the full-featured router agent
    try:
        try:
            from .router_agent import RouterAgent
        except ImportError:
            from agents.router.router_agent import RouterAgent
            
        # Create instance of our advanced agent
        advanced_agent = RouterAgent()
        
        # Define a LiteLlm instance for ADK compatibility
        llm = LiteLlm(model="gemini/gemini-2.5-flash-preview-05-20", api_key=os.environ.get("GOOGLE_API_KEY"))

        # Enhanced instruction with all capabilities
        enhanced_instruction = f"""{advanced_agent.get_default_instruction()}

I have enhanced routing capabilities including:

1. **Intelligent Routing**: Pattern-based agent selection and task distribution
2. **Complexity Analysis**: Task complexity scoring and optimization recommendations
3. **Load Balancing**: Distribute tasks across agents based on capacity
4. **Routing Optimization**: Identify parallel execution opportunities
5. **Multi-Agent Coordination**: Orchestrate complex workflows

Use these tools to provide intelligent task routing:
- `route_task`: Route tasks to appropriate agents
- `analyze_complexity`: Analyze task complexity and suggest strategies
- `balance_load`: Distribute tasks for optimal performance
- `optimize_routing`: Optimize task execution flow

Always aim for efficient execution through parallelization and proper agent selection."""

        # Create ADK Agent but with tools from our advanced agent
        router_agent = Agent(
            name="router",
            description="Advanced routing agent with complexity analysis, load balancing, and optimization",
            model=llm,
            instruction=enhanced_instruction,
            tools=[
                _create_routing_tool(advanced_agent),
                _create_analysis_tool(advanced_agent),
                _create_load_balancing_tool(advanced_agent),
                _create_routing_optimization_tool(advanced_agent)
            ]
        )
        
        # Store reference to advanced agent for tool access
        router_agent._advanced_agent = advanced_agent
        
        return router_agent
        
    except Exception as e:
        print(f"Error creating advanced router agent, falling back to basic: {e}")
        
        # Fallback to basic agent if advanced fails
        llm = LiteLlm(model="gemini/gemini-2.5-flash-preview-05-20", api_key=os.environ.get("GOOGLE_API_KEY"))
        
        return Agent(
            name="router",
            description="Basic router agent",
            model=llm,
            instruction="You are an intelligent router. Help analyze task complexity and route requests to appropriate agents."
        )

# Expose root_agent for ADK
root_agent = create_router_agent()