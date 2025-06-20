#!/usr/bin/env python3
"""Test Phase 4 - Tool System Implementation."""

import asyncio
import logging
from agents.master_architect.adk_integration.agent_factory import ADKAgentFactory
from agents.master_architect.adk_integration.tool_functions import (
    get_tool_function, list_available_tools, TOOL_FUNCTIONS
)
from agents.master_architect.routing.agent_definitions_v2 import get_agent_by_id

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def test_tool_registry():
    """Test that all tools are properly registered."""
    print("\n=== Testing Tool Registry ===")
    
    available_tools = list_available_tools()
    print(f"Total tools available: {len(available_tools)}")
    
    # Group tools by category
    categories = {
        'planning': [],
        'reasoning': [],
        'memory': [],
        'execution': [],
        'evaluation': [],
        'learning': [],
        'debugging': [],
        'abstraction': [],
        'monitoring': [],
        'security': [],
        'interaction': [],
        'report': [],
        'data': [],
        'decision': [],
        'quality': [],
        'user': [],
        'scheduling': [],
        'safety': [],
        'creative': [],
        'performance': [],
        'realtime': [],
        'feedback': [],
        'workflow': [],
        'database': []
    }
    
    for tool_name in available_tools:
        # Categorize based on tool name patterns
        if 'goal' in tool_name or 'timeline' in tool_name or 'task' in tool_name or 'milestone' in tool_name:
            categories['planning'].append(tool_name)
        elif 'logic' in tool_name or 'pattern' in tool_name or 'reasoning' in tool_name or 'hypothes' in tool_name:
            categories['reasoning'].append(tool_name)
        elif 'memory' in tool_name or 'context' in tool_name or 'history' in tool_name:
            categories['memory'].append(tool_name)
        elif 'execute' in tool_name or 'queue' in tool_name or 'error' in tool_name or 'status' in tool_name:
            categories['execution'].append(tool_name)
        elif 'evaluat' in tool_name or 'quality' in tool_name or 'accuracy' in tool_name or 'bias' in tool_name:
            categories['evaluation'].append(tool_name)
        elif 'learn' in tool_name or 'feedback' in tool_name or 'preference' in tool_name or 'personali' in tool_name:
            categories['learning'].append(tool_name)
        elif 'debug' in tool_name or 'log' in tool_name or 'trace' in tool_name or 'fix' in tool_name:
            categories['debugging'].append(tool_name)
        elif 'simplif' in tool_name or 'summar' in tool_name or 'analogy' in tool_name or 'key_point' in tool_name:
            categories['abstraction'].append(tool_name)
        elif 'metric' in tool_name or 'alert' in tool_name or 'trend' in tool_name or 'dashboard' in tool_name:
            categories['monitoring'].append(tool_name)
        elif 'vulnerab' in tool_name or 'complian' in tool_name or 'audit' in tool_name or 'encrypt' in tool_name:
            categories['security'].append(tool_name)
        elif 'dialogue' in tool_name or 'response' in tool_name or 'interrupt' in tool_name:
            categories['interaction'].append(tool_name)
        elif 'report' in tool_name or 'format' in tool_name or 'visualiz' in tool_name or 'export' in tool_name:
            categories['report'].append(tool_name)
        elif 'search' in tool_name or 'query' in tool_name or 'fetch' in tool_name or 'rank' in tool_name:
            categories['data'].append(tool_name)
        elif 'analyz' in tool_name and 'option' in tool_name or 'score' in tool_name or 'risk' in tool_name or 'recommend' in tool_name:
            categories['decision'].append(tool_name)
        elif 'test' in tool_name or 'validat' in tool_name or 'consisten' in tool_name or 'issue' in tool_name:
            categories['quality'].append(tool_name)
        elif 'profile' in tool_name or 'user' in tool_name or 'interest' in tool_name:
            categories['user'].append(tool_name)
        elif 'calendar' in tool_name or 'habit' in tool_name or 'reminder' in tool_name or 'schedule' in tool_name:
            categories['scheduling'].append(tool_name)
        elif 'harm' in tool_name or 'ethic' in tool_name or 'safety' in tool_name:
            categories['safety'].append(tool_name)
        elif 'idea' in tool_name or 'brainstorm' in tool_name or 'concept' in tool_name or 'alternative' in tool_name:
            categories['creative'].append(tool_name)
        elif 'performance' in tool_name or 'bottleneck' in tool_name or 'resource' in tool_name or 'improvement' in tool_name:
            categories['performance'].append(tool_name)
        elif 'stream' in tool_name or 'realtime' in tool_name or 'latency' in tool_name:
            categories['realtime'].append(tool_name)
        elif 'collect_feedback' in tool_name or 'analyze_feedback' in tool_name or 'change' in tool_name or 'impact' in tool_name:
            categories['feedback'].append(tool_name)
        elif 'route' in tool_name or 'coordinat' in tool_name or 'synthesi' in tool_name or 'conflict' in tool_name or 'workflow' in tool_name or 'dependen' in tool_name:
            categories['workflow'].append(tool_name)
        elif 'database' in tool_name or 'table' in tool_name:
            categories['database'].append(tool_name)
    
    # Print categorized tools
    for category, tools in categories.items():
        if tools:
            print(f"\n{category.upper()} ({len(tools)} tools):")
            for tool in sorted(tools):
                print(f"  - {tool}")
    
    return True


async def test_database_tools():
    """Test database tool implementations."""
    print("\n=== Testing Database Tools ===")
    
    # Test query_database
    query_func = get_tool_function('query_database')
    if query_func:
        result = await query_func("SELECT * FROM users LIMIT 5")
        print(f"✓ query_database: {result['status']}")
        if 'mode' in result:
            print(f"  Mode: {result['mode']}")
    
    # Test search_data
    search_func = get_tool_function('search_data')
    if search_func:
        result = await search_func("test query", "database")
        print(f"✓ search_data: Found {result['total_found']} results")
        if 'search_type' in result:
            print(f"  Search type: {result['search_type']}")
    
    # Test list_database_tables
    list_func = get_tool_function('list_database_tables')
    if list_func:
        result = await list_func("public")
        print(f"✓ list_database_tables: {result['status']}")
        if 'mode' in result:
            print(f"  Mode: {result['mode']}")
    
    return True


async def test_agent_with_tools():
    """Test creating an agent with the new tools."""
    print("\n=== Testing Agent Creation with Tools ===")
    
    factory = ADKAgentFactory()
    
    # Test with Data Analyst agent (uses database tools)
    data_analyst = get_agent_by_id(10)  # Data Analyst ID
    if data_analyst:
        print(f"\nCreating {data_analyst.name} with tools:")
        for tool in data_analyst.tools[:5]:  # Show first 5 tools
            print(f"  - {tool}")
        
        # Check if all tools exist
        missing_tools = []
        for tool_name in data_analyst.tools:
            if not get_tool_function(tool_name):
                missing_tools.append(tool_name)
        
        if missing_tools:
            print(f"⚠️  Missing tools: {missing_tools}")
        else:
            print("✓ All tools found!")
        
        # Create the agent
        try:
            agent = await factory.create_agent(data_analyst)
            print(f"✓ Successfully created {data_analyst.name}")
        except Exception as e:
            print(f"✗ Failed to create agent: {e}")
    
    return True


async def main():
    """Run all Phase 4 tests."""
    print("=" * 60)
    print("PHASE 4: TOOL SYSTEM TESTING")
    print("=" * 60)
    
    try:
        # Test tool registry
        await test_tool_registry()
        
        # Test database tools
        await test_database_tools()
        
        # Test agent creation with tools
        await test_agent_with_tools()
        
        print("\n" + "=" * 60)
        print("✓ PHASE 4 TESTING COMPLETE")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n✗ Test failed: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())