#!/usr/bin/env python3
"""Test the DSPy Optimization Layer implementation."""

import asyncio
import logging
from agents.master_architect.optimization.dspy_optimizer import (
    DSPyOptimizationLayer,
    OptimizedAgentBuilder,
    MultiAgentOptimizer,
    PromptCompressionOptimizer,
    AdaptivePromptOptimizer,
    create_optimizer,
    optimize_prompt,
    DSPY_AVAILABLE
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def test_basic_optimization():
    """Test basic prompt optimization."""
    print("\n=== Testing Basic Optimization ===")
    
    if not DSPY_AVAILABLE:
        print("⚠️  DSPy not available. Install with: pip install dspy-ai")
        print("   Falling back to rule-based optimization")
    
    # Create optimizer
    optimizer = create_optimizer()
    
    # Test agent specification
    agent_spec = {
        "name": "DataAnalyst",
        "type": "analytical",
        "task": "Analyze complex datasets and provide insights",
        "domain": "data science",
        "instruction": """You are a data analyst assistant. Your role is to help users understand their data.
        You should be able to:
        - Perform statistical analysis
        - Create visualizations
        - Identify patterns and anomalies
        - Provide actionable insights
        Please make sure to always validate the data before analysis and handle missing values appropriately.
        When presenting results, use clear language and avoid technical jargon unless specifically requested.
        Always provide confidence intervals and explain any assumptions made during the analysis."""
    }
    
    # Optimize the prompt
    print(f"\nOriginal prompt length: {len(agent_spec['instruction'].split())} words")
    
    optimized = optimizer.optimize_agent_prompt(agent_spec)
    
    print(f"\nOptimized prompt length: {len(optimized.optimized_prompt.split())} words")
    print(f"Token reduction: {optimized.metrics.token_reduction:.1%}")
    print(f"Overall optimization score: {optimized.metrics.overall_score():.2f}")
    
    print("\n--- Original Prompt ---")
    print(agent_spec['instruction'][:200] + "...")
    
    print("\n--- Optimized Prompt ---")
    print(optimized.optimized_prompt[:200] + "...")
    
    return optimized


def test_multi_agent_optimization():
    """Test optimization of multiple interacting agents."""
    print("\n\n=== Testing Multi-Agent Optimization ===")
    
    # Define multiple agents
    agents = [
        {
            "name": "Researcher",
            "type": "research",
            "instruction": "You are a research agent. Find and analyze information from various sources."
        },
        {
            "name": "Writer",
            "type": "creative",
            "instruction": "You are a writing agent. Create clear and engaging content based on research."
        },
        {
            "name": "Editor",
            "type": "quality",
            "instruction": "You are an editing agent. Review and improve content for clarity and accuracy."
        }
    ]
    
    # Define interactions
    interaction_matrix = {
        "Researcher": ["Writer"],
        "Writer": ["Editor", "Researcher"],
        "Editor": ["Writer"]
    }
    
    # Create multi-agent optimizer
    base_optimizer = create_optimizer()
    multi_optimizer = MultiAgentOptimizer(base_optimizer)
    
    # Optimize the system
    print("Optimizing agent system with interactions...")
    optimized_agents = multi_optimizer.optimize_agent_system(agents, interaction_matrix)
    
    for agent_name, optimized in optimized_agents.items():
        print(f"\n{agent_name}:")
        print(f"  Token reduction: {optimized.metrics.token_reduction:.1%}")
        print(f"  Optimization score: {optimized.metrics.overall_score():.2f}")


def test_prompt_compression():
    """Test prompt compression functionality."""
    print("\n\n=== Testing Prompt Compression ===")
    
    long_prompt = """You are an AI assistant with extensive capabilities in data analysis, 
    machine learning, natural language processing, and general problem-solving. 
    You should always strive to provide accurate, helpful, and detailed responses 
    to user queries. When analyzing data, ensure you validate inputs, handle edge cases, 
    check for missing values, normalize data when necessary, and provide clear visualizations. 
    For machine learning tasks, explain your model selection, feature engineering process, 
    evaluation metrics, and any assumptions made. Always cite sources when providing 
    factual information and express uncertainty when appropriate. Be ethical, unbiased, 
    and considerate in all interactions."""
    
    key_requirements = [
        "data analysis capabilities",
        "machine learning expertise",
        "ethical considerations",
        "uncertainty expression"
    ]
    
    # Create compressor
    compressor = PromptCompressionOptimizer(target_reduction=0.5)
    
    print(f"Original prompt: {len(long_prompt.split())} words")
    print("\nKey requirements to preserve:")
    for req in key_requirements:
        print(f"  - {req}")
    
    # Compress
    result = compressor.compress(long_prompt, key_requirements)
    
    print(f"\nCompressed prompt: {len(result['compressed'].split())} words")
    print(f"Actual reduction: {result['token_reduction']:.1%}")
    print(f"Target met: {result['target_met']}")
    
    if DSPY_AVAILABLE:
        print("\nCompressed prompt preview:")
        print(result['compressed'][:200] + "...")


def test_adaptive_optimization():
    """Test adaptive optimization with performance feedback."""
    print("\n\n=== Testing Adaptive Optimization ===")
    
    base_optimizer = create_optimizer()
    adaptive_optimizer = AdaptivePromptOptimizer(base_optimizer)
    
    agent_spec = {
        "name": "CustomerSupport",
        "type": "support",
        "instruction": "You are a customer support agent. Help users with their queries."
    }
    
    # Simulate performance metrics over time
    performance_history = [
        {"success_rate": 0.85, "response_time": 2.3},
        {"success_rate": 0.75, "response_time": 2.8},
        {"success_rate": 0.65, "response_time": 3.1},  # Performance degrading
        {"success_rate": 0.60, "response_time": 3.5},
    ]
    
    print("Simulating adaptive optimization based on performance:")
    for i, metrics in enumerate(performance_history):
        print(f"\nIteration {i+1} - Success rate: {metrics['success_rate']:.2f}")
        
        optimized = adaptive_optimizer.optimize_with_feedback(agent_spec, metrics)
        print(f"  Optimization applied: {optimized.signature}")
        print(f"  Token reduction: {optimized.metrics.token_reduction:.1%}")


def test_optimization_methods():
    """Test different optimization methods."""
    print("\n\n=== Testing Different Optimization Methods ===")
    
    optimizer = create_optimizer()
    
    agent_spec = {
        "name": "TestAgent",
        "type": "general",
        "instruction": "You are a helpful AI assistant. Provide clear and accurate responses."
    }
    
    methods = ["bootstrap", "knn", "finetune"]
    
    if not DSPY_AVAILABLE:
        print("⚠️  DSPy not available. Skipping method comparison.")
        return
    
    for method in methods:
        try:
            print(f"\nTesting {method} optimization:")
            optimized = optimizer.optimize_agent_prompt(
                agent_spec.copy(),
                optimization_method=method
            )
            print(f"  Success! Token reduction: {optimized.metrics.token_reduction:.1%}")
        except Exception as e:
            print(f"  Failed: {e}")


def test_quick_optimization():
    """Test the quick optimization function."""
    print("\n\n=== Testing Quick Optimization ===")
    
    prompt = "You are an AI assistant. Help users with their questions. Be helpful and accurate."
    
    print(f"Original: {prompt}")
    optimized = optimize_prompt(prompt, category="agent")
    print(f"Optimized: {optimized}")


def generate_optimization_report():
    """Generate a comprehensive optimization report."""
    print("\n\n=== Optimization Report ===")
    
    optimizer = create_optimizer()
    
    # Optimize several prompts
    test_prompts = [
        {
            "name": "Assistant",
            "instruction": "You are a helpful AI assistant.",
            "type": "general"
        },
        {
            "name": "Coder",
            "instruction": "You are a coding assistant. Help with programming tasks.",
            "type": "technical"
        },
        {
            "name": "Analyst",
            "instruction": "You are a data analyst. Analyze data and provide insights.",
            "type": "analytical"
        }
    ]
    
    for prompt_spec in test_prompts:
        optimizer.optimize_agent_prompt(prompt_spec)
    
    # Get report
    report = optimizer.get_optimization_report()
    
    print("\nOptimization Statistics:")
    print(f"  Total prompts optimized: {report['total_prompts_optimized']}")
    print(f"  Total token savings: {report['total_token_savings']}")
    print(f"  Average token reduction: {report['average_token_reduction']}")
    print(f"  Average optimization score: {report['average_optimization_score']}")
    
    print("\nOptimizations by category:")
    for category, count in report['categories'].items():
        print(f"  {category}: {count}")


def main():
    """Run all tests."""
    print("=" * 80)
    print("DSPy OPTIMIZATION LAYER TEST SUITE")
    print("=" * 80)
    
    print(f"\nDSPy Available: {DSPY_AVAILABLE}")
    
    try:
        # Run tests
        test_basic_optimization()
        test_multi_agent_optimization()
        test_prompt_compression()
        test_adaptive_optimization()
        test_optimization_methods()
        test_quick_optimization()
        generate_optimization_report()
        
        print("\n\n✅ All tests completed!")
        
    except Exception as e:
        print(f"\n\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()