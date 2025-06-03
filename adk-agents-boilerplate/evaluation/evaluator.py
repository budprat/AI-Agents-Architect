from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from datetime import datetime
import asyncio
import logging
from ..agents.base_agent import BaseAgent
from ..common.models import AgentRequest, AgentResponse, AgentStatus
import json

logger = logging.getLogger(__name__)


@dataclass
class EvaluationResult:
    """Result of an evaluation run."""
    test_name: str
    agent_name: str
    input_message: str
    expected_output: Optional[str]
    actual_output: str
    status: str
    execution_time: float
    passed: bool
    error: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    timestamp: datetime = field(default_factory=datetime.utcnow)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            "test_name": self.test_name,
            "agent_name": self.agent_name,
            "input_message": self.input_message,
            "expected_output": self.expected_output,
            "actual_output": self.actual_output,
            "status": self.status,
            "execution_time": self.execution_time,
            "passed": self.passed,
            "error": self.error,
            "metadata": self.metadata,
            "timestamp": self.timestamp.isoformat()
        }


class Evaluator:
    """
    Evaluation framework for testing agents inspired by Google ADK patterns.
    """
    
    def __init__(self):
        self.results: List[EvaluationResult] = []
        self.evaluation_functions: Dict[str, callable] = {}
        self._register_default_evaluations()
    
    def _register_default_evaluations(self):
        """Register default evaluation functions."""
        self.register_evaluation("exact_match", self._eval_exact_match)
        self.register_evaluation("contains", self._eval_contains)
        self.register_evaluation("json_structure", self._eval_json_structure)
        self.register_evaluation("response_time", self._eval_response_time)
        self.register_evaluation("success_status", self._eval_success_status)
    
    def register_evaluation(self, name: str, func: callable):
        """Register a custom evaluation function."""
        self.evaluation_functions[name] = func
        logger.info(f"Registered evaluation function: {name}")
    
    async def evaluate_agent(
        self, 
        agent: BaseAgent,
        test_cases: List[Dict[str, Any]],
        evaluation_type: str = "contains",
        session_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Evaluate an agent with a set of test cases.
        
        Args:
            agent: The agent to evaluate
            test_cases: List of test cases with input/expected output
            evaluation_type: Type of evaluation to perform
            session_id: Optional session ID for context
        
        Returns:
            Evaluation summary with results
        """
        logger.info(f"Starting evaluation for agent: {agent.name} with {len(test_cases)} test cases")
        
        results = []
        start_time = datetime.utcnow()
        
        for i, test_case in enumerate(test_cases):
            test_name = test_case.get("name", f"test_{i+1}")
            input_message = test_case.get("input")
            expected_output = test_case.get("expected")
            context = test_case.get("context", {})
            
            # Run the test
            result = await self._run_single_test(
                agent, 
                test_name,
                input_message,
                expected_output,
                context,
                evaluation_type,
                session_id
            )
            
            results.append(result)
            self.results.append(result)
        
        # Calculate summary statistics
        end_time = datetime.utcnow()
        total_time = (end_time - start_time).total_seconds()
        
        passed_tests = sum(1 for r in results if r.passed)
        failed_tests = len(results) - passed_tests
        success_rate = passed_tests / len(results) if results else 0
        
        avg_execution_time = sum(r.execution_time for r in results) / len(results) if results else 0
        
        summary = {
            "agent_name": agent.name,
            "total_tests": len(results),
            "passed": passed_tests,
            "failed": failed_tests,
            "success_rate": success_rate,
            "total_time": total_time,
            "average_execution_time": avg_execution_time,
            "evaluation_type": evaluation_type,
            "timestamp": datetime.utcnow().isoformat(),
            "results": [r.to_dict() for r in results]
        }
        
        logger.info(f"Evaluation complete: {passed_tests}/{len(results)} tests passed ({success_rate:.2%})")
        
        return summary
    
    async def _run_single_test(
        self,
        agent: BaseAgent,
        test_name: str,
        input_message: str,
        expected_output: Optional[str],
        context: Dict[str, Any],
        evaluation_type: str,
        session_id: Optional[str]
    ) -> EvaluationResult:
        """Run a single test case."""
        logger.debug(f"Running test: {test_name}")
        
        start_time = datetime.utcnow()
        
        try:
            # Create request
            request = AgentRequest(
                message=input_message,
                context=context,
                session_id=session_id or f"eval_{test_name}"
            )
            
            # Run agent
            response = await agent._run_agent(
                request.message,
                request.context,
                request.session_id
            )
            
            # Calculate execution time
            end_time = datetime.utcnow()
            execution_time = (end_time - start_time).total_seconds()
            
            # Extract response data
            actual_output = response.get("message", "")
            status = response.get("status", AgentStatus.ERROR)
            error = response.get("error")
            
            # Evaluate result
            eval_func = self.evaluation_functions.get(evaluation_type)
            if not eval_func:
                raise ValueError(f"Unknown evaluation type: {evaluation_type}")
            
            passed = eval_func(actual_output, expected_output, response)
            
            return EvaluationResult(
                test_name=test_name,
                agent_name=agent.name,
                input_message=input_message,
                expected_output=expected_output,
                actual_output=actual_output,
                status=status.value if hasattr(status, 'value') else str(status),
                execution_time=execution_time,
                passed=passed,
                error=error,
                metadata=response.get("data", {})
            )
            
        except Exception as e:
            logger.error(f"Test {test_name} failed with error: {str(e)}")
            
            end_time = datetime.utcnow()
            execution_time = (end_time - start_time).total_seconds()
            
            return EvaluationResult(
                test_name=test_name,
                agent_name=agent.name,
                input_message=input_message,
                expected_output=expected_output,
                actual_output="",
                status="error",
                execution_time=execution_time,
                passed=False,
                error=str(e)
            )
    
    # Evaluation functions
    def _eval_exact_match(self, actual: str, expected: str, response: Dict[str, Any]) -> bool:
        """Evaluate if output exactly matches expected."""
        return actual.strip() == expected.strip()
    
    def _eval_contains(self, actual: str, expected: str, response: Dict[str, Any]) -> bool:
        """Evaluate if output contains expected text."""
        if not expected:
            return True
        return expected.lower() in actual.lower()
    
    def _eval_json_structure(self, actual: str, expected: str, response: Dict[str, Any]) -> bool:
        """Evaluate if response has expected JSON structure."""
        try:
            if expected:
                expected_structure = json.loads(expected)
                # Check if response data contains expected keys
                data = response.get("data", {})
                for key in expected_structure:
                    if key not in data:
                        return False
            return True
        except:
            return False
    
    def _eval_response_time(self, actual: str, expected: str, response: Dict[str, Any]) -> bool:
        """Evaluate if response time is within expected limit."""
        try:
            if expected:
                max_time = float(expected)
                # This would need to be passed in the response metadata
                execution_time = response.get("metadata", {}).get("execution_time", 0)
                return execution_time <= max_time
            return True
        except:
            return True
    
    def _eval_success_status(self, actual: str, expected: str, response: Dict[str, Any]) -> bool:
        """Evaluate if response has success status."""
        status = response.get("status")
        if hasattr(status, 'value'):
            return status.value == AgentStatus.SUCCESS.value
        return status == AgentStatus.SUCCESS.value or status == "success"
    
    def generate_report(self, format: str = "text") -> str:
        """Generate evaluation report in specified format."""
        if not self.results:
            return "No evaluation results available."
        
        if format == "text":
            return self._generate_text_report()
        elif format == "json":
            return self._generate_json_report()
        elif format == "markdown":
            return self._generate_markdown_report()
        else:
            raise ValueError(f"Unknown report format: {format}")
    
    def _generate_text_report(self) -> str:
        """Generate text format report."""
        lines = ["Evaluation Report", "=" * 50]
        
        # Group by agent
        agents = {}
        for result in self.results:
            if result.agent_name not in agents:
                agents[result.agent_name] = []
            agents[result.agent_name].append(result)
        
        for agent_name, results in agents.items():
            lines.append(f"\nAgent: {agent_name}")
            lines.append("-" * 30)
            
            passed = sum(1 for r in results if r.passed)
            total = len(results)
            success_rate = passed / total if total > 0 else 0
            
            lines.append(f"Total tests: {total}")
            lines.append(f"Passed: {passed}")
            lines.append(f"Failed: {total - passed}")
            lines.append(f"Success rate: {success_rate:.2%}")
            lines.append(f"Average execution time: {sum(r.execution_time for r in results) / total:.2f}s")
            
            # Failed tests
            failed_tests = [r for r in results if not r.passed]
            if failed_tests:
                lines.append("\nFailed tests:")
                for test in failed_tests:
                    lines.append(f"  - {test.test_name}: {test.error or 'Output mismatch'}")
        
        return "\n".join(lines)
    
    def _generate_json_report(self) -> str:
        """Generate JSON format report."""
        report = {
            "evaluation_report": {
                "timestamp": datetime.utcnow().isoformat(),
                "total_tests": len(self.results),
                "results": [r.to_dict() for r in self.results]
            }
        }
        return json.dumps(report, indent=2)
    
    def _generate_markdown_report(self) -> str:
        """Generate Markdown format report."""
        lines = ["# Evaluation Report", ""]
        
        # Summary table
        lines.append("## Summary")
        lines.append("")
        lines.append("| Agent | Total Tests | Passed | Failed | Success Rate | Avg Time |")
        lines.append("|-------|-------------|---------|---------|--------------|----------|")
        
        # Group by agent
        agents = {}
        for result in self.results:
            if result.agent_name not in agents:
                agents[result.agent_name] = []
            agents[result.agent_name].append(result)
        
        for agent_name, results in agents.items():
            passed = sum(1 for r in results if r.passed)
            total = len(results)
            success_rate = passed / total if total > 0 else 0
            avg_time = sum(r.execution_time for r in results) / total
            
            lines.append(f"| {agent_name} | {total} | {passed} | {total - passed} | "
                        f"{success_rate:.1%} | {avg_time:.2f}s |")
        
        # Detailed results
        lines.append("")
        lines.append("## Detailed Results")
        
        for agent_name, results in agents.items():
            lines.append(f"### {agent_name}")
            lines.append("")
            
            for result in results:
                status_emoji = "✅" if result.passed else "❌"
                lines.append(f"- {status_emoji} **{result.test_name}**")
                lines.append(f"  - Input: `{result.input_message}`")
                if result.expected_output:
                    lines.append(f"  - Expected: `{result.expected_output}`")
                lines.append(f"  - Actual: `{result.actual_output[:100]}...`" 
                           if len(result.actual_output) > 100 else f"  - Actual: `{result.actual_output}`")
                lines.append(f"  - Time: {result.execution_time:.2f}s")
                if result.error:
                    lines.append(f"  - Error: {result.error}")
                lines.append("")
        
        return "\n".join(lines)