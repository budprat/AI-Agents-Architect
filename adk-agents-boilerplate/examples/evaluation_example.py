#!/usr/bin/env python3
"""
Example: Evaluation Framework Usage
Demonstrates testing agents, collecting metrics, and generating reports.
"""

import asyncio
from agents import AgentFactory
from evaluation import Evaluator, TestSuite, MetricsCollector, metrics_collector


async def example_basic_evaluation():
    """Example: Basic agent evaluation."""
    print("=== Basic Evaluation Example ===")
    
    # Create evaluator and test suite
    evaluator = Evaluator()
    suite = TestSuite("calculator_tests")
    
    # Add test cases
    test_cases = [
        {"name": "addition", "input": "What is 5 + 3?", "expected": "8"},
        {"name": "multiplication", "input": "Calculate 7 * 6", "expected": "42"},
        {"name": "percentage", "input": "What is 20% of 150?", "expected": "30"},
        {"name": "complex", "input": "Solve (10 + 5) * 2", "expected": "30"},
    ]
    
    # Get calculator agent
    agent_wrapper = AgentFactory.create("calculator")
    agent = agent_wrapper.agent
    
    # Run evaluation
    results = await evaluator.evaluate_agent(
        agent,
        test_cases,
        evaluation_type="contains"
    )
    
    print(f"Total tests: {results['total_tests']}")
    print(f"Passed: {results['passed']}")
    print(f"Failed: {results['failed']}")
    print(f"Success rate: {results['success_rate']:.1%}")
    print(f"Average execution time: {results['average_execution_time']:.3f}s")


async def example_comprehensive_testing():
    """Example: Comprehensive testing with standard test suite."""
    print("\n=== Comprehensive Testing Example ===")
    
    evaluator = Evaluator()
    suite = TestSuite("comprehensive")
    
    # Create standard test suites for multiple agents
    suite.create_standard_test_suite("calculator")
    suite.create_standard_test_suite("weather")
    suite.create_standard_test_suite("translator")
    
    print(f"Total test cases: {len(suite)}")
    print(f"Test groups: {list(suite.test_groups.keys())}")
    
    # Evaluate calculator agent
    agent_wrapper = AgentFactory.create("calculator")
    agent = agent_wrapper.agent
    
    calculator_tests = suite.get_tests_by_tag("calculator")
    results = await evaluator.evaluate_agent(agent, calculator_tests)
    
    # Generate report
    report = evaluator.generate_report("text")
    print("\n" + report)


async def example_benchmark_testing():
    """Example: Performance benchmark testing."""
    print("\n=== Benchmark Testing Example ===")
    
    evaluator = Evaluator()
    suite = TestSuite("benchmark")
    
    # Generate benchmark suite
    suite.generate_benchmark_suite()
    
    # Get performance tests
    perf_tests = suite.get_tests_by_tag("performance")
    print(f"Performance tests: {len(perf_tests)}")
    
    # Test calculator agent performance
    agent_wrapper = AgentFactory.create("calculator")
    agent = agent_wrapper.agent
    
    results = await evaluator.evaluate_agent(
        agent,
        perf_tests,
        evaluation_type="response_time"
    )
    
    print(f"Performance test results:")
    print(f"  Average response time: {results['average_execution_time']:.3f}s")
    print(f"  Success rate: {results['success_rate']:.1%}")


async def example_metrics_collection():
    """Example: Collect metrics during agent execution."""
    print("\n=== Metrics Collection Example ===")
    
    # Reset metrics
    metrics_collector.reset_metrics()
    
    # Create agents
    calculator = AgentFactory.create("calculator").agent
    weather = AgentFactory.create("weather").agent
    
    # Simulate multiple requests
    requests = [
        (calculator, "What is 10 + 20?"),
        (weather, "What's the weather in London?"),
        (calculator, "Calculate 5 * 5"),
        (calculator, "What is 100 / 0?"),  # Error case
        (weather, "Temperature in Tokyo"),
    ]
    
    for agent, message in requests:
        # Record request start
        request_id = await metrics_collector.record_request_start(agent.name)
        
        # Execute request
        start_time = asyncio.get_event_loop().time()
        try:
            response = await agent._run_agent(message, {}, f"metrics_session_{request_id}")
            success = response.get("status") == "success"
            error_type = None
        except Exception as e:
            success = False
            error_type = type(e).__name__
        
        execution_time = asyncio.get_event_loop().time() - start_time
        
        # Record request end
        await metrics_collector.record_request_end(
            agent.name,
            request_id,
            execution_time,
            success,
            error_type
        )
    
    # Get metrics report
    print("\n" + metrics_collector.get_summary_report())


async def example_report_generation():
    """Example: Generate different report formats."""
    print("\n=== Report Generation Example ===")
    
    evaluator = Evaluator()
    suite = TestSuite("report_demo")
    
    # Run some tests
    suite.create_standard_test_suite("calculator")
    agent = AgentFactory.create("calculator").agent
    
    await evaluator.evaluate_agent(
        agent,
        suite.test_cases[:3],  # Just a few tests
        evaluation_type="exact_match"
    )
    
    # Generate different report formats
    print("\n--- Text Report ---")
    print(evaluator.generate_report("text"))
    
    print("\n--- Markdown Report Preview ---")
    markdown_report = evaluator.generate_report("markdown")
    print(markdown_report[:500] + "...")
    
    # Save reports
    with open("examples/evaluation_report.md", "w") as f:
        f.write(markdown_report)
    print("\nMarkdown report saved to examples/evaluation_report.md")


async def example_custom_evaluation():
    """Example: Custom evaluation function."""
    print("\n=== Custom Evaluation Example ===")
    
    evaluator = Evaluator()
    
    # Register custom evaluation function
    def eval_length_limit(actual: str, expected: str, response: dict) -> bool:
        """Check if response is within length limit."""
        max_length = int(expected) if expected else 100
        return len(actual) <= max_length
    
    evaluator.register_evaluation("length_limit", eval_length_limit)
    
    # Test with length limit
    test_cases = [
        {"name": "short_response", "input": "Say hello", "expected": "20"},  # Max 20 chars
        {"name": "long_response", "input": "Explain quantum computing in detail", "expected": "50"},
    ]
    
    agent = AgentFactory.create("translator").agent
    results = await evaluator.evaluate_agent(
        agent,
        test_cases,
        evaluation_type="length_limit"
    )
    
    print(f"Length limit test results:")
    print(f"  Passed: {results['passed']}/{results['total_tests']}")


async def main():
    """Run all examples."""
    await example_basic_evaluation()
    await example_comprehensive_testing()
    await example_benchmark_testing()
    await example_metrics_collection()
    await example_report_generation()
    await example_custom_evaluation()


if __name__ == "__main__":
    asyncio.run(main())