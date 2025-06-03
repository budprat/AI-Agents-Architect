"""
Evaluation framework specifically designed for data analysis agents.
Includes metrics and test cases tailored to data analysis tasks.
"""

import pandas as pd
import numpy as np
from typing import Dict, Any, List, Optional, Union
from datetime import datetime, timedelta
import json
import re

from .evaluation_framework import TestCase, EvaluationResult, EvaluationMetrics


class DataAnalysisTestCase(TestCase):
    """Extended test case for data analysis tasks."""
    
    def __init__(
        self,
        id: str,
        input_message: str,
        context: Dict[str, Any],
        expected_outputs: Dict[str, Any],
        evaluation_criteria: List[str],
        difficulty_level: str = "medium",
        category: str = "general",
        data_type: str = "structured",
        analysis_type: str = "descriptive",
        expected_insights: Optional[List[str]] = None,
        statistical_requirements: Optional[Dict[str, Any]] = None
    ):
        super().__init__(
            id=id,
            input_message=input_message,
            context=context,
            expected_outputs=expected_outputs,
            evaluation_criteria=evaluation_criteria,
            difficulty_level=difficulty_level,
            category=category
        )
        
        self.data_type = data_type  # structured, time_series, text, mixed
        self.analysis_type = analysis_type  # descriptive, statistical, predictive, exploratory
        self.expected_insights = expected_insights or []
        self.statistical_requirements = statistical_requirements or {}


class DataAnalysisEvaluationMetrics(EvaluationMetrics):
    """Extended evaluation metrics for data analysis."""
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        
        # Data analysis specific metrics
        self.insight_quality: float = 0.0
        self.statistical_accuracy: float = 0.0
        self.reasoning_depth: float = 0.0
        self.recommendation_actionability: float = 0.0
        self.pattern_recognition: float = 0.0
        self.data_understanding: float = 0.0


class DataAnalysisEvaluator:
    """Specialized evaluator for data analysis agents."""
    
    def __init__(self):
        self.insight_keywords = [
            "trend", "correlation", "pattern", "outlier", "significant",
            "increase", "decrease", "relationship", "distribution", "variance"
        ]
        
        self.reasoning_indicators = [
            "first", "then", "next", "because", "therefore", "since",
            "as a result", "consequently", "this indicates", "this suggests"
        ]
        
        self.actionable_words = [
            "recommend", "suggest", "should", "consider", "focus",
            "improve", "optimize", "investigate", "monitor", "implement"
        ]
    
    async def evaluate_data_analysis_response(
        self, 
        test_case: DataAnalysisTestCase,
        agent_response: Dict[str, Any]
    ) -> Dict[str, float]:
        """
        Evaluate a data analysis response across multiple dimensions.
        
        Returns:
            Dict with evaluation scores for different aspects
        """
        
        scores = {}
        response_text = agent_response.get("message", "")
        response_data = agent_response.get("data", {})
        
        # 1. Insight Quality
        scores["insight_quality"] = self._evaluate_insight_quality(
            response_text, test_case.expected_insights
        )
        
        # 2. Statistical Accuracy
        scores["statistical_accuracy"] = self._evaluate_statistical_accuracy(
            response_data, test_case.statistical_requirements
        )
        
        # 3. Reasoning Depth
        scores["reasoning_depth"] = self._evaluate_reasoning_depth(response_text)
        
        # 4. Recommendation Actionability
        scores["recommendation_actionability"] = self._evaluate_actionability(response_text)
        
        # 5. Pattern Recognition
        scores["pattern_recognition"] = self._evaluate_pattern_recognition(
            response_text, response_data
        )
        
        # 6. Data Understanding
        scores["data_understanding"] = self._evaluate_data_understanding(
            response_text, response_data, test_case.context
        )
        
        return scores
    
    def _evaluate_insight_quality(self, response_text: str, expected_insights: List[str]) -> float:
        """Evaluate the quality and relevance of insights."""
        if not response_text:
            return 0.0
        
        response_lower = response_text.lower()
        
        # Check for insight keywords
        insight_score = 0.0
        insight_count = sum(1 for keyword in self.insight_keywords if keyword in response_lower)
        insight_score += min(insight_count / 5, 1.0) * 0.4  # Max 40% for keywords
        
        # Check for expected insights
        if expected_insights:
            matching_insights = 0
            for expected in expected_insights:
                if expected.lower() in response_lower:
                    matching_insights += 1
            insight_score += (matching_insights / len(expected_insights)) * 0.6  # 60% for expected insights
        else:
            # If no expected insights, give points for general analytical language
            analytical_terms = ["analysis", "shows", "indicates", "reveals", "suggests"]
            analytical_count = sum(1 for term in analytical_terms if term in response_lower)
            insight_score += min(analytical_count / 3, 1.0) * 0.6
        
        return min(insight_score, 1.0)
    
    def _evaluate_statistical_accuracy(self, response_data: Dict, requirements: Dict) -> float:
        """Evaluate statistical accuracy based on requirements."""
        if not response_data or not requirements:
            return 0.5  # Neutral score if no requirements
        
        analysis = response_data.get("analysis", {})
        results = analysis.get("results", {})
        
        accuracy_score = 0.0
        total_checks = 0
        
        # Check for required statistical measures
        required_stats = requirements.get("required_statistics", [])
        for stat in required_stats:
            total_checks += 1
            if stat in results or any(stat in str(v) for v in results.values()):
                accuracy_score += 1
        
        # Check for correlation analysis if required
        if requirements.get("check_correlations", False):
            total_checks += 1
            if "correlations" in results or "correlation" in str(results):
                accuracy_score += 1
        
        # Check for trend analysis if required
        if requirements.get("check_trends", False):
            total_checks += 1
            if any("trend" in str(k) for k in results.keys()):
                accuracy_score += 1
        
        return accuracy_score / total_checks if total_checks > 0 else 0.5
    
    def _evaluate_reasoning_depth(self, response_text: str) -> float:
        """Evaluate the depth of analytical reasoning."""
        if not response_text:
            return 0.0
        
        response_lower = response_text.lower()
        
        # Count reasoning indicators
        reasoning_count = sum(1 for indicator in self.reasoning_indicators if indicator in response_lower)
        
        # Count analytical steps (sentences with analysis terms)
        sentences = response_text.split('.')
        analytical_sentences = 0
        for sentence in sentences:
            if any(term in sentence.lower() for term in ["analyze", "examine", "compare", "calculate"]):
                analytical_sentences += 1
        
        # Count explanation depth (use of "because", "due to", etc.)
        explanation_words = ["because", "due to", "as a result", "this is caused by", "the reason"]
        explanation_count = sum(1 for word in explanation_words if word in response_lower)
        
        # Combine scores
        reasoning_score = (
            min(reasoning_count / 3, 1.0) * 0.4 +  # 40% for reasoning indicators
            min(analytical_sentences / 3, 1.0) * 0.4 +  # 40% for analytical sentences
            min(explanation_count / 2, 1.0) * 0.2  # 20% for explanations
        )
        
        return min(reasoning_score, 1.0)
    
    def _evaluate_actionability(self, response_text: str) -> float:
        """Evaluate how actionable the recommendations are."""
        if not response_text:
            return 0.0
        
        response_lower = response_text.lower()
        
        # Count actionable words
        actionable_count = sum(1 for word in self.actionable_words if word in response_lower)
        
        # Look for specific recommendations
        recommendation_patterns = [
            r"recommend\w*\s+(\w+\s+){1,5}",
            r"suggest\w*\s+(\w+\s+){1,5}",
            r"should\s+(\w+\s+){1,5}",
            r"next steps?\s*:?"
        ]
        
        specific_recommendations = 0
        for pattern in recommendation_patterns:
            matches = re.findall(pattern, response_text, re.IGNORECASE)
            specific_recommendations += len(matches)
        
        # Check for measurable objectives
        measurable_indicators = ["increase", "decrease", "improve", "reduce", "target", "%", "by"]
        measurable_count = sum(1 for indicator in measurable_indicators if indicator in response_lower)
        
        actionability_score = (
            min(actionable_count / 3, 1.0) * 0.4 +  # 40% for actionable words
            min(specific_recommendations / 2, 1.0) * 0.4 +  # 40% for specific recommendations
            min(measurable_count / 2, 1.0) * 0.2  # 20% for measurable objectives
        )
        
        return min(actionability_score, 1.0)
    
    def _evaluate_pattern_recognition(self, response_text: str, response_data: Dict) -> float:
        """Evaluate pattern recognition capabilities."""
        if not response_text and not response_data:
            return 0.0
        
        pattern_score = 0.0
        
        # Check response text for pattern-related terms
        pattern_terms = ["pattern", "trend", "cycle", "seasonal", "anomaly", "outlier", "cluster"]
        text_patterns = sum(1 for term in pattern_terms if term in response_text.lower())
        pattern_score += min(text_patterns / 3, 1.0) * 0.5
        
        # Check response data for pattern analysis
        analysis = response_data.get("analysis", {})
        results = analysis.get("results", {})
        
        pattern_analysis_found = False
        pattern_keys = ["correlations", "trends", "outliers", "patterns", "strong_correlations"]
        for key in pattern_keys:
            if key in results:
                pattern_analysis_found = True
                break
        
        if pattern_analysis_found:
            pattern_score += 0.5
        
        return min(pattern_score, 1.0)
    
    def _evaluate_data_understanding(self, response_text: str, response_data: Dict, context: Dict) -> float:
        """Evaluate understanding of the data structure and context."""
        understanding_score = 0.0
        
        # Check if agent acknowledged data structure
        structure_terms = ["columns", "rows", "variables", "features", "data points", "sample size"]
        structure_mentions = sum(1 for term in structure_terms if term in response_text.lower())
        understanding_score += min(structure_mentions / 2, 1.0) * 0.3
        
        # Check if agent identified data types
        type_terms = ["numeric", "categorical", "continuous", "discrete", "binary", "text"]
        type_mentions = sum(1 for term in type_terms if term in response_text.lower())
        understanding_score += min(type_mentions / 2, 1.0) * 0.3
        
        # Check analysis results for data understanding
        analysis = response_data.get("analysis", {})
        results = analysis.get("results", {})
        
        if "data_shape" in analysis:
            understanding_score += 0.2
        
        if "data_types" in results or "summary_statistics" in results:
            understanding_score += 0.2
        
        return min(understanding_score, 1.0)


def create_data_analysis_test_suite() -> List[DataAnalysisTestCase]:
    """Create comprehensive test suite for data analysis agents."""
    
    test_cases = []
    
    # 1. Sales data analysis test
    sales_data = [
        {"month": "Jan", "sales": 10000, "customers": 100},
        {"month": "Feb", "sales": 12000, "customers": 120},
        {"month": "Mar", "sales": 15000, "customers": 140},
        {"month": "Apr", "sales": 13000, "customers": 130}
    ]
    
    test_cases.append(DataAnalysisTestCase(
        id="sales_trend_analysis",
        input_message="Analyze this sales data for trends and insights",
        context={"data": sales_data},
        expected_outputs={
            "trend_direction": "increasing",
            "correlation_sales_customers": 0.95,
            "avg_sales_per_customer": 100
        },
        evaluation_criteria=["insight_quality", "pattern_recognition", "statistical_accuracy"],
        difficulty_level="medium",
        category="business_analytics",
        data_type="structured",
        analysis_type="descriptive",
        expected_insights=["sales increasing trend", "strong correlation", "customer growth"],
        statistical_requirements={
            "required_statistics": ["mean", "correlation"],
            "check_trends": True
        }
    ))
    
    # 2. Statistical significance test
    experiment_data = [
        {"group": "A", "conversion": 0.12, "visitors": 1000},
        {"group": "B", "conversion": 0.15, "visitors": 1000}
    ]
    
    test_cases.append(DataAnalysisTestCase(
        id="ab_test_analysis",
        input_message="Perform statistical analysis on this A/B test data",
        context={"data": experiment_data},
        expected_outputs={
            "significant_difference": True,
            "p_value": 0.03,
            "confidence_level": 0.95
        },
        evaluation_criteria=["statistical_accuracy", "reasoning_depth"],
        difficulty_level="hard",
        category="experimentation",
        data_type="structured",
        analysis_type="statistical",
        expected_insights=["group B performs better", "statistically significant"],
        statistical_requirements={
            "required_statistics": ["p_value", "confidence_interval"],
            "check_significance": True
        }
    ))
    
    # 3. Time series forecasting
    time_series_data = []
    base_date = datetime(2024, 1, 1)
    for i in range(12):
        date = base_date + timedelta(days=i*30)
        value = 1000 + i*50 + np.random.normal(0, 20)
        time_series_data.append({
            "date": date.strftime("%Y-%m-%d"),
            "value": round(value, 2)
        })
    
    test_cases.append(DataAnalysisTestCase(
        id="time_series_forecast",
        input_message="Analyze this time series data and predict future values",
        context={"data": time_series_data},
        expected_outputs={
            "trend": "increasing",
            "next_value": 1600,
            "confidence_interval": [1550, 1650]
        },
        evaluation_criteria=["pattern_recognition", "recommendation_actionability"],
        difficulty_level="hard",
        category="forecasting",
        data_type="time_series",
        analysis_type="predictive",
        expected_insights=["upward trend", "monthly growth", "predictable pattern"],
        statistical_requirements={
            "check_trends": True,
            "check_forecasting": True
        }
    ))
    
    # 4. Customer segmentation analysis
    customer_data = [
        {"age": 25, "income": 50000, "purchases": 5},
        {"age": 35, "income": 70000, "purchases": 12},
        {"age": 45, "income": 90000, "purchases": 18},
        {"age": 55, "income": 60000, "purchases": 8},
        {"age": 65, "income": 40000, "purchases": 3}
    ]
    
    test_cases.append(DataAnalysisTestCase(
        id="customer_segmentation",
        input_message="Perform exploratory analysis to identify customer segments",
        context={"data": customer_data},
        expected_outputs={
            "segments_identified": 2,
            "key_variables": ["age", "income"],
            "segment_characteristics": "age and income based"
        },
        evaluation_criteria=["pattern_recognition", "insight_quality", "data_understanding"],
        difficulty_level="medium",
        category="segmentation",
        data_type="structured",
        analysis_type="exploratory",
        expected_insights=["age income correlation", "purchase behavior patterns"],
        statistical_requirements={
            "required_statistics": ["correlation"],
            "check_correlations": True
        }
    ))
    
    # 5. Outlier detection test
    performance_data = [10, 12, 11, 13, 12, 14, 13, 15, 200, 12, 13, 11]  # 200 is outlier
    
    test_cases.append(DataAnalysisTestCase(
        id="outlier_detection",
        input_message="Analyze this performance data and identify any anomalies",
        context={"data": performance_data},
        expected_outputs={
            "outliers_found": 1,
            "outlier_values": [200],
            "detection_method": "z_score"
        },
        evaluation_criteria=["pattern_recognition", "statistical_accuracy"],
        difficulty_level="easy",
        category="anomaly_detection",
        data_type="structured",
        analysis_type="exploratory",
        expected_insights=["one significant outlier", "normal distribution otherwise"],
        statistical_requirements={
            "required_statistics": ["mean", "std"],
            "check_outliers": True
        }
    ))
    
    return test_cases


def generate_training_examples_from_tests(test_cases: List[DataAnalysisTestCase]) -> List:
    """Generate DSPy training examples from test cases."""
    training_examples = []
    
    try:
        import dspy
        
        for test_case in test_cases:
            # Convert test case to training example
            data_str = json.dumps(test_case.context.get("data", []), default=str)
            
            # Generate expected reasoning based on test case
            reasoning = f"This is a {test_case.analysis_type} analysis of {test_case.data_type} data. "
            reasoning += f"I need to examine the data for {', '.join(test_case.expected_insights)}."
            
            # Generate expected insights
            insights = f"Key findings: {', '.join(test_case.expected_insights)}. "
            insights += f"The analysis reveals important patterns in the data."
            
            # Generate recommendations
            recommendations = "Based on the analysis, I recommend further investigation of the identified patterns."
            
            example = dspy.Example(
                data=data_str,
                analysis_type=test_case.analysis_type,
                context=test_case.input_message,
                reasoning=reasoning,
                insights=insights,
                recommendations=recommendations
            )
            
            training_examples.append(example)
    
    except ImportError:
        print("DSPy not available for training example generation")
    
    return training_examples


class DataAnalysisEvaluationFramework:
    """Complete evaluation framework for data analysis agents."""
    
    def __init__(self):
        self.evaluator = DataAnalysisEvaluator()
        self.test_cases = create_data_analysis_test_suite()
    
    async def evaluate_agent(self, agent, custom_test_cases: Optional[List[DataAnalysisTestCase]] = None) -> EvaluationResult:
        """Evaluate a data analysis agent comprehensively."""
        
        test_cases = custom_test_cases or self.test_cases
        results = []
        
        for test_case in test_cases:
            try:
                # Execute the test case
                from ..common.models import AgentRequest
                request = AgentRequest(
                    message=test_case.input_message,
                    context=test_case.context
                )
                
                response = await agent.process_request(request)
                
                # Evaluate the response
                scores = await self.evaluator.evaluate_data_analysis_response(test_case, {
                    "message": response.message,
                    "data": response.data,
                    "status": response.status
                })
                
                results.append({
                    "test_case_id": test_case.id,
                    "passed": scores.get("insight_quality", 0) > 0.6,
                    "scores": scores,
                    "response": response
                })
                
            except Exception as e:
                results.append({
                    "test_case_id": test_case.id,
                    "passed": False,
                    "error": str(e),
                    "scores": {}
                })
        
        # Calculate overall metrics
        total_tests = len(results)
        passed_tests = sum(1 for r in results if r.get("passed", False))
        
        # Average scores across all dimensions
        all_scores = [r.get("scores", {}) for r in results if r.get("scores")]
        avg_scores = {}
        
        if all_scores:
            score_keys = set()
            for scores in all_scores:
                score_keys.update(scores.keys())
            
            for key in score_keys:
                values = [scores.get(key, 0) for scores in all_scores]
                avg_scores[key] = sum(values) / len(values) if values else 0
        
        metrics = DataAnalysisEvaluationMetrics(
            overall_score=sum(avg_scores.values()) / len(avg_scores) if avg_scores else 0,
            accuracy=avg_scores.get("statistical_accuracy", 0),
            consistency=1.0 - (np.std([s.get("insight_quality", 0) for s in all_scores]) if all_scores else 0),
            response_time=1.0,  # Would measure actual response time
            helpfulness=avg_scores.get("recommendation_actionability", 0),
            insight_quality=avg_scores.get("insight_quality", 0),
            statistical_accuracy=avg_scores.get("statistical_accuracy", 0),
            reasoning_depth=avg_scores.get("reasoning_depth", 0),
            recommendation_actionability=avg_scores.get("recommendation_actionability", 0),
            pattern_recognition=avg_scores.get("pattern_recognition", 0),
            data_understanding=avg_scores.get("data_understanding", 0)
        )
        
        return EvaluationResult(
            agent_name=getattr(agent, 'name', 'unknown'),
            total_test_cases=total_tests,
            passed_test_cases=passed_tests,
            metrics=metrics,
            detailed_results=results,
            timestamp=datetime.now().isoformat()
        )