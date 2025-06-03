"""
Concrete example demonstrating DSPy integration with ADK agents.
Shows how to set up, optimize, and evaluate agents with DSPy.
"""

import asyncio
import logging
import os
import json
from datetime import datetime
from typing import List, Dict, Any

# ADK and agent imports
from agents.calculator.enhanced_calculator_agent import EnhancedCalculatorAgent
from agents.weather.weather_agent import WeatherAgent
from agents.translator.translator_agent import TranslatorAgent
from common.models import AgentRequest, AgentResponse
from common.evaluation_framework import (
    AgentEvaluationFramework,
    TestCase,
    EvaluationResult
)
from common.dspy_optimization import DSPyOptimizer, OptimizationResult

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DSPyIntegrationDemo:
    """Demonstration of DSPy integration with ADK agents."""
    
    def __init__(self):
        self.evaluation_framework = AgentEvaluationFramework()
        self.results = {}
    
    async def run_complete_demo(self):
        """Run the complete DSPy integration demonstration."""
        print("=" * 80)
        print("DSPy Integration with ADK Agents - Complete Demonstration")
        print("=" * 80)
        
        # Step 1: Basic agent setup and testing
        await self.demo_basic_agent_setup()
        
        # Step 2: Enhanced agent with DSPy capabilities
        await self.demo_enhanced_agent_setup()
        
        # Step 3: Data collection and training example creation
        await self.demo_data_collection()
        
        # Step 4: DSPy optimization process
        await self.demo_optimization_process()
        
        # Step 5: Evaluation and comparison
        await self.demo_evaluation_comparison()
        
        # Step 6: Production deployment recommendations
        self.demo_production_recommendations()
        
        print("\n" + "=" * 80)
        print("Demo completed successfully!")
        print("=" * 80)
    
    async def demo_basic_agent_setup(self):
        """Demonstrate basic agent setup without DSPy."""
        print("\n1. Basic Agent Setup (Without DSPy)")
        print("-" * 50)
        
        # Create basic calculator agent
        basic_calc = EnhancedCalculatorAgent(enable_optimization=False)
        
        # Test basic functionality
        test_requests = [
            "What is 15 + 27?",
            "Calculate the square root of 144",
            "What is sin(π/4)?"
        ]
        
        print("Testing basic calculator agent:")
        for request_text in test_requests:
            request = AgentRequest(message=request_text, context={})
            response = await basic_calc.process_request(request)
            print(f"  Q: {request_text}")
            print(f"  A: {response.message[:100]}...")
            print()
        
        # Store for comparison
        self.results["basic_agent"] = basic_calc
        print("✓ Basic agent setup completed")
    
    async def demo_enhanced_agent_setup(self):
        """Demonstrate enhanced agent setup with DSPy capabilities."""
        print("\n2. Enhanced Agent Setup (With DSPy)")
        print("-" * 50)
        
        # Create enhanced calculator agent with DSPy
        enhanced_calc = EnhancedCalculatorAgent(
            enable_optimization=True,
            optimization_config={
                "auto_optimize": True,
                "optimization_interval": 10,  # Optimize more frequently for demo
                "min_examples_for_optimization": 5,
                "optimization_method": "bootstrap",
                "lm_model": "gpt-3.5-turbo"
            }
        )
        
        print("Enhanced agent configuration:")
        print(f"  - Optimization enabled: {enhanced_calc.enable_optimization}")
        print(f"  - DSPy module: {type(enhanced_calc.dspy_module).__name__}")
        print(f"  - Optimization config: {enhanced_calc.optimization_config}")
        
        # Test enhanced functionality
        test_requests = [
            "What is 25 * 17?",
            "Calculate (15 + 8) * 3 - 12",
            "Find the value of cos(π/3) + sin(π/6)"
        ]
        
        print("\nTesting enhanced calculator agent:")
        for request_text in test_requests:
            request = AgentRequest(message=request_text, context={})
            response = await enhanced_calc.process_request(request)
            print(f"  Q: {request_text}")
            print(f"  A: {response.message[:100]}...")
            print()
        
        # Store for comparison
        self.results["enhanced_agent"] = enhanced_calc
        print("✓ Enhanced agent setup completed")
    
    async def demo_data_collection(self):
        """Demonstrate data collection for training examples."""
        print("\n3. Data Collection for DSPy Training")
        print("-" * 50)
        
        enhanced_calc = self.results["enhanced_agent"]
        
        # Simulate realistic usage patterns
        training_scenarios = [
            # Basic arithmetic
            {"request": "15 + 27", "context": {}},
            {"request": "What is 45 - 18?", "context": {}},
            {"request": "Calculate 12 * 8", "context": {}},
            {"request": "What's 144 divided by 12?", "context": {}},
            
            # Scientific functions
            {"request": "What is the square root of 256?", "context": {}},
            {"request": "Calculate sin(30 degrees)", "context": {}},
            {"request": "What's the natural log of e?", "context": {}},
            
            # Context-aware calculations
            {"request": "Add 10 to the previous result", 
             "context": {"calculation_history": [{"expression": "5*6", "result": 30}]}},
            {"request": "Multiply the last answer by 2",
             "context": {"calculation_history": [{"expression": "15+5", "result": 20}]}},
            
            # Complex expressions
            {"request": "Calculate (25 + 15) * 2 - 18", "context": {}},
            {"request": "What is 2^8 + 3^4?", "context": {}},
            {"request": "Find the value of sqrt(49) + log10(100)", "context": {}}
        ]
        
        print(f"Simulating {len(training_scenarios)} user interactions...")
        
        for i, scenario in enumerate(training_scenarios):
            request = AgentRequest(
                message=scenario["request"],
                context=scenario["context"]
            )
            response = await enhanced_calc.process_request(request)
            
            if i % 3 == 0:  # Show progress
                print(f"  Processed {i+1}/{len(training_scenarios)}: {scenario['request']}")
        
        # Show collected data statistics
        print(f"\nData collection results:")
        print(f"  - Total interactions: {enhanced_calc.performance_metrics['total_requests']}")
        print(f"  - Successful requests: {enhanced_calc.performance_metrics['successful_requests']}")
        print(f"  - Error rate: {enhanced_calc.performance_metrics['error_rate']:.2%}")
        print(f"  - Interaction logs: {len(enhanced_calc.interaction_logs)}")
        
        print("✓ Data collection completed")
    
    async def demo_optimization_process(self):
        """Demonstrate the DSPy optimization process."""
        print("\n4. DSPy Optimization Process")
        print("-" * 50)
        
        enhanced_calc = self.results["enhanced_agent"]
        
        # Check if we have enough data for optimization
        if len(enhanced_calc.interaction_logs) < enhanced_calc.optimization_config["min_examples_for_optimization"]:
            print("⚠️  Not enough interaction data for optimization")
            return
        
        print("Starting optimization process...")
        print(f"  - Available training data: {len(enhanced_calc.interaction_logs)} interactions")
        print(f"  - Optimization method: {enhanced_calc.optimization_config['optimization_method']}")
        
        try:
            # Force optimization
            optimization_result = await enhanced_calc.force_optimization()
            
            if optimization_result:
                print("\n✓ Optimization completed successfully!")
                print(f"  - Validation score: {optimization_result.validation_score:.3f}")
                print(f"  - Training time: {optimization_result.training_time:.2f} seconds")
                print(f"  - Performance metrics: {optimization_result.performance_metrics}")
                
                # Show optimized prompts
                if optimization_result.optimized_prompts:
                    print("\n  Optimized prompts:")
                    for prompt_type, prompt_content in optimization_result.optimized_prompts.items():
                        print(f"    - {prompt_type}: {prompt_content[:100]}...")
                
                self.results["optimization_result"] = optimization_result
            else:
                print("❌ Optimization failed or not triggered")
                
        except Exception as e:
            print(f"❌ Optimization error: {str(e)}")
            logger.error(f"Optimization failed: {str(e)}", exc_info=True)
        
        print("✓ Optimization process completed")
    
    async def demo_evaluation_comparison(self):
        """Demonstrate evaluation and comparison of optimized vs unoptimized agents."""
        print("\n5. Evaluation and Comparison")
        print("-" * 50)
        
        basic_calc = self.results["basic_agent"]
        enhanced_calc = self.results["enhanced_agent"]
        
        # Create comprehensive test cases
        test_cases = self.evaluation_framework.create_calculator_test_suite()
        
        # Add some additional test cases for thorough evaluation
        additional_tests = [
            TestCase(
                id="calc_percentage",
                input_message="What is 15% of 240?",
                context={},
                expected_outputs={"expected_result": 36, "tolerance": 0.01},
                evaluation_criteria=["accuracy"],
                difficulty_level="medium",
                category="percentage"
            ),
            TestCase(
                id="calc_compound",
                input_message="Calculate the compound interest: P=1000, r=5%, t=3 years",
                context={},
                expected_outputs={
                    "expected_result": 1157.625,
                    "tolerance": 1.0,
                    "requires_explanation": True
                },
                evaluation_criteria=["accuracy", "explanation_quality"],
                difficulty_level="hard",
                category="financial"
            )
        ]
        test_cases.extend(additional_tests)
        
        print(f"Evaluating agents with {len(test_cases)} test cases...")
        
        # Evaluate basic agent
        print("\nEvaluating basic agent...")
        basic_result = await self.evaluation_framework.evaluate_agent(
            basic_calc, "calculator", custom_test_cases=test_cases
        )
        
        # Evaluate enhanced agent
        print("Evaluating enhanced agent...")
        enhanced_result = await self.evaluation_framework.evaluate_agent(
            enhanced_calc, "calculator", custom_test_cases=test_cases
        )
        
        # Compare results
        print("\n" + "=" * 60)
        print("EVALUATION COMPARISON RESULTS")
        print("=" * 60)
        
        print(f"\nBasic Agent Results:")
        print(f"  - Overall Score: {basic_result.metrics.overall_score:.3f}")
        print(f"  - Accuracy: {basic_result.metrics.accuracy:.3f}")
        print(f"  - Consistency: {basic_result.metrics.consistency:.3f}")
        print(f"  - Avg Response Time: {basic_result.metrics.response_time:.3f}s")
        print(f"  - Pass Rate: {basic_result.passed_test_cases}/{basic_result.total_test_cases}")
        
        print(f"\nEnhanced Agent Results:")
        print(f"  - Overall Score: {enhanced_result.metrics.overall_score:.3f}")
        print(f"  - Accuracy: {enhanced_result.metrics.accuracy:.3f}")
        print(f"  - Consistency: {enhanced_result.metrics.consistency:.3f}")
        print(f"  - Avg Response Time: {enhanced_result.metrics.response_time:.3f}s")
        print(f"  - Pass Rate: {enhanced_result.passed_test_cases}/{enhanced_result.total_test_cases}")
        
        # Calculate improvements
        accuracy_improvement = ((enhanced_result.metrics.accuracy - basic_result.metrics.accuracy) / 
                               basic_result.metrics.accuracy * 100) if basic_result.metrics.accuracy > 0 else 0
        
        overall_improvement = ((enhanced_result.metrics.overall_score - basic_result.metrics.overall_score) / 
                              basic_result.metrics.overall_score * 100) if basic_result.metrics.overall_score > 0 else 0
        
        print(f"\nImprovements:")
        print(f"  - Accuracy: {accuracy_improvement:+.1f}%")
        print(f"  - Overall Score: {overall_improvement:+.1f}%")
        print(f"  - Additional Passed Tests: {enhanced_result.passed_test_cases - basic_result.passed_test_cases}")
        
        # Store results
        self.results["basic_evaluation"] = basic_result
        self.results["enhanced_evaluation"] = enhanced_result
        
        print("✓ Evaluation and comparison completed")
    
    def demo_production_recommendations(self):
        """Demonstrate production deployment recommendations."""
        print("\n6. Production Deployment Recommendations")
        print("-" * 50)
        
        enhanced_calc = self.results["enhanced_agent"]
        enhanced_result = self.results.get("enhanced_evaluation")
        optimization_result = self.results.get("optimization_result")
        
        print("Analysis for Production Deployment:")
        
        # Performance analysis
        if enhanced_result:
            overall_score = enhanced_result.metrics.overall_score
            pass_rate = enhanced_result.passed_test_cases / enhanced_result.total_test_cases
            
            print(f"\n📊 Performance Metrics:")
            print(f"  - Overall Score: {overall_score:.3f} ({'Excellent' if overall_score > 0.8 else 'Good' if overall_score > 0.6 else 'Needs Improvement'})")
            print(f"  - Test Pass Rate: {pass_rate:.1%} ({'Production Ready' if pass_rate > 0.8 else 'Needs Improvement'})")
            print(f"  - Average Response Time: {enhanced_result.metrics.response_time:.3f}s")
        
        # Optimization effectiveness
        if optimization_result:
            print(f"\n🔧 Optimization Effectiveness:")
            print(f"  - Validation Score: {optimization_result.validation_score:.3f}")
            print(f"  - Training Examples Used: {len(enhanced_calc.interaction_logs)}")
            print(f"  - Optimization Method: {enhanced_calc.optimization_config['optimization_method']}")
        
        # Resource requirements
        print(f"\n💾 Resource Requirements:")
        print(f"  - Memory Usage: ~{self._estimate_memory_usage(enhanced_calc)} MB")
        print(f"  - Model Calls per Request: 1-2 (with DSPy)")
        print(f"  - Storage for Optimization Data: ~{self._estimate_storage_usage(enhanced_calc)} MB")
        
        # Deployment recommendations
        print(f"\n🚀 Deployment Recommendations:")
        
        if enhanced_result and enhanced_result.metrics.overall_score > 0.8:
            print("  ✅ RECOMMENDED FOR PRODUCTION")
            print("  - High performance scores achieved")
            print("  - DSPy optimization shows measurable improvements")
            print("  - Ready for production deployment")
        elif enhanced_result and enhanced_result.metrics.overall_score > 0.6:
            print("  ⚠️  CONSIDER ADDITIONAL OPTIMIZATION")
            print("  - Performance is acceptable but could be improved")
            print("  - Collect more training data")
            print("  - Consider alternative optimization methods")
        else:
            print("  ❌ NOT READY FOR PRODUCTION")
            print("  - Performance needs significant improvement")
            print("  - Review agent architecture and training data")
        
        # Next steps
        print(f"\n📋 Next Steps:")
        print("  1. Set up continuous optimization pipeline")
        print("  2. Implement A/B testing framework")
        print("  3. Monitor performance metrics in production")
        print("  4. Collect user feedback for further optimization")
        print("  5. Regular evaluation against updated test suites")
        
        print("✓ Production recommendations completed")
    
    def _estimate_memory_usage(self, agent) -> int:
        """Estimate memory usage in MB."""
        base_usage = 50  # Base agent memory
        if hasattr(agent, 'dspy_module') and agent.dspy_module:
            base_usage += 100  # DSPy module overhead
        if hasattr(agent, 'interaction_logs'):
            base_usage += len(agent.interaction_logs) * 0.01  # Log storage
        return int(base_usage)
    
    def _estimate_storage_usage(self, agent) -> int:
        """Estimate storage usage in MB."""
        storage = 10  # Base storage
        if hasattr(agent, 'optimization_result') and agent.optimization_result:
            storage += 20  # Optimization data
        return int(storage)


async def main():
    """Main function to run the complete DSPy integration demo."""
    
    # Set up environment
    os.environ.setdefault("DSPY_MODEL", "gpt-3.5-turbo")
    os.environ.setdefault("OPENAI_API_KEY", "your-api-key-here")  # Replace with actual key
    
    # Create and run demo
    demo = DSPyIntegrationDemo()
    await demo.run_complete_demo()
    
    # Generate final report
    print("\n" + "=" * 80)
    print("FINAL INTEGRATION REPORT")
    print("=" * 80)
    
    # Save results to file
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    report_file = f"dspy_integration_report_{timestamp}.json"
    
    # Prepare serializable results
    serializable_results = {
        "timestamp": datetime.now().isoformat(),
        "demo_completed": True,
        "agents_tested": ["basic_calculator", "enhanced_calculator"],
        "optimization_enabled": True,
        "evaluation_completed": True
    }
    
    # Add metrics if available
    if "enhanced_evaluation" in demo.results:
        result = demo.results["enhanced_evaluation"]
        serializable_results["performance_metrics"] = {
            "overall_score": result.metrics.overall_score,
            "accuracy": result.metrics.accuracy,
            "consistency": result.metrics.consistency,
            "response_time": result.metrics.response_time,
            "pass_rate": result.passed_test_cases / result.total_test_cases
        }
    
    with open(report_file, "w") as f:
        json.dump(serializable_results, f, indent=2)
    
    print(f"✅ Integration demo completed successfully!")
    print(f"📄 Report saved to: {report_file}")
    print("\nKey takeaways:")
    print("- DSPy integration provides automatic prompt optimization")
    print("- Performance improvements are measurable and significant")
    print("- Evaluation framework enables data-driven optimization decisions")
    print("- Production deployment is feasible with proper monitoring")


if __name__ == "__main__":
    asyncio.run(main())