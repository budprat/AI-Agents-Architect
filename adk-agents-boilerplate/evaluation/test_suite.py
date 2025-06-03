from typing import Dict, Any, List, Optional, Callable
from dataclasses import dataclass, field
import yaml
import json
import logging
from pathlib import Path

logger = logging.getLogger(__name__)


@dataclass
class TestCase:
    """Individual test case for agent evaluation."""
    name: str
    input: str
    expected: Optional[str] = None
    context: Dict[str, Any] = field(default_factory=dict)
    evaluation_type: str = "contains"
    tags: List[str] = field(default_factory=list)
    timeout: float = 30.0
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "name": self.name,
            "input": self.input,
            "expected": self.expected,
            "context": self.context,
            "evaluation_type": self.evaluation_type,
            "tags": self.tags,
            "timeout": self.timeout,
            "metadata": self.metadata
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "TestCase":
        """Create TestCase from dictionary."""
        return cls(**data)


class TestSuite:
    """
    Test suite manager for organizing and running agent tests.
    Inspired by Google ADK's evaluation patterns.
    """
    
    def __init__(self, name: str = "default"):
        self.name = name
        self.test_cases: List[TestCase] = []
        self.test_groups: Dict[str, List[TestCase]] = {}
        self.setup_functions: List[Callable] = []
        self.teardown_functions: List[Callable] = []
    
    def add_test(self, test_case: TestCase):
        """Add a test case to the suite."""
        self.test_cases.append(test_case)
        
        # Group by tags
        for tag in test_case.tags:
            if tag not in self.test_groups:
                self.test_groups[tag] = []
            self.test_groups[tag].append(test_case)
        
        logger.debug(f"Added test case: {test_case.name}")
    
    def add_tests_from_dict(self, tests: List[Dict[str, Any]]):
        """Add multiple test cases from dictionaries."""
        for test_data in tests:
            test_case = TestCase.from_dict(test_data)
            self.add_test(test_case)
    
    def load_from_file(self, file_path: str):
        """Load test cases from a YAML or JSON file."""
        path = Path(file_path)
        
        if not path.exists():
            raise FileNotFoundError(f"Test file not found: {file_path}")
        
        with open(path, 'r') as f:
            if path.suffix in ['.yaml', '.yml']:
                data = yaml.safe_load(f)
            elif path.suffix == '.json':
                data = json.load(f)
            else:
                raise ValueError(f"Unsupported file format: {path.suffix}")
        
        # Load test suite metadata
        if "suite" in data:
            self.name = data["suite"].get("name", self.name)
        
        # Load test cases
        if "tests" in data:
            self.add_tests_from_dict(data["tests"])
        
        logger.info(f"Loaded {len(self.test_cases)} test cases from {file_path}")
    
    def save_to_file(self, file_path: str):
        """Save test cases to a YAML or JSON file."""
        path = Path(file_path)
        
        data = {
            "suite": {
                "name": self.name,
                "total_tests": len(self.test_cases)
            },
            "tests": [tc.to_dict() for tc in self.test_cases]
        }
        
        with open(path, 'w') as f:
            if path.suffix in ['.yaml', '.yml']:
                yaml.dump(data, f, default_flow_style=False)
            elif path.suffix == '.json':
                json.dump(data, f, indent=2)
            else:
                raise ValueError(f"Unsupported file format: {path.suffix}")
        
        logger.info(f"Saved {len(self.test_cases)} test cases to {file_path}")
    
    def get_tests_by_tag(self, tag: str) -> List[TestCase]:
        """Get all test cases with a specific tag."""
        return self.test_groups.get(tag, [])
    
    def get_tests_by_evaluation_type(self, eval_type: str) -> List[TestCase]:
        """Get all test cases with a specific evaluation type."""
        return [tc for tc in self.test_cases if tc.evaluation_type == eval_type]
    
    def add_setup(self, func: Callable):
        """Add a setup function to run before tests."""
        self.setup_functions.append(func)
    
    def add_teardown(self, func: Callable):
        """Add a teardown function to run after tests."""
        self.teardown_functions.append(func)
    
    async def run_setup(self):
        """Run all setup functions."""
        for func in self.setup_functions:
            if asyncio.iscoroutinefunction(func):
                await func()
            else:
                func()
    
    async def run_teardown(self):
        """Run all teardown functions."""
        for func in self.teardown_functions:
            if asyncio.iscoroutinefunction(func):
                await func()
            else:
                func()
    
    def create_standard_test_suite(self, agent_type: str) -> List[TestCase]:
        """Create standard test cases for common agent types."""
        standard_tests = {
            "calculator": [
                TestCase("basic_addition", "What is 2 + 2?", "4", evaluation_type="contains"),
                TestCase("basic_multiplication", "Calculate 5 * 6", "30", evaluation_type="contains"),
                TestCase("complex_expression", "Solve (10 + 5) * 2 - 8", "22", evaluation_type="contains"),
                TestCase("division", "What is 100 divided by 4?", "25", evaluation_type="contains"),
                TestCase("percentage", "What is 20% of 150?", "30", evaluation_type="contains"),
            ],
            "weather": [
                TestCase("current_weather", "What's the weather in New York?", "weather", evaluation_type="contains"),
                TestCase("temperature", "What's the temperature in London?", "temperature", evaluation_type="contains"),
                TestCase("forecast", "Give me the forecast for Tokyo", "forecast", evaluation_type="contains"),
            ],
            "translator": [
                TestCase("english_to_spanish", "Translate 'hello' to Spanish", "hola", evaluation_type="contains"),
                TestCase("english_to_french", "How do you say 'thank you' in French?", "merci", evaluation_type="contains"),
                TestCase("detect_language", "What language is 'Guten Tag'?", "German", evaluation_type="contains"),
            ],
            "router": [
                TestCase("multi_task", "Calculate 10 + 20 and tell me the weather in Paris", 
                        expected=None, evaluation_type="success_status", tags=["complex"]),
                TestCase("parallel_tasks", "Translate 'hello' to Spanish and calculate 5 * 5", 
                        expected=None, evaluation_type="success_status", tags=["parallel"]),
                TestCase("single_routing", "What is 42 divided by 6?", "7", evaluation_type="contains"),
            ],
            "web_research": [
                TestCase("search_query", "Search for information about Python programming", 
                        expected=None, evaluation_type="success_status", tags=["web"]),
                TestCase("url_analysis", "Analyze the content of example.com", 
                        expected=None, evaluation_type="success_status", tags=["web"]),
            ],
            "data_analysis": [
                TestCase("data_processing", "Analyze this data: [1, 2, 3, 4, 5]", 
                        expected=None, evaluation_type="success_status", tags=["data"]),
                TestCase("statistics", "Calculate mean and median of [10, 20, 30, 40, 50]", 
                        expected="30", evaluation_type="contains", tags=["data", "statistics"]),
            ]
        }
        
        tests = standard_tests.get(agent_type, [])
        for test in tests:
            self.add_test(test)
        
        return tests
    
    def generate_benchmark_suite(self) -> List[TestCase]:
        """Generate a comprehensive benchmark test suite."""
        benchmark_tests = []
        
        # Performance tests
        for i in range(5):
            benchmark_tests.append(TestCase(
                f"perf_simple_{i}",
                "What is 1 + 1?",
                "2",
                evaluation_type="response_time",
                tags=["performance", "simple"],
                metadata={"expected_time": 1.0}
            ))
        
        # Complexity tests
        complexity_levels = [
            ("simple", "Calculate 5 + 3", "8"),
            ("moderate", "What is 15% of 200 plus 10?", "40"),
            ("complex", "If I have 100 apples and give away 25%, then buy 50 more, how many do I have?", "125")
        ]
        
        for level, input_msg, expected in complexity_levels:
            benchmark_tests.append(TestCase(
                f"complexity_{level}",
                input_msg,
                expected,
                evaluation_type="contains",
                tags=["complexity", level]
            ))
        
        # Error handling tests
        error_tests = [
            ("invalid_input", "Calculate the square root of negative one", None),
            ("nonsense_query", "Xlorfnab the grindlewhack", None),
            ("empty_input", "", None)
        ]
        
        for name, input_msg, expected in error_tests:
            benchmark_tests.append(TestCase(
                f"error_{name}",
                input_msg,
                expected,
                evaluation_type="success_status",
                tags=["error_handling"]
            ))
        
        # Add all benchmark tests
        for test in benchmark_tests:
            self.add_test(test)
        
        return benchmark_tests
    
    def __len__(self) -> int:
        """Get number of test cases."""
        return len(self.test_cases)
    
    def __repr__(self) -> str:
        """String representation."""
        return f"TestSuite(name='{self.name}', tests={len(self.test_cases)}, groups={list(self.test_groups.keys())})"


# Import asyncio for async function detection
import asyncio