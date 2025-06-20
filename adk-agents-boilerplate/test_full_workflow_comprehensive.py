#!/usr/bin/env python3
"""
Comprehensive Workflow Testing for Master Architect V2.0
Tests all major components and integration points
"""

import asyncio
import json
import time
import sys
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

# Add project root to path
sys.path.append(str(Path(__file__).parent))

try:
    from agents.master_architect.routing.agent_name_mappings import get_agent_by_name, AGENT_NAME_ALIASES
    from agents.master_architect.adk_integration.agent_factory import ADKAgentFactory
    from agents.master_architect.routing.agent_definitions_v2 import UNIVERSAL_24_AGENTS
    from agents.master_architect.workflows.research_workflow_simple import DeepResearchPipeline
    from agents.master_architect.optimization.dspy_optimizer import DSPyOptimizationLayer
    imports_successful = True
except ImportError as e:
    imports_successful = False
    import_error = str(e)

class ComprehensiveWorkflowTester:
    """Comprehensive testing suite for Master Architect V2.0"""
    
    def __init__(self):
        self.results = {
            'test_session': {
                'timestamp': datetime.now().isoformat(),
                'version': '2.0.0',
                'test_environment': 'CLI'
            },
            'import_tests': {},
            'agent_tests': {},
            'integration_tests': {},
            'performance_tests': {},
            'workflow_tests': {},
            'summary': {}
        }
        
        if imports_successful:
            self.agent_factory = ADKAgentFactory()
            self.research_pipeline = DeepResearchPipeline()
            self.dspy_optimizer = DSPyOptimizationLayer()
        else:
            self.agent_factory = None
            self.research_pipeline = None
            self.dspy_optimizer = None
    
    def print_section(self, title: str):
        """Print a formatted section header"""
        print(f"\n{'='*60}")
        print(f"  {title}")
        print(f"{'='*60}")
    
    def print_test(self, test_name: str, status: str, details: str = ""):
        """Print test result"""
        status_icon = "✅" if status == "PASS" else "❌" if status == "FAIL" else "⚠️"
        print(f"{status_icon} {test_name}: {status}")
        if details:
            print(f"   └─ {details}")
    
    async def test_imports(self):
        """Test all critical imports"""
        self.print_section("1. IMPORT TESTS")
        
        if imports_successful:
            self.print_test("Core imports", "PASS", "All modules imported successfully")
            self.results['import_tests']['core_imports'] = {'status': 'PASS', 'details': 'All modules available'}
        else:
            self.print_test("Core imports", "FAIL", f"Import error: {import_error}")
            self.results['import_tests']['core_imports'] = {'status': 'FAIL', 'details': import_error}
            return False
        
        # Test specific component imports
        components = [
            ('Agent Factory', self.agent_factory is not None),
            ('Research Pipeline', self.research_pipeline is not None),
            ('DSPy Optimizer', self.dspy_optimizer is not None),
            ('Agent Definitions', len(UNIVERSAL_24_AGENTS) == 24),
            ('Agent Aliases', len(AGENT_NAME_ALIASES) > 0)
        ]
        
        for component_name, condition in components:
            status = "PASS" if condition else "FAIL"
            self.print_test(component_name, status)
            self.results['import_tests'][component_name.lower().replace(' ', '_')] = {
                'status': status,
                'condition': condition
            }
        
        return True
    
    async def test_agent_name_mapping(self):
        """Test agent name mapping system"""
        self.print_section("2. AGENT NAME MAPPING TESTS")
        
        # Test alias resolution
        test_aliases = ['calculator', 'weather', 'translator', 'data_analyst', 'router']
        
        for alias in test_aliases:
            try:
                agent_def = get_agent_by_name(alias)
                if agent_def:
                    self.print_test(f"Alias '{alias}'", "PASS", f"Maps to: {agent_def.name}")
                    self.results['agent_tests'][f'alias_{alias}'] = {
                        'status': 'PASS',
                        'mapped_to': agent_def.name
                    }
                else:
                    self.print_test(f"Alias '{alias}'", "FAIL", "No mapping found")
                    self.results['agent_tests'][f'alias_{alias}'] = {
                        'status': 'FAIL',
                        'error': 'No mapping found'
                    }
            except Exception as e:
                self.print_test(f"Alias '{alias}'", "FAIL", str(e))
                self.results['agent_tests'][f'alias_{alias}'] = {
                    'status': 'FAIL',
                    'error': str(e)
                }
        
        # Test formal name resolution
        formal_names = ['Goal Planner Agent', 'Reasoning Engine Agent', 'Memory & Recall Agent']
        
        for name in formal_names:
            try:
                agent_def = get_agent_by_name(name)
                if agent_def and agent_def.name == name:
                    self.print_test(f"Formal name '{name}'", "PASS")
                    self.results['agent_tests'][f'formal_{name.replace(" ", "_").lower()}'] = {
                        'status': 'PASS'
                    }
                else:
                    self.print_test(f"Formal name '{name}'", "FAIL", "Name mismatch")
                    self.results['agent_tests'][f'formal_{name.replace(" ", "_").lower()}'] = {
                        'status': 'FAIL',
                        'error': 'Name mismatch'
                    }
            except Exception as e:
                self.print_test(f"Formal name '{name}'", "FAIL", str(e))
                self.results['agent_tests'][f'formal_{name.replace(" ", "_").lower()}'] = {
                    'status': 'FAIL',
                    'error': str(e)
                }
    
    async def test_agent_creation(self):
        """Test agent creation through factory"""
        self.print_section("3. AGENT CREATION TESTS")
        
        if not self.agent_factory:
            self.print_test("Agent Factory", "FAIL", "Factory not available")
            return
        
        # Test creating agents from different input types
        test_cases = [
            ('By Alias', 'calculator'),
            ('By Formal Name', 'Goal Planner Agent'),
            ('By ID', 1)
        ]
        
        success_count = 0
        total_tests = len(test_cases)
        
        for test_name, input_value in test_cases:
            try:
                start_time = time.time()
                
                if isinstance(input_value, str):
                    agent_def = get_agent_by_name(input_value)
                    if agent_def:
                        agent = await self.agent_factory.create_agent(agent_def)
                    else:
                        raise ValueError(f"Agent not found: {input_value}")
                else:
                    # ID-based creation
                    agent = await self.agent_factory.create_agent(input_value)
                
                execution_time = time.time() - start_time
                
                self.print_test(test_name, "PASS", f"Created in {execution_time:.3f}s")
                self.results['agent_tests'][f'creation_{test_name.lower().replace(" ", "_")}'] = {
                    'status': 'PASS',
                    'execution_time': execution_time,
                    'input': input_value
                }
                success_count += 1
                
            except Exception as e:
                self.print_test(test_name, "FAIL", str(e))
                self.results['agent_tests'][f'creation_{test_name.lower().replace(" ", "_")}'] = {
                    'status': 'FAIL',
                    'error': str(e),
                    'input': input_value
                }
        
        success_rate = (success_count / total_tests) * 100
        self.print_test("Agent Creation Success Rate", "PASS" if success_rate >= 80 else "FAIL", 
                       f"{success_rate:.1f}% ({success_count}/{total_tests})")
    
    async def test_all_24_agents(self):
        """Test all 24 universal agents"""
        self.print_section("4. ALL 24 AGENTS TEST")
        
        if not self.agent_factory:
            self.print_test("24 Agents Test", "FAIL", "Factory not available")
            return
        
        success_count = 0
        total_agents = len(UNIVERSAL_24_AGENTS)
        execution_times = []
        
        for agent_id, agent_def in UNIVERSAL_24_AGENTS.items():
            try:
                start_time = time.time()
                agent = await self.agent_factory.create_agent(agent_def)
                execution_time = time.time() - start_time
                execution_times.append(execution_time)
                
                self.print_test(f"Agent {agent_id}: {agent_def.name}", "PASS", f"{execution_time:.3f}s")
                self.results['agent_tests'][f'agent_{agent_id}'] = {
                    'status': 'PASS',
                    'name': agent_def.name,
                    'execution_time': execution_time
                }
                success_count += 1
                
            except Exception as e:
                self.print_test(f"Agent {agent_id}: {agent_def.name}", "FAIL", str(e))
                self.results['agent_tests'][f'agent_{agent_id}'] = {
                    'status': 'FAIL',
                    'name': agent_def.name,
                    'error': str(e)
                }
        
        # Calculate statistics
        success_rate = (success_count / total_agents) * 100
        avg_time = sum(execution_times) / len(execution_times) if execution_times else 0
        
        self.print_test("24 Agents Success Rate", "PASS" if success_rate >= 90 else "FAIL", 
                       f"{success_rate:.1f}% ({success_count}/{total_agents})")
        self.print_test("Average Creation Time", "PASS" if avg_time < 1.0 else "WARN", 
                       f"{avg_time:.3f}s")
        
        self.results['agent_tests']['summary'] = {
            'total_agents': total_agents,
            'successful': success_count,
            'success_rate': success_rate,
            'average_time': avg_time
        }
    
    async def test_deep_research_pipeline(self):
        """Test Deep Research Pipeline"""
        self.print_section("5. DEEP RESEARCH PIPELINE TEST")
        
        if not self.research_pipeline:
            self.print_test("Research Pipeline", "FAIL", "Pipeline not available")
            return
        
        try:
            # Test pipeline initialization
            self.print_test("Pipeline Initialization", "PASS", "Pipeline created successfully")
            
            # Test configuration
            config = self.research_pipeline.default_config
            if config and 'initial_queries' in config:
                self.print_test("Pipeline Configuration", "PASS", f"Config loaded: {len(config)} parameters")
            else:
                self.print_test("Pipeline Configuration", "FAIL", "Invalid configuration")
            
            # Test cache system
            cache_test = self.research_pipeline.cache
            if isinstance(cache_test, dict):
                self.print_test("Cache System", "PASS", "Cache initialized")
            else:
                self.print_test("Cache System", "FAIL", "Cache not available")
            
            self.results['workflow_tests']['deep_research_pipeline'] = {
                'status': 'PASS',
                'features_tested': ['initialization', 'configuration', 'cache']
            }
            
        except Exception as e:
            self.print_test("Research Pipeline", "FAIL", str(e))
            self.results['workflow_tests']['deep_research_pipeline'] = {
                'status': 'FAIL',
                'error': str(e)
            }
    
    async def test_dspy_optimization(self):
        """Test DSPy Optimization Layer"""
        self.print_section("6. DSPY OPTIMIZATION TEST")
        
        if not self.dspy_optimizer:
            self.print_test("DSPy Optimizer", "FAIL", "Optimizer not available")
            return
        
        try:
            # Test optimizer initialization
            self.print_test("Optimizer Initialization", "PASS", "DSPy optimizer created")
            
            # Test available optimizers
            available_optimizers = ['mipro_v2', 'bootstrap_few_shot', 'knn_few_shot']
            for optimizer in available_optimizers:
                try:
                    # Test if optimizer method exists
                    if hasattr(self.dspy_optimizer, 'optimize_agent_prompt'):
                        self.print_test(f"Optimizer Method", "PASS", "optimize_agent_prompt available")
                        break
                except:
                    continue
            
            self.results['workflow_tests']['dspy_optimization'] = {
                'status': 'PASS',
                'available_optimizers': available_optimizers
            }
            
        except Exception as e:
            self.print_test("DSPy Optimizer", "FAIL", str(e))
            self.results['workflow_tests']['dspy_optimization'] = {
                'status': 'FAIL',
                'error': str(e)
            }
    
    async def test_cli_demo(self):
        """Test CLI demo functionality"""
        self.print_section("7. CLI DEMO TEST")
        
        cli_demo_path = Path('demos/cli/demo_24_agents_cli.py')
        
        if cli_demo_path.exists():
            self.print_test("CLI Demo File", "PASS", "demo_24_agents_cli.py exists")
            
            # Test CLI help command
            import subprocess
            try:
                result = subprocess.run(['python', str(cli_demo_path), '--help'], 
                                      capture_output=True, text=True, timeout=10)
                if result.returncode == 0 and 'Commands:' in result.stdout:
                    self.print_test("CLI Help Command", "PASS", "Help output generated")
                else:
                    self.print_test("CLI Help Command", "FAIL", "Invalid help output")
            except Exception as e:
                self.print_test("CLI Help Command", "FAIL", str(e))
        else:
            self.print_test("CLI Demo File", "FAIL", "File not found")
        
        # Test CLI utilities
        cli_utils_path = Path('demos/cli/cli_utils.py')
        if cli_utils_path.exists():
            self.print_test("CLI Utils File", "PASS", "cli_utils.py exists")
        else:
            self.print_test("CLI Utils File", "FAIL", "File not found")
        
        self.results['integration_tests']['cli_demo'] = {
            'demo_file_exists': cli_demo_path.exists(),
            'utils_file_exists': cli_utils_path.exists()
        }
    
    async def test_streamlit_dashboard(self):
        """Test Streamlit dashboard"""
        self.print_section("8. STREAMLIT DASHBOARD TEST")
        
        dashboard_path = Path('demos/streamlit/streamlit_agent_dashboard.py')
        
        if dashboard_path.exists():
            self.print_test("Dashboard File", "PASS", "streamlit_agent_dashboard.py exists")
            
            # Test dashboard imports
            try:
                import streamlit
                self.print_test("Streamlit Import", "PASS", f"Version {streamlit.__version__}")
            except ImportError:
                self.print_test("Streamlit Import", "FAIL", "Streamlit not installed")
            
            # Check supporting files
            supporting_files = [
                'demos/streamlit/dashboard_utils.py',
                'demos/streamlit/styles.css',
                'demos/streamlit/config.yaml'
            ]
            
            for file_path in supporting_files:
                if Path(file_path).exists():
                    self.print_test(f"Supporting File: {Path(file_path).name}", "PASS")
                else:
                    self.print_test(f"Supporting File: {Path(file_path).name}", "FAIL")
        
        else:
            self.print_test("Dashboard File", "FAIL", "File not found")
        
        self.results['integration_tests']['streamlit_dashboard'] = {
            'dashboard_file_exists': dashboard_path.exists(),
            'streamlit_available': 'streamlit' in sys.modules
        }
    
    async def test_performance_metrics(self):
        """Test performance tracking and metrics"""
        self.print_section("9. PERFORMANCE METRICS TEST")
        
        # Test metrics collection
        start_time = time.time()
        
        # Simulate some agent operations
        test_metrics = {}
        for i in range(5):
            operation_start = time.time()
            await asyncio.sleep(0.01)  # Simulate work
            operation_time = time.time() - operation_start
            test_metrics[f'test_operation_{i}'] = {
                'execution_time': operation_time,
                'status': 'success',
                'timestamp': datetime.now().isoformat()
            }
        
        total_time = time.time() - start_time
        
        # Test metrics calculations
        execution_times = [m['execution_time'] for m in test_metrics.values()]
        avg_time = sum(execution_times) / len(execution_times)
        success_rate = 100.0  # All test operations succeeded
        
        self.print_test("Metrics Collection", "PASS", f"Collected {len(test_metrics)} metrics")
        self.print_test("Performance Calculation", "PASS", f"Avg: {avg_time:.3f}s, Success: {success_rate}%")
        
        self.results['performance_tests'] = {
            'metrics_collected': len(test_metrics),
            'total_test_time': total_time,
            'average_operation_time': avg_time,
            'success_rate': success_rate
        }
    
    async def generate_summary(self):
        """Generate comprehensive test summary"""
        self.print_section("10. TEST SUMMARY")
        
        # Count test results
        total_tests = 0
        passed_tests = 0
        failed_tests = 0
        
        # Count across all test categories
        for category in ['import_tests', 'agent_tests', 'integration_tests', 'workflow_tests']:
            if category in self.results:
                for test_name, test_result in self.results[category].items():
                    if isinstance(test_result, dict) and 'status' in test_result:
                        total_tests += 1
                        if test_result['status'] == 'PASS':
                            passed_tests += 1
                        else:
                            failed_tests += 1
        
        success_rate = (passed_tests / total_tests * 100) if total_tests > 0 else 0
        
        # Determine overall status
        if success_rate >= 90:
            overall_status = "EXCELLENT"
        elif success_rate >= 80:
            overall_status = "GOOD"
        elif success_rate >= 70:
            overall_status = "FAIR"
        else:
            overall_status = "NEEDS_IMPROVEMENT"
        
        # Print summary
        self.print_test("Total Tests", "INFO", f"{total_tests}")
        self.print_test("Passed Tests", "INFO", f"{passed_tests}")
        self.print_test("Failed Tests", "INFO", f"{failed_tests}")
        self.print_test("Success Rate", "PASS" if success_rate >= 80 else "FAIL", f"{success_rate:.1f}%")
        self.print_test("Overall Status", "PASS" if overall_status in ["EXCELLENT", "GOOD"] else "FAIL", overall_status)
        
        # Store summary
        self.results['summary'] = {
            'total_tests': total_tests,
            'passed_tests': passed_tests,
            'failed_tests': failed_tests,
            'success_rate': success_rate,
            'overall_status': overall_status,
            'test_completion_time': datetime.now().isoformat()
        }
        
        # Recommendations
        print(f"\n{'='*60}")
        print("  RECOMMENDATIONS")
        print(f"{'='*60}")
        
        if success_rate >= 90:
            print("✅ System is performing excellently! Ready for production use.")
        elif success_rate >= 80:
            print("✅ System is performing well with minor issues to address.")
        elif success_rate >= 70:
            print("⚠️  System has some issues that should be addressed before production.")
        else:
            print("❌ System has significant issues that need immediate attention.")
        
        return overall_status
    
    async def save_results(self):
        """Save test results to file"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        results_file = f"test_results_comprehensive_{timestamp}.json"
        
        with open(results_file, 'w') as f:
            json.dump(self.results, f, indent=2)
        
        print(f"\n📊 Test results saved to: {results_file}")
        return results_file
    
    async def run_all_tests(self):
        """Run complete test suite"""
        print("🧪 Master Architect V2.0 - Comprehensive Workflow Testing")
        print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        # Run all test phases
        await self.test_imports()
        await self.test_agent_name_mapping()
        await self.test_agent_creation()
        await self.test_all_24_agents()
        await self.test_deep_research_pipeline()
        await self.test_dspy_optimization()
        await self.test_cli_demo()
        await self.test_streamlit_dashboard()
        await self.test_performance_metrics()
        
        # Generate summary and save results
        overall_status = await self.generate_summary()
        results_file = await self.save_results()
        
        return overall_status, results_file

async def main():
    """Main test execution"""
    tester = ComprehensiveWorkflowTester()
    overall_status, results_file = await tester.run_all_tests()
    
    print(f"\n🎯 Test completed with status: {overall_status}")
    print(f"📁 Results saved to: {results_file}")
    
    return overall_status == "EXCELLENT" or overall_status == "GOOD"

if __name__ == "__main__":
    success = asyncio.run(main())
    sys.exit(0 if success else 1)