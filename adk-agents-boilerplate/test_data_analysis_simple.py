#!/usr/bin/env python3
"""
Simple test script for Data Analysis agent.
Tests basic functionality without external dependencies.
"""

import sys
import os
import asyncio
import json
from datetime import datetime
from typing import Dict, Any, List

# Add current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Mock the required modules that might not be available
class MockADK:
    def __init__(self):
        pass

class MockModels:
    class AgentRequest:
        def __init__(self, message: str, context: Dict[str, Any]):
            self.message = message
            self.context = context
    
    class AgentResponse:
        def __init__(self, message: str, status: str = "success", data: Dict = None):
            self.message = message
            self.status = status
            self.data = data or {}

# Create mock modules
sys.modules['agents.base_agent'] = type('BaseAgent', (), {
    'BaseAgent': type('BaseAgent', (), {
        '__init__': lambda self, **kwargs: setattr(self, 'name', kwargs.get('name', 'test')),
        'get_default_instruction': lambda self: "Test instruction",
        'get_capabilities': lambda self: ["test"]
    })
})()

sys.modules['agents.agent_factory'] = type('AgentFactory', (), {
    'AgentFactory': type('AgentFactory', (), {
        'register': lambda name, cls: None
    })
})()

sys.modules['common.models'] = MockModels()

# Mock tool registry and tools
sys.modules['tools.tool_registry'] = type('ToolRegistry', (), {
    'ToolRegistry': type('ToolRegistry', (), {
        'get': lambda name: None
    })
})()

sys.modules['tools.data.data_processor'] = type('DataProcessorTool', (), {
    'DataProcessorTool': type('DataProcessorTool', (), {
        '__init__': lambda self: None,
        'execute': lambda self, **kwargs: type('Result', (), {'success': True, 'data': {}})()
    })
})()

sys.modules['tools.data.bigquery_tool'] = type('BigQueryTool', (), {
    'BigQueryTool': type('BigQueryTool', (), {
        '__init__': lambda self: None
    })
})()

sys.modules['tools.data.database_tool'] = type('DatabaseTool', (), {
    'DatabaseTool': type('DatabaseTool', (), {
        '__init__': lambda self: None
    })
})()

# Import our actual data analysis agent
try:
    from agents.data_analysis.data_analysis_agent import DataAnalysisAgent
    print("✅ Successfully imported DataAnalysisAgent")
except ImportError as e:
    print(f"❌ Failed to import DataAnalysisAgent: {e}")
    sys.exit(1)


class DataAnalysisAgentTester:
    """Simple tester for Data Analysis agent."""
    
    def __init__(self):
        self.agent = DataAnalysisAgent()
        self.test_results = []
    
    def create_test_datasets(self) -> Dict[str, Any]:
        """Create sample datasets for testing."""
        
        # Simple sales data
        sales_data = [
            {"month": "Jan", "sales": 10000, "customers": 100},
            {"month": "Feb", "sales": 12000, "customers": 120},
            {"month": "Mar", "sales": 15000, "customers": 140},
            {"month": "Apr", "sales": 13000, "customers": 130}
        ]
        
        # Simple numeric array
        numeric_data = [10, 12, 15, 13, 18, 20, 22, 19, 25, 30]
        
        # Customer data
        customer_data = [
            {"age": 25, "income": 50000, "purchases": 5},
            {"age": 35, "income": 70000, "purchases": 12},
            {"age": 45, "income": 90000, "purchases": 18},
            {"age": 30, "income": 60000, "purchases": 8}
        ]
        
        return {
            "sales_data": sales_data,
            "numeric_data": numeric_data,
            "customer_data": customer_data
        }
    
    async def test_data_parsing(self):
        """Test data parsing functionality."""
        print("\n🧪 Testing Data Parsing...")
        
        test_cases = [
            # JSON string
            ('{"sales": [100, 200, 300]}', "JSON string"),
            # JSON array
            ('[1, 2, 3, 4, 5]', "JSON array"),
            # CSV-like string
            ('sales,customers\n100,10\n200,20', "CSV string"),
            # List directly
            ([1, 2, 3, 4, 5], "Python list"),
            # Dict directly
            ({"a": 1, "b": 2}, "Python dict")
        ]
        
        for data, description in test_cases:
            try:
                parsed = self.agent._parse_data(data)
                status = "✅ PASS" if parsed is not None else "❌ FAIL"
                print(f"  {status} {description}: {type(parsed).__name__}")
                self.test_results.append({
                    "test": f"parse_{description}",
                    "status": "pass" if parsed is not None else "fail",
                    "input": str(data)[:50],
                    "output": str(parsed)[:100] if parsed else "None"
                })
            except Exception as e:
                print(f"  ❌ FAIL {description}: {str(e)}")
                self.test_results.append({
                    "test": f"parse_{description}",
                    "status": "error",
                    "error": str(e)
                })
    
    async def test_data_analysis(self):
        """Test core data analysis functionality."""
        print("\n🧪 Testing Data Analysis...")
        
        datasets = self.create_test_datasets()
        
        for dataset_name, data in datasets.items():
            print(f"\n  Testing {dataset_name}...")
            
            for analysis_type in ["descriptive", "statistical", "exploratory"]:
                try:
                    result = await self.agent.analyze_data(data, analysis_type)
                    
                    if result["success"]:
                        print(f"    ✅ {analysis_type} analysis: SUCCESS")
                        print(f"       Data shape: {result.get('data_shape', 'N/A')}")
                        print(f"       Columns: {len(result.get('columns', []))}")
                        
                        # Check for key analysis components
                        results = result.get("results", {})
                        components = []
                        if "summary_statistics" in results:
                            components.append("stats")
                        if "correlations" in results:
                            components.append("correlations")
                        if "data_quality" in results:
                            components.append("quality")
                        
                        print(f"       Components: {', '.join(components) if components else 'basic'}")
                        
                        self.test_results.append({
                            "test": f"{dataset_name}_{analysis_type}",
                            "status": "pass",
                            "components": len(components),
                            "data_shape": result.get('data_shape')
                        })
                    else:
                        print(f"    ❌ {analysis_type} analysis: FAILED - {result.get('error', 'Unknown error')}")
                        self.test_results.append({
                            "test": f"{dataset_name}_{analysis_type}",
                            "status": "fail",
                            "error": result.get('error')
                        })
                
                except Exception as e:
                    print(f"    ❌ {analysis_type} analysis: ERROR - {str(e)}")
                    self.test_results.append({
                        "test": f"{dataset_name}_{analysis_type}",
                        "status": "error",
                        "error": str(e)
                    })
    
    async def test_agent_requests(self):
        """Test agent request processing."""
        print("\n🧪 Testing Agent Request Processing...")
        
        datasets = self.create_test_datasets()
        
        test_requests = [
            {
                "message": "Analyze this sales data for trends",
                "context": {"data": datasets["sales_data"]},
                "expected_keywords": ["trend", "analysis", "sales"]
            },
            {
                "message": "Perform statistical analysis on the data",
                "context": {"data": datasets["numeric_data"]},
                "expected_keywords": ["statistical", "mean", "std"]
            },
            {
                "message": "What insights can you provide about customer data?",
                "context": {"data": datasets["customer_data"]},
                "expected_keywords": ["customer", "insight", "correlation"]
            }
        ]
        
        for i, test_req in enumerate(test_requests):
            print(f"\n  Test Request {i+1}: {test_req['message'][:50]}...")
            
            try:
                # Mock the AgentRequest
                request = MockModels.AgentRequest(
                    message=test_req["message"],
                    context=test_req["context"]
                )
                
                # Process the request
                response = await self.agent._run_agent(
                    test_req["message"], 
                    test_req["context"], 
                    f"test_session_{i}"
                )
                
                if response.get("status") == "success":
                    print(f"    ✅ Request processed successfully")
                    print(f"       Response length: {len(response.get('message', ''))}")
                    
                    # Check for expected keywords
                    response_text = response.get("message", "").lower()
                    found_keywords = [
                        kw for kw in test_req["expected_keywords"] 
                        if kw in response_text
                    ]
                    
                    print(f"       Keywords found: {len(found_keywords)}/{len(test_req['expected_keywords'])}")
                    print(f"       Found: {', '.join(found_keywords)}")
                    
                    self.test_results.append({
                        "test": f"request_{i+1}",
                        "status": "pass",
                        "keywords_found": len(found_keywords),
                        "keywords_expected": len(test_req["expected_keywords"]),
                        "response_length": len(response.get('message', ''))
                    })
                else:
                    print(f"    ❌ Request failed: {response.get('error', 'Unknown error')}")
                    self.test_results.append({
                        "test": f"request_{i+1}",
                        "status": "fail",
                        "error": response.get('error')
                    })
            
            except Exception as e:
                print(f"    ❌ Request error: {str(e)}")
                self.test_results.append({
                    "test": f"request_{i+1}",
                    "status": "error",
                    "error": str(e)
                })
    
    async def test_specific_features(self):
        """Test specific data analysis features."""
        print("\n🧪 Testing Specific Features...")
        
        # Test correlation detection
        print("\n  Testing correlation detection...")
        corr_data = [
            {"x": 1, "y": 2}, {"x": 2, "y": 4}, 
            {"x": 3, "y": 6}, {"x": 4, "y": 8}
        ]
        
        try:
            result = await self.agent.analyze_data(corr_data, "statistical")
            correlations = result.get("results", {}).get("correlations", {})
            
            if correlations:
                print(f"    ✅ Correlations detected: {len(correlations)} pairs")
                
                # Check for strong correlation between x and y
                strong_correlations = result.get("results", {}).get("strong_correlations", [])
                if strong_correlations:
                    print(f"    ✅ Strong correlations found: {len(strong_correlations)}")
                else:
                    print(f"    ⚠️  No strong correlations identified")
            else:
                print(f"    ❌ No correlations computed")
            
            self.test_results.append({
                "test": "correlation_detection",
                "status": "pass" if correlations else "fail",
                "correlations_count": len(correlations)
            })
        
        except Exception as e:
            print(f"    ❌ Correlation test error: {str(e)}")
            self.test_results.append({
                "test": "correlation_detection",
                "status": "error",
                "error": str(e)
            })
        
        # Test outlier detection
        print("\n  Testing outlier detection...")
        outlier_data = [10, 12, 11, 13, 12, 100, 13, 11]  # 100 is outlier
        
        try:
            result = await self.agent.analyze_data(outlier_data, "predictive")
            results = result.get("results", {})
            
            outlier_found = False
            for key, value in results.items():
                if "outlier" in key and isinstance(value, dict):
                    outlier_count = value.get("count", 0)
                    if outlier_count > 0:
                        print(f"    ✅ Outliers detected: {outlier_count}")
                        outlier_found = True
            
            if not outlier_found:
                print(f"    ⚠️  No outliers detected")
            
            self.test_results.append({
                "test": "outlier_detection",
                "status": "pass" if outlier_found else "partial",
                "outliers_found": outlier_found
            })
        
        except Exception as e:
            print(f"    ❌ Outlier test error: {str(e)}")
            self.test_results.append({
                "test": "outlier_detection",
                "status": "error",
                "error": str(e)
            })
    
    def print_summary(self):
        """Print test summary."""
        print("\n" + "=" * 60)
        print("🎯 TEST SUMMARY")
        print("=" * 60)
        
        total_tests = len(self.test_results)
        passed_tests = sum(1 for result in self.test_results if result["status"] == "pass")
        failed_tests = sum(1 for result in self.test_results if result["status"] == "fail")
        error_tests = sum(1 for result in self.test_results if result["status"] == "error")
        
        print(f"Total Tests: {total_tests}")
        print(f"✅ Passed: {passed_tests}")
        print(f"❌ Failed: {failed_tests}")
        print(f"💥 Errors: {error_tests}")
        print(f"📊 Success Rate: {passed_tests/total_tests*100:.1f}%")
        
        if failed_tests > 0 or error_tests > 0:
            print(f"\n⚠️  Issues Found:")
            for result in self.test_results:
                if result["status"] in ["fail", "error"]:
                    print(f"  - {result['test']}: {result.get('error', 'Failed')}")
        
        # Save detailed results
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_file = f"data_analysis_test_report_{timestamp}.json"
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "summary": {
                "total_tests": total_tests,
                "passed": passed_tests,
                "failed": failed_tests,
                "errors": error_tests,
                "success_rate": passed_tests/total_tests if total_tests > 0 else 0
            },
            "detailed_results": self.test_results,
            "agent_info": {
                "name": self.agent.name,
                "capabilities": self.agent.get_capabilities(),
                "description": self.agent.description
            }
        }
        
        with open(report_file, "w") as f:
            json.dump(report, f, indent=2, default=str)
        
        print(f"\n📄 Detailed report saved to: {report_file}")


async def main():
    """Main test function."""
    print("=" * 60)
    print("🧪 DATA ANALYSIS AGENT - SIMPLE TESTING")
    print("=" * 60)
    
    # Create tester
    tester = DataAnalysisAgentTester()
    
    print(f"Agent Name: {tester.agent.name}")
    print(f"Agent Description: {tester.agent.description}")
    print(f"Agent Capabilities: {', '.join(tester.agent.get_capabilities())}")
    
    # Run all tests
    await tester.test_data_parsing()
    await tester.test_data_analysis()
    await tester.test_agent_requests()
    await tester.test_specific_features()
    
    # Print summary
    tester.print_summary()
    
    print(f"\n🎉 Testing completed!")


if __name__ == "__main__":
    asyncio.run(main())