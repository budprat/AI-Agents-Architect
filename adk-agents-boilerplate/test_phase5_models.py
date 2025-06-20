#!/usr/bin/env python3
"""Test Phase 5 - Model Configuration System."""

import asyncio
import logging
from agents.master_architect.adk_integration.agent_factory import ADKAgentFactory
from agents.master_architect.adk_integration.model_configuration import (
    model_config, get_model_for_agent, optimize_model_selection,
    track_model_usage, get_usage_report
)
from agents.master_architect.routing.agent_definitions_v2 import (
    UNIVERSAL_24_AGENTS, AgentCategory
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def test_model_selection():
    """Test intelligent model selection for different agents."""
    print("\n=== Testing Model Selection ===")
    
    # Test different agent categories
    test_cases = [
        ("Planning Agent", AgentCategory.PLANNING, 0.8),
        ("Execution Agent", AgentCategory.EXECUTION, 0.3),
        ("Reasoning Agent", AgentCategory.REASONING, 0.9),
        ("Memory Agent", AgentCategory.MEMORY, 0.6),
        ("Decision Agent", AgentCategory.DECISION, 0.7),
        ("Interface Agent", AgentCategory.INTERFACE, 0.5),
        ("Security Agent", AgentCategory.SECURITY, 0.8),
        ("Learning Agent", AgentCategory.LEARNING, 0.6),
    ]
    
    for agent_name, category, complexity in test_cases:
        model = get_model_for_agent(agent_name, category.value, complexity)
        model_info = model_config.get_model_info(str(model))
        
        print(f"\n{agent_name}:")
        print(f"  Category: {category.value}")
        print(f"  Complexity: {complexity}")
        print(f"  Selected Model: {model}")
        if model_info:
            print(f"  Model Name: {model_info.get('name', 'Unknown')}")
            print(f"  Provider: {model_info.get('provider', 'Unknown')}")
            print(f"  Speed: {model_info.get('performance', {}).get('speed', 'Unknown')}")
            print(f"  Best For: {', '.join(model_info.get('best_for', []))}")
    
    return True


async def test_model_optimization():
    """Test model optimization based on requirements."""
    print("\n=== Testing Model Optimization ===")
    
    # Test different requirement scenarios
    scenarios = [
        {
            "name": "Real-time Chat",
            "requirements": {
                "max_latency_ms": 200,
                "needs_tools": True,
                "needs_vision": False
            }
        },
        {
            "name": "Complex Analysis",
            "requirements": {
                "min_context_window": 100000,
                "needs_tools": True,
                "max_cost_per_call": 0.1
            }
        },
        {
            "name": "Vision Processing",
            "requirements": {
                "needs_vision": True,
                "needs_tools": True,
                "max_latency_ms": 1000
            }
        },
        {
            "name": "Budget Processing",
            "requirements": {
                "max_cost_per_call": 0.001,
                "needs_tools": True
            }
        }
    ]
    
    for scenario in scenarios:
        model = optimize_model_selection(scenario["name"], scenario["requirements"])
        model_info = model_config.get_model_info(model)
        
        print(f"\n{scenario['name']}:")
        print(f"  Requirements: {scenario['requirements']}")
        print(f"  Optimized Model: {model}")
        if model_info:
            print(f"  Model Name: {model_info.get('name', 'Unknown')}")
            print(f"  Latency: {model_info.get('performance', {}).get('latency_ms', 'Unknown')}ms")
            print(f"  Cost: ${model_info.get('performance', {}).get('cost_per_1k_tokens', 'Unknown')}/1k")
    
    return True


async def test_usage_tracking():
    """Test model usage tracking and reporting."""
    print("\n=== Testing Usage Tracking ===")
    
    # Simulate some usage
    usage_data = [
        ("Goal Planner Agent", "gemini-2.0-flash-latest", 1500, 150),
        ("Goal Planner Agent", "gemini-2.0-flash-latest", 2000, 180),
        ("Reasoning Engine Agent", "gemini-1.5-pro-latest", 5000, 600),
        ("Reasoning Engine Agent", "gemini-1.5-pro-latest", 4500, 550),
        ("Task Executor Agent", "gemini-1.5-flash-latest", 800, 80),
        ("Task Executor Agent", "gemini-1.5-flash-latest", 900, 90),
        ("Research Assistant Agent", "claude-3-opus", 3000, 700),
        ("Communication Agent", "gpt-4o", 2500, 350),
    ]
    
    for agent_name, model_id, tokens, latency in usage_data:
        track_model_usage(agent_name, model_id, tokens, latency)
    
    # Get usage report
    report = get_usage_report()
    
    print(f"\nUsage Report:")
    print(f"  Total Agents: {report['total_agents']}")
    print(f"  Total Models Used: {report['total_models_used']}")
    
    print(f"\nUsage by Agent:")
    for agent, usage in report['usage_by_agent'].items():
        print(f"  {agent}:")
        for model_usage in usage:
            print(f"    - {model_usage['model']}: {model_usage['calls']} calls, "
                  f"avg {model_usage['avg_latency_ms']:.0f}ms")
    
    print(f"\nUsage by Model:")
    for model, stats in report['usage_by_model'].items():
        print(f"  {model}: {stats['total_calls']} calls, "
              f"{stats['total_tokens']} tokens")
    
    if report['recommendations']:
        print(f"\nRecommendations:")
        for rec in report['recommendations']:
            print(f"  - {rec}")
    
    return True


async def test_agent_creation_with_models():
    """Test creating agents with optimized models."""
    print("\n=== Testing Agent Creation with Optimized Models ===")
    
    factory = ADKAgentFactory()
    
    # Test a few different agents
    test_agents = [
        1,   # Goal Planner (Planning, high complexity)
        3,   # Memory & Context Agent (Memory)
        7,   # Knowledge Research Agent (Research)
        23,  # Real-time Streaming Agent (Execution)
    ]
    
    for agent_id in test_agents:
        agent_def = UNIVERSAL_24_AGENTS.get(agent_id)
        if agent_def:
            try:
                agent = await factory.create_agent(agent_def)
                
                # Get model info
                model = getattr(agent, 'model', 'Unknown')
                model_info = model_config.get_model_info(str(model))
                
                print(f"\n✓ Created {agent_def.name}:")
                print(f"  Category: {agent_def.category.value}")
                print(f"  Complexity: {agent_def.complexity_weight}")
                print(f"  Model: {model}")
                if model_info:
                    print(f"  Model Provider: {model_info.get('provider', 'Unknown')}")
                    print(f"  Context Window: {model_info.get('capabilities', {}).get('context_window', 'Unknown'):,}")
                
            except Exception as e:
                print(f"\n✗ Failed to create {agent_def.name}: {e}")
    
    return True


async def main():
    """Run all Phase 5 tests."""
    print("=" * 60)
    print("PHASE 5: MODEL CONFIGURATION TESTING")
    print("=" * 60)
    
    try:
        # Test model selection
        await test_model_selection()
        
        # Test model optimization
        await test_model_optimization()
        
        # Test usage tracking
        await test_usage_tracking()
        
        # Test agent creation
        await test_agent_creation_with_models()
        
        print("\n" + "=" * 60)
        print("✓ PHASE 5 TESTING COMPLETE")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n✗ Test failed: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())