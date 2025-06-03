"""
Evaluation framework for DSPy prompt optimization in ADK agents.
Provides comprehensive evaluation metrics and automated testing capabilities.
"""

from typing import Dict, Any, List, Optional, Callable, Tuple
from dataclasses import dataclass
from abc import ABC, abstractmethod
import asyncio
import json
import logging
from datetime import datetime, timedelta
import statistics
from concurrent.futures import ThreadPoolExecutor
import dspy
from dspy.evaluate import Evaluate

from .models import AgentRequest, AgentResponse, AgentStatus
from .dspy_optimization import DSPyAgentModule, OptimizationResult

logger = logging.getLogger(__name__)


@dataclass
class EvaluationMetrics:
    """Container for evaluation metrics."""
    accuracy: float
    precision: float
    recall: float
    f1_score: float
    response_time: float
    consistency: float
    helpfulness: float
    factual_correctness: float
    overall_score: float
    metadata: Dict[str, Any]


@dataclass
class TestCase:
    """Individual test case for agent evaluation."""
    id: str
    input_message: str
    context: Dict[str, Any]
    expected_outputs: Dict[str, Any]
    evaluation_criteria: List[str]
    difficulty_level: str  # "easy", "medium", "hard"
    category: str  # e.g., "basic_math", "weather_query", "translation"
    metadata: Dict[str, Any] = None


@dataclass
class EvaluationResult:
    """Results from agent evaluation."""
    agent_name: str
    test_suite_id: str
    metrics: EvaluationMetrics
    individual_results: List[Dict[str, Any]]
    optimization_comparison: Optional[Dict[str, float]]
    timestamp: datetime
    total_test_cases: int
    passed_test_cases: int
    failed_test_cases: int
    execution_time: float


class BaseEvaluator(ABC):
    """Base class for agent evaluators."""
    
    @abstractmethod
    def evaluate_response(
        self, 
        test_case: TestCase, 
        response: AgentResponse
    ) -> Dict[str, float]:
        """Evaluate a single response against test case criteria."""
        pass
    
    @abstractmethod
    def get_evaluation_criteria(self) -> List[str]:
        """Get list of evaluation criteria this evaluator supports."""
        pass


class CalculatorEvaluator(BaseEvaluator):
    """Evaluator for calculator agents."""
    
    def evaluate_response(
        self, 
        test_case: TestCase, 
        response: AgentResponse
    ) -> Dict[str, float]:
        """Evaluate calculator response."""
        scores = {}
        
        # Accuracy: Check if numerical result is correct
        if "expected_result" in test_case.expected_outputs:
            expected = test_case.expected_outputs["expected_result"]
            actual = self._extract_numerical_result(response.message)
            tolerance = test_case.expected_outputs.get("tolerance", 0.01)
            
            if actual is not None:
                scores["accuracy"] = 1.0 if abs(actual - expected) <= tolerance else 0.0
            else:
                scores["accuracy"] = 0.0
        
        # Explanation quality: Check if explanation is provided
        if "requires_explanation" in test_case.expected_outputs:
            explanation_words = len(response.message.split())
            scores["explanation_quality"] = min(explanation_words / 20, 1.0)  # Up to 20 words
        
        # Step-by-step reasoning: Check for calculation steps
        if "requires_steps" in test_case.expected_outputs:
            has_steps = any(keyword in response.message.lower() 
                          for keyword in ["step", "first", "then", "next", "="])
            scores["step_by_step"] = 1.0 if has_steps else 0.0
        
        # Error handling: Check appropriate error messages
        if test_case.expected_outputs.get("should_error", False):
            has_error = response.status == AgentStatus.ERROR
            scores["error_handling"] = 1.0 if has_error else 0.0
        
        return scores
    
    def get_evaluation_criteria(self) -> List[str]:
        return ["accuracy", "explanation_quality", "step_by_step", "error_handling"]
    
    def _extract_numerical_result(self, text: str) -> Optional[float]:
        """Extract numerical result from response text."""
        import re
        numbers = re.findall(r'-?\d+\.?\d*(?:[eE][+-]?\d+)?', text)
        try:
            return float(numbers[-1]) if numbers else None
        except:
            return None


class WeatherEvaluator(BaseEvaluator):
    """Evaluator for weather agents."""
    
    def evaluate_response(
        self, 
        test_case: TestCase, 
        response: AgentResponse
    ) -> Dict[str, float]:
        """Evaluate weather response."""
        scores = {}
        
        # Location accuracy: Check if correct location is mentioned
        if "expected_location" in test_case.expected_outputs:
            expected_location = test_case.expected_outputs["expected_location"].lower()
            location_mentioned = expected_location in response.message.lower()
            scores["location_accuracy"] = 1.0 if location_mentioned else 0.0
        
        # Information completeness: Check for weather details
        weather_keywords = ["temperature", "humid", "wind", "condition", "feel"]
        mentioned_keywords = sum(1 for kw in weather_keywords 
                               if kw in response.message.lower())
        scores["information_completeness"] = min(mentioned_keywords / len(weather_keywords), 1.0)
        
        # Advice quality: Check for weather-related advice
        if test_case.expected_outputs.get("should_include_advice", False):
            advice_keywords = ["recommend", "suggest", "should", "consider", "bring"]
            has_advice = any(kw in response.message.lower() for kw in advice_keywords)
            scores["advice_quality"] = 1.0 if has_advice else 0.0
        
        # Unit handling: Check if temperature units are mentioned
        has_units = any(unit in response.message.lower() 
                       for unit in ["celsius", "fahrenheit", "°c", "°f"])
        scores["unit_handling"] = 1.0 if has_units else 0.0
        
        return scores
    
    def get_evaluation_criteria(self) -> List[str]:
        return ["location_accuracy", "information_completeness", "advice_quality", "unit_handling"]


class TranslationEvaluator(BaseEvaluator):
    """Evaluator for translation agents."""
    
    def evaluate_response(
        self, 
        test_case: TestCase, 
        response: AgentResponse
    ) -> Dict[str, float]:
        """Evaluate translation response."""
        scores = {}
        
        # Translation presence: Check if translation is provided
        if "expected_translation" in test_case.expected_outputs:
            has_translation = len(response.message.strip()) > 0
            scores["translation_presence"] = 1.0 if has_translation else 0.0
        
        # Language detection: Check if source language is correctly identified
        if "expected_source_language" in test_case.expected_outputs:
            expected_lang = test_case.expected_outputs["expected_source_language"]
            lang_mentioned = expected_lang in response.message.lower()
            scores["language_detection"] = 1.0 if lang_mentioned else 0.0
        
        # Cultural context: Check for cultural notes
        cultural_keywords = ["culture", "context", "meaning", "usage", "formal", "informal"]
        has_cultural_info = any(kw in response.message.lower() for kw in cultural_keywords)
        scores["cultural_context"] = 1.0 if has_cultural_info else 0.0
        
        # Pronunciation guide: Check for pronunciation help
        if test_case.expected_outputs.get("should_include_pronunciation", False):
            has_pronunciation = any(kw in response.message.lower() 
                                  for kw in ["pronounce", "pronunciation", "sounds like"])
            scores["pronunciation_guide"] = 1.0 if has_pronunciation else 0.0
        
        return scores
    
    def get_evaluation_criteria(self) -> List[str]:
        return ["translation_presence", "language_detection", "cultural_context", "pronunciation_guide"]


class AgentEvaluationFramework:
    """Main evaluation framework for ADK agents with DSPy optimization."""
    
    def __init__(self):
        self.evaluators = {
            "calculator": CalculatorEvaluator(),
            "weather": WeatherEvaluator(),
            "translation": TranslationEvaluator()
        }
        self.test_suites = {}
        self.evaluation_history = []
    
    def register_evaluator(self, agent_type: str, evaluator: BaseEvaluator):
        """Register a custom evaluator for an agent type."""
        self.evaluators[agent_type] = evaluator
    
    def load_test_suite(self, agent_type: str, test_cases: List[TestCase]):
        """Load test cases for an agent type."""
        self.test_suites[agent_type] = test_cases
    
    def create_calculator_test_suite(self) -> List[TestCase]:
        """Create a comprehensive test suite for calculator agents."""
        return [
            TestCase(
                id="calc_basic_addition",
                input_message="What is 15 + 27?",
                context={},
                expected_outputs={"expected_result": 42, "tolerance": 0.01},
                evaluation_criteria=["accuracy"],
                difficulty_level="easy",
                category="basic_arithmetic"
            ),
            TestCase(
                id="calc_complex_expression",
                input_message="Calculate sin(π/4) + cos(π/3) * 2",
                context={},
                expected_outputs={
                    "expected_result": 1.7071067812,
                    "tolerance": 0.001,
                    "requires_explanation": True,
                    "requires_steps": True
                },
                evaluation_criteria=["accuracy", "explanation_quality", "step_by_step"],
                difficulty_level="hard",
                category="scientific_functions"
            ),
            TestCase(
                id="calc_context_aware",
                input_message="Add 10 to the previous result",
                context={"calculation_history": [{"expression": "5 * 6", "result": 30}]},
                expected_outputs={"expected_result": 40, "tolerance": 0.01},
                evaluation_criteria=["accuracy"],
                difficulty_level="medium",
                category="context_aware"
            ),
            TestCase(
                id="calc_error_handling",
                input_message="Calculate 1/0",
                context={},
                expected_outputs={"should_error": True},
                evaluation_criteria=["error_handling"],
                difficulty_level="medium",
                category="error_handling"
            )
        ]
    
    def create_weather_test_suite(self) -> List[TestCase]:
        """Create a comprehensive test suite for weather agents."""
        return [
            TestCase(
                id="weather_current_simple",
                input_message="What's the weather like in New York?",
                context={},
                expected_outputs={
                    "expected_location": "New York",
                    "should_include_advice": False
                },
                evaluation_criteria=["location_accuracy", "information_completeness"],
                difficulty_level="easy",
                category="current_weather"
            ),
            TestCase(
                id="weather_with_advice",
                input_message="Should I bring an umbrella in London today?",
                context={},
                expected_outputs={
                    "expected_location": "London",
                    "should_include_advice": True
                },
                evaluation_criteria=["location_accuracy", "advice_quality"],
                difficulty_level="medium",
                category="weather_advice"
            ),
            TestCase(
                id="weather_context_aware",
                input_message="What about the weather tomorrow?",
                context={"location_history": ["Paris", "London"]},
                expected_outputs={
                    "expected_location": "London",  # Most recent
                    "should_include_advice": False
                },
                evaluation_criteria=["location_accuracy"],
                difficulty_level="medium",
                category="context_aware"
            )
        ]
    
    def create_translation_test_suite(self) -> List[TestCase]:
        """Create a comprehensive test suite for translation agents."""
        return [
            TestCase(
                id="translation_simple",
                input_message="Translate 'hello' to Spanish",
                context={},
                expected_outputs={
                    "expected_translation": "hola",
                    "expected_source_language": "english"
                },
                evaluation_criteria=["translation_presence", "language_detection"],
                difficulty_level="easy",
                category="basic_translation"
            ),
            TestCase(
                id="translation_with_context",
                input_message="Translate 'thank you' to Japanese with pronunciation",
                context={},
                expected_outputs={
                    "expected_translation": "ありがとう",
                    "should_include_pronunciation": True
                },
                evaluation_criteria=["translation_presence", "pronunciation_guide"],
                difficulty_level="medium",
                category="pronunciation"
            ),
            TestCase(
                id="translation_cultural",
                input_message="How do you say 'good morning' formally in German?",
                context={},
                expected_outputs={
                    "expected_translation": "guten morgen",
                    "cultural_context_needed": True
                },
                evaluation_criteria=["translation_presence", "cultural_context"],
                difficulty_level="medium",
                category="cultural_context"
            )
        ]
    
    async def evaluate_agent(
        self,
        agent,
        agent_type: str,
        test_suite_id: Optional[str] = None,
        custom_test_cases: Optional[List[TestCase]] = None
    ) -> EvaluationResult:
        """
        Evaluate an agent using appropriate test cases.
        
        Args:
            agent: The agent to evaluate
            agent_type: Type of agent (calculator, weather, translation)
            test_suite_id: ID of test suite to use
            custom_test_cases: Custom test cases to use instead
        
        Returns:
            EvaluationResult with comprehensive metrics
        """
        start_time = datetime.now()
        
        # Get test cases
        if custom_test_cases:
            test_cases = custom_test_cases
        elif agent_type in self.test_suites:
            test_cases = self.test_suites[agent_type]
        else:
            # Create default test suite
            if agent_type == "calculator":
                test_cases = self.create_calculator_test_suite()
            elif agent_type == "weather":
                test_cases = self.create_weather_test_suite()
            elif agent_type == "translation":
                test_cases = self.create_translation_test_suite()
            else:
                raise ValueError(f"No test suite available for agent type: {agent_type}")
        
        # Get evaluator
        evaluator = self.evaluators.get(agent_type)
        if not evaluator:
            raise ValueError(f"No evaluator available for agent type: {agent_type}")
        
        # Run evaluations
        individual_results = []
        all_scores = {criterion: [] for criterion in evaluator.get_evaluation_criteria()}
        response_times = []
        
        logger.info(f"Evaluating {agent.name} with {len(test_cases)} test cases")
        
        for test_case in test_cases:
            try:
                # Create request
                request = AgentRequest(
                    message=test_case.input_message,
                    context=test_case.context,
                    metadata={"test_case_id": test_case.id}
                )
                
                # Measure response time
                response_start = datetime.now()
                response = await agent.process_request(request)
                response_time = (datetime.now() - response_start).total_seconds()
                response_times.append(response_time)
                
                # Evaluate response
                scores = evaluator.evaluate_response(test_case, response)
                
                # Record results
                individual_result = {
                    "test_case_id": test_case.id,
                    "difficulty_level": test_case.difficulty_level,
                    "category": test_case.category,
                    "scores": scores,
                    "response_time": response_time,
                    "status": response.status.value,
                    "response_length": len(response.message)
                }
                individual_results.append(individual_result)
                
                # Accumulate scores
                for criterion, score in scores.items():
                    if criterion in all_scores:
                        all_scores[criterion].append(score)
                
            except Exception as e:
                logger.error(f"Error evaluating test case {test_case.id}: {str(e)}")
                individual_results.append({
                    "test_case_id": test_case.id,
                    "error": str(e),
                    "scores": {criterion: 0.0 for criterion in evaluator.get_evaluation_criteria()}
                })
        
        # Calculate metrics
        metrics = self._calculate_evaluation_metrics(all_scores, response_times)
        
        # Count results
        passed_cases = sum(1 for result in individual_results 
                          if "error" not in result and 
                          all(score >= 0.7 for score in result.get("scores", {}).values()))
        failed_cases = len(test_cases) - passed_cases
        
        execution_time = (datetime.now() - start_time).total_seconds()
        
        # Create result
        result = EvaluationResult(
            agent_name=agent.name,
            test_suite_id=test_suite_id or f"{agent_type}_default",
            metrics=metrics,
            individual_results=individual_results,
            optimization_comparison=None,  # Will be filled by comparison methods
            timestamp=start_time,
            total_test_cases=len(test_cases),
            passed_test_cases=passed_cases,
            failed_test_cases=failed_cases,
            execution_time=execution_time
        )
        
        self.evaluation_history.append(result)
        logger.info(f"Evaluation completed: {passed_cases}/{len(test_cases)} passed")
        
        return result
    
    def _calculate_evaluation_metrics(
        self, 
        all_scores: Dict[str, List[float]], 
        response_times: List[float]
    ) -> EvaluationMetrics:
        """Calculate comprehensive evaluation metrics."""
        
        # Calculate average scores for each criterion
        criterion_averages = {}
        for criterion, scores in all_scores.items():
            if scores:
                criterion_averages[criterion] = statistics.mean(scores)
            else:
                criterion_averages[criterion] = 0.0
        
        # Overall accuracy (average of all criteria)
        accuracy = statistics.mean(criterion_averages.values()) if criterion_averages else 0.0
        
        # Response time metrics
        avg_response_time = statistics.mean(response_times) if response_times else 0.0
        
        # Consistency (1 - standard deviation of scores)
        all_flat_scores = [score for scores in all_scores.values() for score in scores]
        consistency = (1.0 - statistics.stdev(all_flat_scores)) if len(all_flat_scores) > 1 else 1.0
        consistency = max(0.0, consistency)  # Ensure non-negative
        
        # Calculate composite scores
        precision = accuracy  # Simplified for now
        recall = accuracy     # Simplified for now
        f1_score = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0.0
        
        # Overall score (weighted combination)
        overall_score = (
            accuracy * 0.4 +
            consistency * 0.2 +
            (1.0 / (1.0 + avg_response_time)) * 0.2 +  # Speed score
            f1_score * 0.2
        )
        
        return EvaluationMetrics(
            accuracy=accuracy,
            precision=precision,
            recall=recall,
            f1_score=f1_score,
            response_time=avg_response_time,
            consistency=consistency,
            helpfulness=criterion_averages.get("advice_quality", 0.0),
            factual_correctness=criterion_averages.get("accuracy", 0.0),
            overall_score=overall_score,
            metadata={
                "criterion_scores": criterion_averages,
                "total_responses": len(response_times),
                "response_time_std": statistics.stdev(response_times) if len(response_times) > 1 else 0.0
            }
        )
    
    async def compare_optimization_impact(
        self,
        agent_before,
        agent_after,
        agent_type: str
    ) -> Dict[str, Any]:
        """
        Compare agent performance before and after optimization.
        
        Args:
            agent_before: Agent before optimization
            agent_after: Agent after optimization
            agent_type: Type of agent
        
        Returns:
            Comparison results with improvement metrics
        """
        
        # Evaluate both agents
        result_before = await self.evaluate_agent(agent_before, agent_type)
        result_after = await self.evaluate_agent(agent_after, agent_type)
        
        # Calculate improvements
        improvements = {}
        
        metrics_before = result_before.metrics
        metrics_after = result_after.metrics
        
        for metric_name in ["accuracy", "precision", "recall", "f1_score", "consistency", "overall_score"]:
            before_value = getattr(metrics_before, metric_name)
            after_value = getattr(metrics_after, metric_name)
            
            if before_value > 0:
                improvement = ((after_value - before_value) / before_value) * 100
            else:
                improvement = 100 if after_value > 0 else 0
            
            improvements[f"{metric_name}_improvement"] = improvement
        
        # Response time improvement (negative is better)
        time_improvement = ((metrics_before.response_time - metrics_after.response_time) / 
                           metrics_before.response_time * 100) if metrics_before.response_time > 0 else 0
        improvements["response_time_improvement"] = time_improvement
        
        return {
            "before_evaluation": result_before,
            "after_evaluation": result_after,
            "improvements": improvements,
            "summary": {
                "overall_improvement": improvements.get("overall_score_improvement", 0),
                "accuracy_improvement": improvements.get("accuracy_improvement", 0),
                "speed_improvement": time_improvement,
                "recommendation": self._generate_optimization_recommendation(improvements)
            }
        }
    
    def _generate_optimization_recommendation(self, improvements: Dict[str, float]) -> str:
        """Generate recommendation based on optimization results."""
        overall_improvement = improvements.get("overall_score_improvement", 0)
        accuracy_improvement = improvements.get("accuracy_improvement", 0)
        
        if overall_improvement > 10:
            return "Excellent optimization results. Deploy to production."
        elif overall_improvement > 5:
            return "Good optimization results. Consider additional fine-tuning."
        elif overall_improvement > 0:
            return "Modest improvements. Monitor performance and continue optimization."
        else:
            return "No significant improvement. Review optimization strategy."
    
    def generate_evaluation_report(
        self, 
        evaluation_result: EvaluationResult,
        include_detailed_analysis: bool = True
    ) -> Dict[str, Any]:
        """Generate a comprehensive evaluation report."""
        
        report = {
            "summary": {
                "agent_name": evaluation_result.agent_name,
                "test_suite": evaluation_result.test_suite_id,
                "timestamp": evaluation_result.timestamp.isoformat(),
                "overall_score": evaluation_result.metrics.overall_score,
                "pass_rate": evaluation_result.passed_test_cases / evaluation_result.total_test_cases,
                "execution_time": evaluation_result.execution_time
            },
            "metrics": {
                "accuracy": evaluation_result.metrics.accuracy,
                "precision": evaluation_result.metrics.precision,
                "recall": evaluation_result.metrics.recall,
                "f1_score": evaluation_result.metrics.f1_score,
                "consistency": evaluation_result.metrics.consistency,
                "avg_response_time": evaluation_result.metrics.response_time
            },
            "test_results": {
                "total_cases": evaluation_result.total_test_cases,
                "passed": evaluation_result.passed_test_cases,
                "failed": evaluation_result.failed_test_cases,
                "pass_percentage": (evaluation_result.passed_test_cases / 
                                  evaluation_result.total_test_cases * 100)
            }
        }
        
        if include_detailed_analysis:
            # Category analysis
            category_analysis = {}
            for result in evaluation_result.individual_results:
                category = result.get("category", "unknown")
                if category not in category_analysis:
                    category_analysis[category] = {"total": 0, "passed": 0, "scores": []}
                
                category_analysis[category]["total"] += 1
                if "error" not in result and all(score >= 0.7 for score in result.get("scores", {}).values()):
                    category_analysis[category]["passed"] += 1
                
                if "scores" in result:
                    avg_score = statistics.mean(result["scores"].values())
                    category_analysis[category]["scores"].append(avg_score)
            
            # Calculate category statistics
            for category, data in category_analysis.items():
                data["pass_rate"] = data["passed"] / data["total"] if data["total"] > 0 else 0
                data["avg_score"] = statistics.mean(data["scores"]) if data["scores"] else 0
            
            report["detailed_analysis"] = {
                "category_performance": category_analysis,
                "difficulty_analysis": self._analyze_by_difficulty(evaluation_result.individual_results),
                "individual_results": evaluation_result.individual_results
            }
        
        return report
    
    def _analyze_by_difficulty(self, individual_results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze performance by difficulty level."""
        difficulty_analysis = {}
        
        for result in individual_results:
            difficulty = result.get("difficulty_level", "unknown")
            if difficulty not in difficulty_analysis:
                difficulty_analysis[difficulty] = {"total": 0, "passed": 0, "scores": []}
            
            difficulty_analysis[difficulty]["total"] += 1
            if "error" not in result and all(score >= 0.7 for score in result.get("scores", {}).values()):
                difficulty_analysis[difficulty]["passed"] += 1
            
            if "scores" in result:
                avg_score = statistics.mean(result["scores"].values())
                difficulty_analysis[difficulty]["scores"].append(avg_score)
        
        # Calculate statistics
        for difficulty, data in difficulty_analysis.items():
            data["pass_rate"] = data["passed"] / data["total"] if data["total"] > 0 else 0
            data["avg_score"] = statistics.mean(data["scores"]) if data["scores"] else 0
        
        return difficulty_analysis