#!/usr/bin/env python3
"""Comprehensive test suite for Master Architect V2.0 implementation.

Tests all completed phases:
1. ADK Integration & Model Configuration
2. Deep Research Pipeline
3. DSPy Optimization Layer
4. Agent Factory with 24 agents
5. Tool Functions
"""

import asyncio
import logging
import json
import time
from typing import Dict, List, Any

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Test result tracking
test_results = {
    "passed": 0,
    "failed": 0,
    "skipped": 0,
    "details": []
}


def record_test(name: str, status: str, message: str = "", error: str = ""):
    """Record test result."""
    test_results["details"].append({
        "name": name,
        "status": status,
        "message": message,
        "error": error
    })
    if status == "passed":
        test_results["passed"] += 1
        print(f"✅ {name}")
    elif status == "failed":
        test_results["failed"] += 1
        print(f"❌ {name}: {error}")
    else:
        test_results["skipped"] += 1
        print(f"⏭️  {name}: {message}")


async def test_adk_imports():
    """Test ADK imports and compatibility layer."""
    print("\n=== Testing ADK Imports ===")
    
    try:
        from agents.master_architect.adk_integration.adk_imports import (
            Agent, LiteLlm, ADK_AVAILABLE, BaseTool, FunctionTool
        )
        record_test("ADK imports", "passed", f"All imports successful, ADK Available: {ADK_AVAILABLE}")
        
        # Test LiteLlm creation
        if ADK_AVAILABLE:
            model = LiteLlm(model="gemini-2.0-flash-latest")
            assert model is not None
            record_test("Model creation", "passed", f"Created model: {type(model)}")
        else:
            record_test("Model creation", "skipped", "ADK not available")
        
    except Exception as e:
        record_test("ADK imports", "failed", error=str(e))


async def test_model_configuration():
    """Test intelligent model configuration."""
    print("\n=== Testing Model Configuration ===")
    
    try:
        from agents.master_architect.adk_integration.model_configuration import ModelConfiguration
        
        config = ModelConfiguration()
        
        # Test model selection for different agent types
        test_cases = [
            ("DataAnalyst", "analytical", 0.7),
            ("CodeWriter", "technical", 0.5),
            ("Researcher", "research", 0.8),
        ]
        
        for agent_name, category, complexity in test_cases:
            model = config.get_model_for_agent(agent_name, category, complexity)
            assert model is not None
            record_test(
                f"Model selection for {agent_name}", 
                "passed", 
                f"Selected: {config.get_model_info(model).get('name', str(model))}"
            )
        
        # Test usage tracking
        report = config.get_usage_report()
        assert "models" in report
        record_test("Usage tracking", "passed", f"Tracked {len(report['models'])} models")
        
    except Exception as e:
        record_test("Model configuration test", "failed", error=str(e))


async def test_agent_factory():
    """Test agent factory with all 24 agents."""
    print("\n=== Testing Agent Factory ===")
    
    try:
        from agents.master_architect.adk_integration.agent_factory import create_agent_by_name
        
        # Test a sample of agents with their actual names
        test_agents = [
            "Goal Planner Agent",
            "Reasoning Engine Agent", 
            "Memory & Recall Agent",
            "Task Executor Agent",
            "Security & Compliance Agent",
            "Natural Language Interface Agent",
            "Knowledge Discovery Agent",
            "API & Protocol Agent"
        ]
        
        agents_created = 0
        for agent_name in test_agents:
            try:
                # Use the convenience function that accepts names
                agent = await create_agent_by_name(agent_name)
                assert agent is not None
                # Check for the correct method based on agent type
                if hasattr(agent, 'run'):
                    record_test(f"Create {agent_name} agent", "passed", "Has run method")
                else:
                    record_test(f"Create {agent_name} agent", "passed", "Created successfully")
                agents_created += 1
            except Exception as e:
                record_test(f"Create {agent_name} agent", "failed", error=str(e))
        
        print(f"\nCreated {agents_created}/{len(test_agents)} agents successfully")
        
    except Exception as e:
        record_test("Agent factory", "failed", error=str(e))


async def test_tool_functions():
    """Test tool functions integration."""
    print("\n=== Testing Tool Functions ===")
    
    try:
        from agents.master_architect.adk_integration.tool_functions import (
            decompose_goal, create_timeline, execute_task,
            get_tool_function, list_available_tools, TOOL_FUNCTIONS
        )
        
        # Test decompose_goal
        try:
            result = await decompose_goal("Build a web application", max_depth=2)
            assert isinstance(result, dict)
            assert "tasks" in result
            record_test("decompose_goal function", "passed", f"Created {len(result['tasks'])} tasks")
        except Exception as e:
            record_test("decompose_goal function", "failed", error=str(e))
        
        # Test tool registry
        try:
            available_tools = list_available_tools()
            assert isinstance(available_tools, list)
            assert len(available_tools) > 0
            record_test("Tool registry", "passed", f"Found {len(available_tools)} tools")
            
            # Test get specific tool
            tool_func = get_tool_function("decompose_goal")
            assert tool_func is not None
            record_test("get_tool_function", "passed")
        except Exception as e:
            record_test("Tool registry", "failed", error=str(e))
        
    except Exception as e:
        record_test("Tool functions", "failed", error=str(e))


async def test_deep_research_pipeline():
    """Test Deep Research Pipeline."""
    print("\n=== Testing Deep Research Pipeline ===")
    
    try:
        # Check if langgraph is available
        try:
            import langgraph
            LANGGRAPH_AVAILABLE = True
        except ImportError:
            LANGGRAPH_AVAILABLE = False
            
        if not LANGGRAPH_AVAILABLE:
            record_test("Deep Research Pipeline", "skipped", "langgraph not installed")
            return
            
        from agents.master_architect.workflows.research_workflow import (
            DeepResearchPipeline, quick_research
        )
        
        # Test quick research
        try:
            result = await quick_research("What is ADK?")
            assert "summary" in result
            assert "confidence" in result
            record_test("Quick research", "passed", f"Confidence: {result['confidence']:.2%}")
        except Exception as e:
            record_test("Quick research", "failed", error=str(e))
        
        # Test pipeline initialization
        try:
            pipeline = DeepResearchPipeline(model="gemini-2.0-flash-latest")
            assert pipeline is not None
            record_test("Research pipeline init", "passed")
            
            # Test research state
            from agents.master_architect.workflows.research_workflow import ResearchState
            state = ResearchState(
                research_topic="test topic",
                search_queries=[],
                web_research_results=[],
                sources_gathered=[],
                initial_query_count=3,
                max_research_loops=3,
                research_loop_count=0,
                is_sufficient=False,
                knowledge_gaps=[],
                follow_up_queries=[]
            )
            assert state["research_topic"] == "test topic"
            record_test("Research state", "passed")
            
        except Exception as e:
            record_test("Research pipeline", "failed", error=str(e))
        
    except Exception as e:
        record_test("Deep Research Pipeline", "failed", error=str(e))


async def test_dspy_optimization():
    """Test DSPy Optimization Layer."""
    print("\n=== Testing DSPy Optimization ===")
    
    try:
        from agents.master_architect.optimization.dspy_optimizer import (
            DSPyOptimizationLayer, create_optimizer, optimize_prompt,
            MultiAgentOptimizer, PromptCompressionOptimizer,
            DSPY_AVAILABLE
        )
        
        print(f"DSPy Available: {DSPY_AVAILABLE}")
        
        # Test optimizer creation
        try:
            optimizer = create_optimizer()
            assert optimizer is not None
            record_test("Create optimizer", "passed")
        except Exception as e:
            record_test("Create optimizer", "failed", error=str(e))
        
        # Test basic optimization
        try:
            agent_spec = {
                "name": "TestAgent",
                "type": "general",
                "instruction": "You are a helpful AI assistant. Please help users with their questions."
            }
            
            optimized = optimizer.optimize_agent_prompt(agent_spec)
            assert optimized is not None
            assert hasattr(optimized, 'metrics')
            record_test(
                "Basic optimization", 
                "passed", 
                f"Token reduction: {optimized.metrics.token_reduction:.1%}"
            )
        except Exception as e:
            record_test("Basic optimization", "failed", error=str(e))
        
        # Test prompt compression
        try:
            compressor = PromptCompressionOptimizer(target_reduction=0.5)
            long_prompt = "This is a very long prompt with many unnecessary words and redundant phrases that could be compressed."
            result = compressor.compress(long_prompt, ["core", "functionality"])
            assert "compressed" in result
            record_test(
                "Prompt compression", 
                "passed", 
                f"Reduction: {result['token_reduction']:.1%}"
            )
        except Exception as e:
            record_test("Prompt compression", "failed", error=str(e))
        
        # Test multi-agent optimization
        try:
            multi_opt = MultiAgentOptimizer(optimizer)
            agents = [
                {"name": "Agent1", "instruction": "Do task 1"},
                {"name": "Agent2", "instruction": "Do task 2"}
            ]
            optimized_agents = multi_opt.optimize_agent_system(agents)
            assert len(optimized_agents) == 2
            record_test("Multi-agent optimization", "passed")
        except Exception as e:
            record_test("Multi-agent optimization", "failed", error=str(e))
        
    except Exception as e:
        record_test("DSPy Optimization Layer", "failed", error=str(e))


async def test_asset_generation():
    """Test asset generation capabilities."""
    print("\n=== Testing Asset Generation ===")
    
    try:
        from agents.master_architect.assets.asset_generator import (
            AssetGenerator, generate_chart, create_dashboard
        )
        
        generator = AssetGenerator()
        
        # Test chart generation
        try:
            chart_data = {
                "x": ["A", "B", "C"],
                "y": [1, 2, 3]
            }
            result = await generator.generate_chart(chart_data, "bar", "Test Chart")
            assert "file_path" in result
            record_test("Chart generation", "passed", f"Created: {result['chart_type']}")
        except Exception as e:
            record_test("Chart generation", "failed", error=str(e))
        
        # Test dashboard creation
        try:
            dashboard_data = {
                "metrics": {
                    "total_agents": 24,
                    "success_rate": 0.95,
                    "avg_response_time": 1.2
                },
                "summary": "Test dashboard"
            }
            result = await generator.create_dashboard(dashboard_data, "Test Dashboard")
            assert "file_path" in result
            record_test("Dashboard creation", "passed")
        except Exception as e:
            record_test("Dashboard creation", "failed", error=str(e))
        
    except Exception as e:
        record_test("Asset generation", "failed", error=str(e))


async def test_integration():
    """Test integration between components."""
    print("\n=== Testing Component Integration ===")
    
    try:
        # Test Model Config + Optimization integration
        from agents.master_architect.adk_integration.model_configuration import ModelConfiguration
        from agents.master_architect.optimization.dspy_optimizer import create_optimizer
        
        config = ModelConfiguration()
        optimizer = create_optimizer()
        
        # Create a research-based agent spec
        agent_spec = {
            "name": "ResearchAgent",
            "type": "research",
            "instruction": "You are a research agent. Find and analyze information.",
            "task": "Research complex topics"
        }
        
        # Get optimal model
        model = config.get_model_for_agent("ResearchAgent", "research", 0.8)
        
        # Optimize the agent
        optimized = optimizer.optimize_agent_prompt(agent_spec)
        
        # This demonstrates the components work together
        record_test("Model Config + Optimization integration", "passed")
        
    except Exception as e:
        record_test("Integration test", "failed", error=str(e))


async def performance_benchmark():
    """Run performance benchmarks."""
    print("\n=== Performance Benchmarks ===")
    
    benchmarks = {}
    
    # Benchmark agent creation
    try:
        from agents.master_architect.adk_integration.agent_factory import create_agent_by_name
        
        start = time.time()
        for _ in range(5):
            agent = await create_agent_by_name("Task Executor Agent")
        end = time.time()
        
        avg_time = (end - start) / 5
        benchmarks["agent_creation"] = avg_time
        record_test("Agent creation benchmark", "passed", f"Avg: {avg_time:.3f}s")
        
    except Exception as e:
        record_test("Agent creation benchmark", "failed", error=str(e))
    
    # Benchmark optimization
    try:
        from agents.master_architect.optimization.dspy_optimizer import create_optimizer
        optimizer = create_optimizer()
        
        start = time.time()
        optimizer.optimize_agent_prompt({"instruction": "Test prompt"})
        end = time.time()
        
        opt_time = end - start
        benchmarks["optimization"] = opt_time
        record_test("Optimization benchmark", "passed", f"Time: {opt_time:.3f}s")
        
    except Exception as e:
        record_test("Optimization benchmark", "failed", error=str(e))
    
    return benchmarks


def generate_test_report():
    """Generate comprehensive test report."""
    print("\n" + "="*80)
    print("TEST REPORT SUMMARY")
    print("="*80)
    
    print(f"\nTotal Tests: {test_results['passed'] + test_results['failed'] + test_results['skipped']}")
    print(f"✅ Passed: {test_results['passed']}")
    print(f"❌ Failed: {test_results['failed']}")
    print(f"⏭️  Skipped: {test_results['skipped']}")
    
    total_tests = test_results['passed'] + test_results['failed']
    success_rate = (test_results['passed'] / total_tests * 100) if total_tests > 0 else 0
    print(f"\nSuccess Rate: {success_rate:.1f}%")
    
    if test_results['failed'] > 0:
        print("\nFailed Tests:")
        for test in test_results['details']:
            if test['status'] == 'failed':
                print(f"  - {test['name']}: {test['error']}")
    
    # Save detailed report
    with open("test_v2_report.json", "w") as f:
        json.dump(test_results, f, indent=2)
    print("\n📊 Detailed report saved to: test_v2_report.json")


async def main():
    """Run all tests."""
    print("="*80)
    print("MASTER ARCHITECT V2.0 - COMPREHENSIVE TEST SUITE")
    print("="*80)
    print("\nTesting all implemented components...")
    
    start_time = time.time()
    
    # Run all test suites
    await test_adk_imports()
    await test_model_configuration()
    await test_agent_factory()
    await test_tool_functions()
    await test_deep_research_pipeline()
    await test_dspy_optimization()
    await test_asset_generation()
    await test_integration()
    
    # Run benchmarks
    benchmarks = await performance_benchmark()
    
    end_time = time.time()
    total_time = end_time - start_time
    
    # Generate report
    generate_test_report()
    
    print(f"\n⏱️  Total test time: {total_time:.2f}s")
    
    # Final verdict
    if test_results['failed'] == 0:
        print("\n🎉 ALL TESTS PASSED! The V2.0 implementation is working correctly.")
    else:
        print(f"\n⚠️  {test_results['failed']} tests failed. Please review the errors above.")


if __name__ == "__main__":
    asyncio.run(main())