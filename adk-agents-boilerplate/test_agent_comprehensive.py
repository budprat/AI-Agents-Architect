#!/usr/bin/env python3
"""
Comprehensive test for Data Analysis agent.
Tests the actual agent with mock dependencies.
"""

import sys
import os
import asyncio
import json
import pandas as pd
import numpy as np
from datetime import datetime
from typing import Dict, Any, List

# Add current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Create mock modules for missing dependencies
def create_mock_module(name, classes=None, functions=None):
    """Create a mock module with specified classes and functions."""
    module = type('MockModule', (), {})
    
    if classes:
        for class_name, methods in classes.items():
            class_methods = {}
            for method_name, method_impl in methods.items():
                class_methods[method_name] = method_impl
            
            mock_class = type(class_name, (), class_methods)
            setattr(module, class_name, mock_class)
    
    if functions:
        for func_name, func_impl in functions.items():
            setattr(module, func_name, func_impl)
    
    return module

# Mock the required modules
sys.modules['agents.base_agent'] = create_mock_module('base_agent', {
    'BaseAgent': {
        '__init__': lambda self, **kwargs: [
            setattr(self, k, v) for k, v in kwargs.items()
        ],
        'get_default_instruction': lambda self: "Test instruction",
        'get_capabilities': lambda self: ["test_capability"]
    }
})

sys.modules['agents.agent_factory'] = create_mock_module('agent_factory', {
    'AgentFactory': {
        'register': lambda name, cls: None
    }
})

sys.modules['common.models'] = create_mock_module('models', {
    'AgentRequest': {
        '__init__': lambda self, message, context: [
            setattr(self, 'message', message),
            setattr(self, 'context', context)
        ]
    },
    'AgentResponse': {
        '__init__': lambda self, message, status="success", data=None: [
            setattr(self, 'message', message),
            setattr(self, 'status', status),
            setattr(self, 'data', data or {})
        ]
    }
})

# Mock tool modules
mock_result = type('MockResult', (), {
    'success': True,
    'data': {},
    'error': None
})()

sys.modules['tools.tool_registry'] = create_mock_module('tool_registry', {
    'ToolRegistry': {
        'get': lambda name: None
    }
})

sys.modules['tools.data.data_processor'] = create_mock_module('data_processor', {
    'DataProcessorTool': {
        '__init__': lambda self: None,
        'execute': lambda self, **kwargs: mock_result
    }
})

sys.modules['tools.data.bigquery_tool'] = create_mock_module('bigquery_tool', {
    'BigQueryTool': {
        '__init__': lambda self: None
    }
})

sys.modules['tools.data.database_tool'] = create_mock_module('database_tool', {
    'DatabaseTool': {
        '__init__': lambda self: None
    }
})

# Import the actual agent
try:
    from agents.data_analysis.data_analysis_agent import DataAnalysisAgent
    AGENT_AVAILABLE = True
    print("✅ Successfully imported DataAnalysisAgent")
except ImportError as e:
    print(f"❌ Failed to import DataAnalysisAgent: {e}")
    AGENT_AVAILABLE = False


class AgentTestRunner:
    """Comprehensive test runner for Data Analysis agent."""
    
    def __init__(self):
        if AGENT_AVAILABLE:
            self.agent = DataAnalysisAgent()
        else:
            self.agent = None
        self.test_results = []
    
    def create_comprehensive_datasets(self):
        """Create comprehensive test datasets."""
        return {
            "sales_time_series": [
                {"date": "2024-01-01", "sales": 10000, "customers": 100, "region": "North"},
                {"date": "2024-02-01", "sales": 12000, "customers": 120, "region": "North"},
                {"date": "2024-03-01", "sales": 15000, "customers": 140, "region": "North"},
                {"date": "2024-04-01", "sales": 13000, "customers": 130, "region": "North"},
                {"date": "2024-01-01", "sales": 8000, "customers": 80, "region": "South"},
                {"date": "2024-02-01", "sales": 9000, "customers": 90, "region": "South"},
                {"date": "2024-03-01", "sales": 11000, "customers": 110, "region": "South"},
                {"date": "2024-04-01", "sales": 10500, "customers": 105, "region": "South"}
            ],
            
            "ab_test_results": [
                {"variant": "A", "conversions": 120, "visitors": 1000, "revenue": 12000},
                {"variant": "B", "conversions": 145, "visitors": 1000, "revenue": 14500},
                {"variant": "C", "conversions": 135, "visitors": 1000, "revenue": 13500}
            ],
            
            "customer_segmentation": [
                {"customer_id": f"C{i:03d}", "age": int(np.random.normal(40, 15)), 
                 "income": int(np.random.normal(60000, 20000)), 
                 "purchases": int(np.random.poisson(8)),
                 "satisfaction": round(np.random.normal(4.2, 0.8), 1)}
                for i in range(20)
            ],
            
            "website_metrics": [
                {"page": f"page_{i}", "views": int(np.random.normal(1000, 200)),
                 "bounce_rate": round(np.random.normal(0.35, 0.1), 3),
                 "avg_time": round(np.random.normal(120, 30), 1)}
                for i in range(10)
            ],
            
            "financial_data": [
                {"quarter": f"Q{i+1}", "revenue": 100000 + i*10000 + np.random.normal(0, 5000),
                 "costs": 60000 + i*5000 + np.random.normal(0, 3000),
                 "profit_margin": 0.3 + np.random.normal(0, 0.05)}
                for i in range(8)
            ]
        }
    
    async def test_agent_initialization(self):
        """Test agent initialization."""
        print("\n🧪 Testing Agent Initialization...")
        
        if not self.agent:
            print("  ❌ Agent not available for testing")
            self.test_results.append({
                "test": "agent_initialization",
                "status": "error",
                "error": "Agent not imported"
            })
            return
        
        try:
            print(f"  ✅ Agent Name: {self.agent.name}")
            print(f"  ✅ Agent Description: {self.agent.description}")
            
            capabilities = self.agent.get_capabilities()
            print(f"  ✅ Capabilities: {len(capabilities)} - {', '.join(capabilities[:3])}{'...' if len(capabilities) > 3 else ''}")
            
            # Test instruction
            instruction = self.agent.get_default_instruction()
            print(f"  ✅ Default Instruction: {len(instruction)} characters")
            
            # Test analysis types
            analysis_types = getattr(self.agent, 'analysis_types', {})
            print(f"  ✅ Analysis Types: {list(analysis_types.keys())}")
            
            self.test_results.append({
                "test": "agent_initialization",
                "status": "pass",
                "agent_name": self.agent.name,
                "capabilities": capabilities,
                "analysis_types": list(analysis_types.keys()),
                "instruction_length": len(instruction)
            })
        
        except Exception as e:
            print(f"  ❌ Initialization test failed: {str(e)}")
            self.test_results.append({
                "test": "agent_initialization",
                "status": "error",
                "error": str(e)
            })
    
    async def test_data_analysis_methods(self):
        """Test data analysis methods."""
        print("\n🧪 Testing Data Analysis Methods...")
        
        if not self.agent:
            print("  ❌ Agent not available")
            return
        
        datasets = self.create_comprehensive_datasets()
        
        for dataset_name, data in datasets.items():
            print(f"\n  Testing {dataset_name}...")
            
            for analysis_type in ["descriptive", "statistical", "predictive", "exploratory"]:
                try:
                    result = await self.agent.analyze_data(data, analysis_type)
                    
                    if result.get("success"):
                        print(f"    ✅ {analysis_type}: SUCCESS")
                        
                        # Analyze result structure
                        results = result.get("results", {})
                        components = list(results.keys())
                        data_shape = result.get("data_shape", "N/A")
                        
                        print(f"       Shape: {data_shape}, Components: {len(components)}")
                        
                        # Check for key analytical components
                        analytical_components = []
                        if "summary_statistics" in results and results["summary_statistics"]:
                            analytical_components.append("statistics")
                        if "correlations" in results:
                            analytical_components.append("correlations")
                        if "strong_correlations" in results and results["strong_correlations"]:
                            analytical_components.append("strong_corr")
                        if any("trend" in k for k in results.keys()):
                            analytical_components.append("trends")
                        if any("outlier" in k for k in results.keys()):
                            analytical_components.append("outliers")
                        
                        print(f"       Analytics: {', '.join(analytical_components)}")
                        
                        self.test_results.append({
                            "test": f"{dataset_name}_{analysis_type}",
                            "status": "pass",
                            "data_shape": data_shape,
                            "components": components,
                            "analytical_components": analytical_components
                        })
                    else:
                        error = result.get("error", "Unknown error")
                        print(f"    ❌ {analysis_type}: FAILED - {error}")
                        self.test_results.append({
                            "test": f"{dataset_name}_{analysis_type}",
                            "status": "fail",
                            "error": error
                        })
                
                except Exception as e:
                    print(f"    💥 {analysis_type}: ERROR - {str(e)}")
                    self.test_results.append({
                        "test": f"{dataset_name}_{analysis_type}",
                        "status": "error",
                        "error": str(e)
                    })
    
    async def test_agent_request_processing(self):
        """Test agent request processing."""
        print("\n🧪 Testing Agent Request Processing...")
        
        if not self.agent:
            print("  ❌ Agent not available")
            return
        
        datasets = self.create_comprehensive_datasets()
        
        test_scenarios = [
            {
                "name": "Sales Trend Analysis",
                "message": "Analyze our sales data to identify trends and growth patterns",
                "data": datasets["sales_time_series"],
                "expected_keywords": ["trend", "sales", "growth", "pattern"]
            },
            {
                "name": "A/B Test Evaluation",
                "message": "Perform statistical analysis on our A/B test results",
                "data": datasets["ab_test_results"],
                "expected_keywords": ["statistical", "test", "conversion", "significant"]
            },
            {
                "name": "Customer Insights",
                "message": "Help me understand our customer base and identify segments",
                "data": datasets["customer_segmentation"],
                "expected_keywords": ["customer", "segment", "age", "income"]
            },
            {
                "name": "Website Performance",
                "message": "Analyze website metrics for optimization opportunities",
                "data": datasets["website_metrics"],
                "expected_keywords": ["website", "bounce", "performance", "optimization"]
            }
        ]
        
        for scenario in test_scenarios:
            print(f"\n  Testing: {scenario['name']}")
            
            try:
                # Create mock request
                from common.models import AgentRequest
                request = AgentRequest(
                    message=scenario["message"],
                    context={"data": scenario["data"]}
                )
                
                # Process using the agent's internal method
                response = await self.agent._run_agent(
                    scenario["message"],
                    {"data": scenario["data"]},
                    f"test_session_{scenario['name'].replace(' ', '_').lower()}"
                )
                
                if response.get("status") == "success":
                    message = response.get("message", "")
                    print(f"    ✅ Request processed successfully")
                    print(f"       Response length: {len(message)} characters")
                    
                    # Check for expected keywords
                    message_lower = message.lower()
                    found_keywords = [
                        kw for kw in scenario["expected_keywords"]
                        if kw in message_lower
                    ]
                    
                    keyword_score = len(found_keywords) / len(scenario["expected_keywords"])
                    print(f"       Keywords: {len(found_keywords)}/{len(scenario['expected_keywords'])} ({keyword_score:.1%})")
                    
                    # Check for analytical depth
                    analytical_indicators = ["analysis", "shows", "indicates", "correlation", "trend"]
                    analytical_count = sum(1 for indicator in analytical_indicators if indicator in message_lower)
                    print(f"       Analytical depth: {analytical_count} indicators")
                    
                    self.test_results.append({
                        "test": f"request_{scenario['name'].replace(' ', '_').lower()}",
                        "status": "pass",
                        "response_length": len(message),
                        "keyword_score": keyword_score,
                        "analytical_depth": analytical_count,
                        "found_keywords": found_keywords
                    })
                else:
                    error = response.get("error", "Unknown error")
                    print(f"    ❌ Request failed: {error}")
                    self.test_results.append({
                        "test": f"request_{scenario['name'].replace(' ', '_').lower()}",
                        "status": "fail",
                        "error": error
                    })
            
            except Exception as e:
                print(f"    💥 Request error: {str(e)}")
                self.test_results.append({
                    "test": f"request_{scenario['name'].replace(' ', '_').lower()}",
                    "status": "error",
                    "error": str(e)
                })
    
    async def test_advanced_features(self):
        """Test advanced analytical features."""
        print("\n🧪 Testing Advanced Features...")
        
        if not self.agent:
            print("  ❌ Agent not available")
            return
        
        # Test correlation analysis with perfect correlation
        print("\n  Testing correlation analysis...")
        perfect_corr_data = [
            {"x": 1, "y": 2}, {"x": 2, "y": 4}, 
            {"x": 3, "y": 6}, {"x": 4, "y": 8}
        ]
        
        try:
            result = await self.agent.analyze_data(perfect_corr_data, "statistical")
            
            strong_correlations = result.get("results", {}).get("strong_correlations", [])
            correlations = result.get("results", {}).get("correlations", {})
            
            print(f"    ✅ Correlations computed: {len(correlations) > 0}")
            print(f"    ✅ Strong correlations found: {len(strong_correlations)}")
            
            if correlations and "x" in correlations and "y" in correlations["x"]:
                xy_corr = correlations["x"]["y"]
                print(f"       X-Y correlation: {xy_corr:.3f}")
                
                correlation_quality = "perfect" if abs(xy_corr) > 0.95 else "strong" if abs(xy_corr) > 0.7 else "moderate"
                print(f"       Quality: {correlation_quality}")
            
            self.test_results.append({
                "test": "advanced_correlation",
                "status": "pass",
                "correlations_found": len(correlations) > 0,
                "strong_correlations": len(strong_correlations),
                "correlation_quality": correlation_quality if 'correlation_quality' in locals() else "unknown"
            })
        
        except Exception as e:
            print(f"    ❌ Correlation analysis failed: {str(e)}")
            self.test_results.append({
                "test": "advanced_correlation",
                "status": "error",
                "error": str(e)
            })
        
        # Test time series trend detection
        print("\n  Testing time series analysis...")
        time_series_data = [
            {"period": i, "value": 100 + i*10 + np.random.normal(0, 5)}
            for i in range(12)
        ]
        
        try:
            result = await self.agent.analyze_data(time_series_data, "predictive")
            
            results = result.get("results", {})
            trend_keys = [k for k in results.keys() if "trend" in k]
            
            print(f"    ✅ Trend analysis keys: {len(trend_keys)}")
            
            for key in trend_keys:
                trend_info = results[key]
                if isinstance(trend_info, dict):
                    direction = trend_info.get("direction", "unknown")
                    print(f"       {key}: {direction}")
            
            self.test_results.append({
                "test": "advanced_time_series",
                "status": "pass",
                "trend_keys": trend_keys,
                "trend_analysis_found": len(trend_keys) > 0
            })
        
        except Exception as e:
            print(f"    ❌ Time series analysis failed: {str(e)}")
            self.test_results.append({
                "test": "advanced_time_series",
                "status": "error",
                "error": str(e)
            })
    
    def print_comprehensive_summary(self):
        """Print comprehensive test summary."""
        print("\n" + "=" * 70)
        print("🎯 COMPREHENSIVE TEST SUMMARY")
        print("=" * 70)
        
        total_tests = len(self.test_results)
        passed_tests = sum(1 for r in self.test_results if r["status"] == "pass")
        failed_tests = sum(1 for r in self.test_results if r["status"] == "fail")
        error_tests = sum(1 for r in self.test_results if r["status"] == "error")
        
        print(f"📊 Overall Results:")
        print(f"  Total Tests: {total_tests}")
        print(f"  ✅ Passed: {passed_tests}")
        print(f"  ❌ Failed: {failed_tests}")
        print(f"  💥 Errors: {error_tests}")
        print(f"  🎯 Success Rate: {passed_tests/total_tests*100:.1f}%")
        
        # Category analysis
        categories = {}
        for result in self.test_results:
            test_name = result["test"]
            if "_" in test_name:
                category = test_name.split("_")[0]
            else:
                category = test_name
            
            if category not in categories:
                categories[category] = {"pass": 0, "fail": 0, "error": 0, "total": 0}
            
            categories[category][result["status"]] += 1
            categories[category]["total"] += 1
        
        print(f"\n📋 Category Performance:")
        for category, stats in categories.items():
            success_rate = stats["pass"] / stats["total"] * 100 if stats["total"] > 0 else 0
            print(f"  {category.title()}: {stats['pass']}/{stats['total']} ({success_rate:.0f}%)")
        
        # Feature analysis
        print(f"\n🔬 Feature Analysis:")
        
        # Analyze analytical components
        analytical_tests = [r for r in self.test_results if "analytical_components" in r]
        if analytical_tests:
            all_components = []
            for test in analytical_tests:
                all_components.extend(test.get("analytical_components", []))
            
            component_counts = {}
            for component in all_components:
                component_counts[component] = component_counts.get(component, 0) + 1
            
            print(f"  Analytical Components:")
            for component, count in sorted(component_counts.items(), key=lambda x: x[1], reverse=True):
                print(f"    {component}: {count} tests")
        
        # Analyze keyword matching
        keyword_tests = [r for r in self.test_results if "keyword_score" in r]
        if keyword_tests:
            avg_keyword_score = sum(r["keyword_score"] for r in keyword_tests) / len(keyword_tests)
            print(f"  Average Keyword Matching: {avg_keyword_score:.1%}")
        
        # Save comprehensive report
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_file = f"comprehensive_agent_test_{timestamp}.json"
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "summary": {
                "total_tests": total_tests,
                "passed": passed_tests,
                "failed": failed_tests,
                "errors": error_tests,
                "success_rate": passed_tests/total_tests if total_tests > 0 else 0
            },
            "category_performance": categories,
            "feature_analysis": {
                "analytical_components": component_counts if 'component_counts' in locals() else {},
                "avg_keyword_score": avg_keyword_score if 'avg_keyword_score' in locals() else 0
            },
            "detailed_results": self.test_results,
            "agent_info": {
                "available": AGENT_AVAILABLE,
                "name": self.agent.name if self.agent else "N/A",
                "capabilities": self.agent.get_capabilities() if self.agent else []
            }
        }
        
        with open(report_file, "w") as f:
            json.dump(report, f, indent=2, default=str)
        
        print(f"\n📄 Comprehensive report saved to: {report_file}")
        
        # Recommendations
        print(f"\n💡 Recommendations:")
        if passed_tests / total_tests >= 0.8:
            print("  ✅ Agent performance is excellent - ready for production testing")
        elif passed_tests / total_tests >= 0.6:
            print("  ⚠️  Agent performance is good - consider addressing failed tests")
        else:
            print("  ❌ Agent needs improvement - review failed tests and errors")
        
        if error_tests > 0:
            print("  🔧 Address errors in the codebase")
        
        if failed_tests > 0:
            print("  📈 Improve analytical capabilities for failed scenarios")


async def main():
    """Main comprehensive test function."""
    print("=" * 70)
    print("🧪 COMPREHENSIVE DATA ANALYSIS AGENT TESTING")
    print("=" * 70)
    print("Testing actual agent functionality with comprehensive scenarios")
    
    # Check environment
    print(f"\n🔧 Environment:")
    print(f"  Python: {sys.version.split()[0]}")
    print(f"  Pandas: {pd.__version__}")
    print(f"  NumPy: {np.__version__}")
    print(f"  Agent Available: {AGENT_AVAILABLE}")
    
    # Create and run comprehensive tests
    runner = AgentTestRunner()
    
    await runner.test_agent_initialization()
    await runner.test_data_analysis_methods()
    await runner.test_agent_request_processing()
    await runner.test_advanced_features()
    
    runner.print_comprehensive_summary()
    
    print(f"\n🎉 Comprehensive testing completed!")


if __name__ == "__main__":
    asyncio.run(main())