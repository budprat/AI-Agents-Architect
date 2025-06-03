#!/usr/bin/env python3
"""
Example: Web Research Agent Usage
Demonstrates web search, URL analysis, and comprehensive research capabilities.
"""

import asyncio
from agents import AgentFactory
from common.a2a_client import A2AClient


async def example_web_search():
    """Example: Basic web search."""
    print("=== Web Search Example ===")
    
    # Create web research agent
    agent_wrapper = AgentFactory.create("web_research")
    agent = agent_wrapper.agent
    
    # Perform web search
    response = await agent._run_agent(
        "search for Python machine learning tutorials",
        {},
        "example_session_1"
    )
    
    print(f"Status: {response['status']}")
    print(f"Response: {response['message'][:500]}...")
    print(f"Results found: {len(response['data'].get('search_results', {}).get('results', []))}")


async def example_url_analysis():
    """Example: Analyze a specific URL."""
    print("\n=== URL Analysis Example ===")
    
    agent_wrapper = AgentFactory.create("web_research")
    agent = agent_wrapper.agent
    
    # Analyze a URL
    response = await agent._run_agent(
        "analyze https://github.com/google/adk",
        {},
        "example_session_2"
    )
    
    print(f"Status: {response['status']}")
    if 'analysis' in response['data']:
        analysis = response['data']['analysis']['analysis']
        print(f"Title: {analysis['title']}")
        print(f"Pages discovered: {analysis['discovered_pages']}")
        print(f"Content summary: {analysis['content_summary']}")


async def example_topic_research():
    """Example: Comprehensive topic research."""
    print("\n=== Topic Research Example ===")
    
    agent_wrapper = AgentFactory.create("web_research")
    agent = agent_wrapper.agent
    
    # Research a topic
    response = await agent._run_agent(
        "research quantum computing applications",
        {},
        "example_session_3"
    )
    
    print(f"Status: {response['status']}")
    if 'research' in response['data']:
        research = response['data']['research']['research']
        print(f"Topic: {research['topic']}")
        print(f"Sources analyzed: {len(research['sources'])}")
        print(f"Key findings: {len(research['key_findings'])}")
        print(f"\nSummary: {research['summary']}")
        
        print("\nSources:")
        for source in research['sources']:
            print(f"- {source['title']} ({source['reliability']} reliability)")


async def example_a2a_web_research():
    """Example: Using web research via A2A protocol."""
    print("\n=== A2A Protocol Web Research Example ===")
    
    # Create A2A client
    client = A2AClient("http://localhost:8005")  # Assuming web_research runs on port 8005
    
    # Send research request
    response = await client.send_message(
        "research the latest trends in artificial intelligence",
        {"research_depth": "comprehensive"}
    )
    
    print(f"Status: {response.status}")
    print(f"Message: {response.message[:500]}...")
    
    # Get task details
    if hasattr(response, 'task_id'):
        task = await client.get_task(response.task_id)
        print(f"Task status: {task['status']}")
        print(f"Artifacts: {len(task.get('artifacts', []))}")


async def main():
    """Run all examples."""
    await example_web_search()
    await example_url_analysis()
    await example_topic_research()
    
    # Uncomment to test A2A protocol (requires agent running)
    # await example_a2a_web_research()


if __name__ == "__main__":
    asyncio.run(main())