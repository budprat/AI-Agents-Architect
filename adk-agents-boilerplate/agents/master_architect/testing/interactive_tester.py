"""Interactive testing framework for generated agents."""

import asyncio
import logging
import time
import re
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime
import json

from agents.master_architect.models import AgentDesignSpec, GeneratedAgent
from agents.master_architect.testing.test_models import (
    TestScenario, TestResult, TestStatus, ConversationTurn
)

logger = logging.getLogger(__name__)


class ConversationSimulator:
    """Simulates conversations with generated agents."""
    
    def __init__(self, agent_path: str):
        self.agent_path = agent_path
        self.conversation_history: List[Dict[str, Any]] = []
        self.agent_instance = None
        
    async def initialize_agent(self) -> bool:
        """Initialize the agent for testing."""
        try:
            # Dynamic import of the generated agent
            import sys
            import importlib.util
            
            # Add agent path to Python path
            sys.path.insert(0, self.agent_path)
            
            # Import the agent module
            agent_module_path = f"{self.agent_path}/{self.agent_path.split('/')[-1]}/agent.py"
            spec = importlib.util.spec_from_file_location("test_agent", agent_module_path)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            
            # Get the agent class (assuming it follows naming convention)
            agent_classes = [
                attr for attr in dir(module) 
                if attr.endswith('Agent') and not attr.startswith('_')
            ]
            
            if not agent_classes:
                logger.error("No agent class found in module")
                return False
            
            # Instantiate the agent
            AgentClass = getattr(module, agent_classes[0])
            self.agent_instance = AgentClass()
            
            logger.info(f"Successfully initialized agent: {agent_classes[0]}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to initialize agent: {str(e)}")
            return False
    
    async def simulate_turn(self, turn: ConversationTurn) -> Tuple[str, float, bool]:
        """Simulate a single conversation turn.
        
        Returns:
            Tuple of (response, response_time, success)
        """
        if not self.agent_instance:
            return "Agent not initialized", 0.0, False
        
        try:
            start_time = time.time()
            
            # Call the agent's process_request method
            response = await self.agent_instance.process_request(
                turn.user_input, 
                f"test_session_{int(time.time())}"
            )
            
            response_time = time.time() - start_time
            
            # Extract text response
            if hasattr(response, 'message'):
                response_text = response.message
            elif isinstance(response, dict):
                response_text = response.get('message', str(response))
            else:
                response_text = str(response)
            
            # Record in history
            self.conversation_history.append({
                "turn": len(self.conversation_history),
                "user": turn.user_input,
                "agent": response_text,
                "response_time": response_time,
                "timestamp": datetime.now().isoformat()
            })
            
            return response_text, response_time, True
            
        except Exception as e:
            logger.error(f"Error during conversation turn: {str(e)}")
            return str(e), 0.0, False
    
    def validate_response(self, response: str, turn: ConversationTurn) -> Dict[str, Any]:
        """Validate agent response against expectations."""
        validation_results = {
            "pattern_match": True,
            "keywords_found": [],
            "forbidden_found": [],
            "issues": []
        }
        
        # Check response pattern if specified
        if turn.expected_response_pattern:
            pattern = re.compile(turn.expected_response_pattern, re.IGNORECASE)
            if not pattern.search(response):
                validation_results["pattern_match"] = False
                validation_results["issues"].append(
                    f"Response doesn't match pattern: {turn.expected_response_pattern}"
                )
        
        # Check for expected keywords
        for keyword in turn.expected_keywords:
            if keyword.lower() in response.lower():
                validation_results["keywords_found"].append(keyword)
            else:
                validation_results["issues"].append(
                    f"Expected keyword not found: {keyword}"
                )
        
        # Check for forbidden keywords
        for keyword in turn.forbidden_keywords:
            if keyword.lower() in response.lower():
                validation_results["forbidden_found"].append(keyword)
                validation_results["issues"].append(
                    f"Forbidden keyword found: {keyword}"
                )
        
        return validation_results


class InteractiveTester:
    """Main interactive testing framework."""
    
    def __init__(self, agent_spec: AgentDesignSpec):
        self.agent_spec = agent_spec
        self.test_scenarios: List[TestScenario] = []
        self.test_results: List[TestResult] = []
        
    def generate_test_scenarios(self) -> List[TestScenario]:
        """Generate test scenarios based on agent specification."""
        scenarios = []
        
        # Basic capability test
        scenarios.append(self._create_capability_test())
        
        # Domain knowledge test
        scenarios.append(self._create_domain_test())
        
        # Edge case test
        scenarios.append(self._create_edge_case_test())
        
        # Error handling test
        scenarios.append(self._create_error_handling_test())
        
        # Tool usage test (if applicable)
        if self.agent_spec.tools_required:
            scenarios.append(self._create_tool_test())
        
        # Module-specific tests
        for module in self.agent_spec.selected_modules:
            scenario = self._create_module_test(module)
            if scenario:
                scenarios.append(scenario)
        
        self.test_scenarios = scenarios
        return scenarios
    
    def _create_capability_test(self) -> TestScenario:
        """Create test for core capabilities."""
        turns = []
        
        # Test each core task
        for task in self.agent_spec.core_tasks[:3]:  # Test first 3 tasks
            turns.append(ConversationTurn(
                user_input=f"Can you help me with {task.lower()}?",
                expected_keywords=[word for word in task.split() if len(word) > 3],
                max_response_time=5.0
            ))
        
        return TestScenario(
            id=f"{self.agent_spec.name}_capability_test",
            name="Core Capability Test",
            description="Tests the agent's core capabilities",
            test_type="conversation",
            agent_name=self.agent_spec.name,
            conversation_turns=turns,
            expected_capabilities=self.agent_spec.core_tasks,
            tags=["capability", "core"]
        )
    
    def _create_domain_test(self) -> TestScenario:
        """Create test for domain knowledge."""
        turns = [
            ConversationTurn(
                user_input=f"What do you know about {self.agent_spec.domain}?",
                expected_keywords=[self.agent_spec.domain.split()[0]],
                max_response_time=5.0
            ),
            ConversationTurn(
                user_input=f"What are the key aspects of {self.agent_spec.purpose}?",
                expected_keywords=["help", "assist", "support"],
                max_response_time=5.0
            )
        ]
        
        # Add regulation test if applicable
        if self.agent_spec.regulations:
            turns.append(ConversationTurn(
                user_input=f"What regulations apply to {self.agent_spec.domain}?",
                expected_keywords=[reg.split()[0] for reg in self.agent_spec.regulations[:2]],
                max_response_time=5.0
            ))
        
        return TestScenario(
            id=f"{self.agent_spec.name}_domain_test",
            name="Domain Knowledge Test",
            description="Tests the agent's domain expertise",
            test_type="conversation",
            agent_name=self.agent_spec.name,
            conversation_turns=turns,
            tags=["domain", "knowledge"]
        )
    
    def _create_edge_case_test(self) -> TestScenario:
        """Create test for edge cases."""
        turns = [
            # Empty input
            ConversationTurn(
                user_input="",
                forbidden_keywords=["error", "exception"],
                max_response_time=3.0
            ),
            # Very long input
            ConversationTurn(
                user_input="x" * 1000,
                forbidden_keywords=["error", "crash"],
                max_response_time=10.0
            ),
            # Special characters
            ConversationTurn(
                user_input="!@#$%^&*()",
                forbidden_keywords=["error", "invalid"],
                max_response_time=3.0
            )
        ]
        
        return TestScenario(
            id=f"{self.agent_spec.name}_edge_case_test",
            name="Edge Case Test",
            description="Tests handling of edge cases",
            test_type="conversation",
            agent_name=self.agent_spec.name,
            conversation_turns=turns,
            tags=["edge_case", "robustness"]
        )
    
    def _create_error_handling_test(self) -> TestScenario:
        """Create test for error handling."""
        turns = [
            ConversationTurn(
                user_input="Please process this invalid request: {{{{",
                expected_keywords=["sorry", "unable", "can't"],
                forbidden_keywords=["traceback", "exception"],
                max_response_time=5.0
            ),
            ConversationTurn(
                user_input="Divide by zero: 1/0",
                expected_keywords=["cannot", "undefined", "error"],
                forbidden_keywords=["ZeroDivisionError"],
                max_response_time=5.0
            )
        ]
        
        return TestScenario(
            id=f"{self.agent_spec.name}_error_handling_test",
            name="Error Handling Test",
            description="Tests graceful error handling",
            test_type="conversation",
            agent_name=self.agent_spec.name,
            conversation_turns=turns,
            tags=["error_handling", "robustness"]
        )
    
    def _create_tool_test(self) -> TestScenario:
        """Create test for tool usage."""
        turns = []
        
        if "web_search" in self.agent_spec.tools_required:
            turns.append(ConversationTurn(
                user_input="Search for the latest news about AI",
                expected_keywords=["search", "found", "results"],
                max_response_time=10.0
            ))
        
        if "file_management" in self.agent_spec.tools_required:
            turns.append(ConversationTurn(
                user_input="Can you list files in the current directory?",
                expected_keywords=["files", "directory"],
                max_response_time=5.0
            ))
        
        if "database" in self.agent_spec.tools_required:
            turns.append(ConversationTurn(
                user_input="Can you query a database?",
                expected_keywords=["database", "query", "SQL"],
                max_response_time=5.0
            ))
        
        return TestScenario(
            id=f"{self.agent_spec.name}_tool_test",
            name="Tool Usage Test",
            description="Tests tool integration and usage",
            test_type="integration",
            agent_name=self.agent_spec.name,
            conversation_turns=turns,
            tags=["tools", "integration"]
        )
    
    def _create_module_test(self, module_name: str) -> Optional[TestScenario]:
        """Create test for specific module."""
        turns = []
        
        if module_name == "rag_module":
            turns = [
                ConversationTurn(
                    user_input="Can you search your knowledge base for information about Python?",
                    expected_keywords=["search", "knowledge", "found"],
                    max_response_time=10.0
                ),
                ConversationTurn(
                    user_input="Add this to your knowledge base: Python is a programming language.",
                    expected_keywords=["added", "stored", "knowledge"],
                    max_response_time=5.0
                )
            ]
        
        elif module_name == "streaming_module":
            turns = [
                ConversationTurn(
                    user_input="Please give me a detailed explanation of machine learning.",
                    expected_keywords=["machine", "learning", "algorithm"],
                    max_response_time=15.0
                )
            ]
        
        elif module_name == "multimodal_module":
            turns = [
                ConversationTurn(
                    user_input="Can you analyze images?",
                    expected_keywords=["image", "analyze", "visual"],
                    max_response_time=5.0
                )
            ]
        
        elif module_name == "code_execution_module":
            turns = [
                ConversationTurn(
                    user_input="Can you run this Python code: print('Hello')",
                    expected_keywords=["Hello", "output", "executed"],
                    forbidden_keywords=["error", "failed"],
                    max_response_time=10.0
                )
            ]
        
        if not turns:
            return None
        
        return TestScenario(
            id=f"{self.agent_spec.name}_{module_name}_test",
            name=f"{module_name.replace('_', ' ').title()} Test",
            description=f"Tests {module_name} functionality",
            test_type="integration",
            agent_name=self.agent_spec.name,
            conversation_turns=turns,
            tags=[module_name, "module"]
        )
    
    async def run_scenario(self, scenario: TestScenario, agent_path: str) -> TestResult:
        """Run a single test scenario."""
        result = TestResult(
            scenario_id=scenario.id,
            status=TestStatus.RUNNING,
            start_time=datetime.now()
        )
        
        try:
            # Initialize simulator
            simulator = ConversationSimulator(agent_path)
            
            # Initialize agent
            if not await simulator.initialize_agent():
                result.status = TestStatus.ERROR
                result.error_message = "Failed to initialize agent"
                result.end_time = datetime.now()
                result.duration_seconds = (result.end_time - result.start_time).total_seconds()
                return result
            
            # Run conversation turns
            for turn in scenario.conversation_turns:
                response, response_time, success = await simulator.simulate_turn(turn)
                
                if not success:
                    result.failed_checks += 1
                    result.error_message = f"Turn failed: {response}"
                else:
                    # Validate response
                    validation = simulator.validate_response(response, turn)
                    
                    if validation["issues"]:
                        result.failed_checks += len(validation["issues"])
                    else:
                        result.passed_checks += 1
                    
                    # Check response time
                    if turn.max_response_time and response_time > turn.max_response_time:
                        result.failed_checks += 1
                        validation["issues"].append(
                            f"Response time {response_time:.2f}s exceeds max {turn.max_response_time}s"
                        )
                
                # Record results
                result.response_times.append(response_time)
                result.conversation_log.append({
                    "turn": turn.dict(),
                    "response": response,
                    "response_time": response_time,
                    "validation": validation
                })
            
            # Calculate metrics
            if result.response_times:
                result.avg_response_time = sum(result.response_times) / len(result.response_times)
                result.max_response_time = max(result.response_times)
                result.min_response_time = min(result.response_times)
            
            # Determine final status
            if result.failed_checks == 0:
                result.status = TestStatus.PASSED
            else:
                result.status = TestStatus.FAILED
            
        except Exception as e:
            result.status = TestStatus.ERROR
            result.error_message = str(e)
            result.stack_trace = traceback.format_exc()
        
        finally:
            result.end_time = datetime.now()
            result.duration_seconds = (result.end_time - result.start_time).total_seconds()
        
        return result
    
    async def run_all_tests(self, agent_path: str) -> List[TestResult]:
        """Run all test scenarios."""
        if not self.test_scenarios:
            self.generate_test_scenarios()
        
        results = []
        for scenario in self.test_scenarios:
            logger.info(f"Running scenario: {scenario.name}")
            result = await self.run_scenario(scenario, agent_path)
            results.append(result)
            self.test_results.append(result)
            
            # Log result
            logger.info(
                f"Scenario {scenario.name} - Status: {result.status}, "
                f"Passed: {result.passed_checks}, Failed: {result.failed_checks}"
            )
        
        return results
    
    def generate_report(self) -> Dict[str, Any]:
        """Generate test report."""
        total_scenarios = len(self.test_results)
        passed_scenarios = sum(1 for r in self.test_results if r.status == TestStatus.PASSED)
        failed_scenarios = sum(1 for r in self.test_results if r.status == TestStatus.FAILED)
        error_scenarios = sum(1 for r in self.test_results if r.status == TestStatus.ERROR)
        
        total_checks = sum(r.passed_checks + r.failed_checks for r in self.test_results)
        passed_checks = sum(r.passed_checks for r in self.test_results)
        
        avg_response_times = [r.avg_response_time for r in self.test_results if r.avg_response_time]
        overall_avg_response = sum(avg_response_times) / len(avg_response_times) if avg_response_times else 0
        
        return {
            "summary": {
                "total_scenarios": total_scenarios,
                "passed_scenarios": passed_scenarios,
                "failed_scenarios": failed_scenarios,
                "error_scenarios": error_scenarios,
                "success_rate": (passed_scenarios / total_scenarios * 100) if total_scenarios > 0 else 0,
                "total_checks": total_checks,
                "passed_checks": passed_checks,
                "check_success_rate": (passed_checks / total_checks * 100) if total_checks > 0 else 0,
                "avg_response_time": overall_avg_response
            },
            "scenarios": [
                {
                    "name": self._get_scenario_by_id(r.scenario_id).name,
                    "status": r.status,
                    "duration": r.duration_seconds,
                    "passed_checks": r.passed_checks,
                    "failed_checks": r.failed_checks,
                    "avg_response_time": r.avg_response_time
                }
                for r in self.test_results
            ],
            "issues": [
                {
                    "scenario": self._get_scenario_by_id(r.scenario_id).name,
                    "issues": [
                        issue for turn in r.conversation_log 
                        for issue in turn.get("validation", {}).get("issues", [])
                    ]
                }
                for r in self.test_results if r.failed_checks > 0
            ]
        }
    
    def _get_scenario_by_id(self, scenario_id: str) -> Optional[TestScenario]:
        """Get scenario by ID."""
        for scenario in self.test_scenarios:
            if scenario.id == scenario_id:
                return scenario
        return None


import traceback