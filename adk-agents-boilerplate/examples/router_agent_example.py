#!/usr/bin/env python3
"""
Example: Router Agent Usage
Demonstrates intelligent routing, parallel execution, and complex query handling.
"""

import asyncio
import time
from agents import AgentFactory


async def example_simple_routing():
    """Example: Simple single-agent routing."""
    print("=== Simple Routing Example ===")
    
    # Create router agent
    agent_wrapper = AgentFactory.create("router")
    agent = agent_wrapper.agent
    
    # Simple calculation request
    response = await agent._run_agent(
        "What is 25% of 180?",
        {},
        "example_session_1"
    )
    
    print(f"Status: {response['status']}")
    print(f"Response: {response['message']}")
    print(f"Routing info: {response['data']['routing']}")


async def example_parallel_execution():
    """Example: Parallel task execution."""
    print("\n=== Parallel Execution Example ===")
    
    agent_wrapper = AgentFactory.create("router")
    agent = agent_wrapper.agent
    
    # Multiple independent tasks
    start_time = time.time()
    response = await agent._run_agent(
        "Calculate 15 * 8 and translate 'hello world' to Spanish and what's the weather in Paris?",
        {},
        "example_session_2"
    )
    execution_time = time.time() - start_time
    
    print(f"Status: {response['status']}")
    print(f"Execution time: {execution_time:.2f}s")
    print(f"Execution mode: {response['data']['routing']['execution_mode']}")
    print(f"Agents used: {', '.join(response['data']['routing']['agents_used'])}")
    print(f"\nResponse:\n{response['message']}")


async def example_complex_analysis():
    """Example: Complex task with analysis."""
    print("\n=== Complex Analysis Example ===")
    
    agent_wrapper = AgentFactory.create("router")
    agent = agent_wrapper.agent
    
    # Complex request
    response = await agent._run_agent(
        "I need to analyze the sales data [100, 150, 120, 180, 200] and also "
        "calculate the 20% growth projection for next month",
        {},
        "example_session_3"
    )
    
    print(f"Status: {response['status']}")
    print(f"Complexity: {response['data']['routing']['complexity']}")
    print(f"Response:\n{response['message']}")


async def example_task_analysis():
    """Example: View task analysis details."""
    print("\n=== Task Analysis Example ===")
    
    agent_wrapper = AgentFactory.create("router")
    agent = agent_wrapper.agent
    
    # Analyze without executing
    analysis = await agent.analyze_task(
        "Search for information about machine learning, analyze the data [1,2,3,4,5], "
        "and translate the results to French"
    )
    
    print(f"Complexity: {analysis.complexity.value}")
    print(f"Required agents: {', '.join(analysis.required_agents)}")
    print(f"Required tools: {', '.join(analysis.required_tools)}")
    print(f"Parallel capable: {analysis.parallel_capable}")
    print(f"Estimated duration: {analysis.estimated_duration}s")
    print(f"\nSubtasks:")
    for i, subtask in enumerate(analysis.subtasks, 1):
        print(f"  {i}. {subtask['task'][:50]}...")
        print(f"     Agents: {', '.join(subtask['agents'])}")


async def example_error_handling():
    """Example: Router error handling."""
    print("\n=== Error Handling Example ===")
    
    agent_wrapper = AgentFactory.create("router")
    agent = agent_wrapper.agent
    
    # Request with potential errors
    response = await agent._run_agent(
        "Calculate the square root of -1 and tell me the weather on Mars",
        {},
        "example_session_4"
    )
    
    print(f"Status: {response['status']}")
    print(f"Response:\n{response['message']}")
    if response.get('error'):
        print(f"Error: {response['error']}")


async def example_sequential_dependencies():
    """Example: Tasks with dependencies."""
    print("\n=== Sequential Dependencies Example ===")
    
    agent_wrapper = AgentFactory.create("router")
    agent = agent_wrapper.agent
    
    # Tasks that depend on each other
    response = await agent._run_agent(
        "First calculate 50 * 3, then use that result to find what percentage it is of 600",
        {},
        "example_session_5"
    )
    
    print(f"Status: {response['status']}")
    print(f"Execution mode: {response['data']['routing']['execution_mode']}")
    print(f"Response:\n{response['message']}")


async def main():
    """Run all examples."""
    await example_simple_routing()
    await example_parallel_execution()
    await example_complex_analysis()
    await example_task_analysis()
    await example_error_handling()
    await example_sequential_dependencies()


if __name__ == "__main__":
    asyncio.run(main())