"""
DSPy optimization framework for ADK agents.
Provides prompt optimization capabilities using DSPy's techniques.
"""

from typing import Dict, Any, List, Optional, Callable, Union, Type
from abc import ABC, abstractmethod
import dspy
from dspy import Module, ChainOfThought, Signature, InputField, OutputField
from dspy.teleprompt import BootstrapFewShot, MIPRO, BayesianSignatureOptimizer
from dspy.evaluate import Evaluate
import json
import logging
from datetime import datetime
from dataclasses import dataclass
from pydantic import BaseModel

logger = logging.getLogger(__name__)


@dataclass
class OptimizationResult:
    """Results from DSPy optimization process."""
    optimized_module: dspy.Module
    performance_metrics: Dict[str, float]
    training_time: float
    validation_score: float
    optimized_prompts: Dict[str, str]
    metadata: Dict[str, Any]


class DSPySignature(dspy.Signature, ABC):
    """Base signature class for ADK agents."""
    pass


class CalculatorSignature(DSPySignature):
    """Signature for calculator agent operations."""
    problem = dspy.InputField(desc="Mathematical problem or expression to solve")
    context = dspy.InputField(desc="Previous calculations and relevant context")
    calculation = dspy.OutputField(desc="Step-by-step calculation process")
    result = dspy.OutputField(desc="Final numerical result")
    explanation = dspy.OutputField(desc="Clear explanation of the solution")


class WeatherSignature(DSPySignature):
    """Signature for weather agent operations."""
    query = dspy.InputField(desc="Weather information request")
    location_context = dspy.InputField(desc="Location history and user preferences")
    weather_data = dspy.OutputField(desc="Current weather information")
    forecast = dspy.OutputField(desc="Weather forecast if requested")
    advice = dspy.OutputField(desc="Weather-related advice and recommendations")


class TranslationSignature(DSPySignature):
    """Signature for translation agent operations."""
    text = dspy.InputField(desc="Text to translate")
    source_language = dspy.InputField(desc="Source language (detected or specified)")
    target_language = dspy.InputField(desc="Target language for translation")
    translation = dspy.OutputField(desc="Accurate translation of the text")
    cultural_notes = dspy.OutputField(desc="Cultural context and nuances")
    pronunciation = dspy.OutputField(desc="Pronunciation guide if helpful")


class DSPyAgentModule(dspy.Module, ABC):
    """Base DSPy module for ADK agents."""
    
    def __init__(self, signature_class: Type[DSPySignature]):
        super().__init__()
        self.signature_class = signature_class
        self.chain_of_thought = ChainOfThought(signature_class)
        self.optimization_history = []
    
    @abstractmethod
    def forward(self, **kwargs) -> dspy.Prediction:
        """Forward pass through the module."""
        pass
    
    def get_optimization_config(self) -> Dict[str, Any]:
        """Get optimization configuration for this module."""
        return {
            "metric": self.get_evaluation_metric(),
            "num_threads": 4,
            "max_bootstrapped_demos": 8,
            "max_labeled_demos": 16,
            "teacher_settings": {"temperature": 0.1}
        }
    
    @abstractmethod
    def get_evaluation_metric(self) -> Callable:
        """Get the evaluation metric for this module."""
        pass


class CalculatorModule(DSPyAgentModule):
    """DSPy module for calculator agent."""
    
    def __init__(self):
        super().__init__(CalculatorSignature)
    
    def forward(self, problem: str, context: str = "") -> dspy.Prediction:
        """Process mathematical problems with chain of thought."""
        return self.chain_of_thought(
            problem=problem,
            context=context
        )
    
    def get_evaluation_metric(self) -> Callable:
        """Evaluation metric for calculator accuracy."""
        def calculate_accuracy(example, pred, trace=None):
            try:
                # Extract numerical result from prediction
                predicted_result = self._extract_number(pred.result)
                expected_result = self._extract_number(example.expected_result)
                
                # Check if results match within tolerance
                tolerance = abs(expected_result) * 0.01 if expected_result != 0 else 0.01
                return abs(predicted_result - expected_result) <= tolerance
            except:
                return False
        
        return calculate_accuracy
    
    def _extract_number(self, text: str) -> float:
        """Extract numerical result from text."""
        import re
        numbers = re.findall(r'-?\d+\.?\d*', str(text))
        return float(numbers[-1]) if numbers else 0.0


class WeatherModule(DSPyAgentModule):
    """DSPy module for weather agent."""
    
    def __init__(self):
        super().__init__(WeatherSignature)
    
    def forward(self, query: str, location_context: str = "") -> dspy.Prediction:
        """Process weather queries with context awareness."""
        return self.chain_of_thought(
            query=query,
            location_context=location_context
        )
    
    def get_evaluation_metric(self) -> Callable:
        """Evaluation metric for weather information quality."""
        def weather_quality_score(example, pred, trace=None):
            score = 0.0
            
            # Check if location is correctly identified
            if hasattr(example, 'expected_location'):
                if example.expected_location.lower() in pred.weather_data.lower():
                    score += 0.3
            
            # Check if weather data contains key information
            weather_keywords = ['temperature', 'humidity', 'wind', 'condition']
            for keyword in weather_keywords:
                if keyword in pred.weather_data.lower():
                    score += 0.1
            
            # Check if advice is provided when appropriate
            if hasattr(example, 'should_have_advice') and example.should_have_advice:
                if len(pred.advice.strip()) > 10:
                    score += 0.3
            
            return score >= 0.7
        
        return weather_quality_score


class TranslationModule(DSPyAgentModule):
    """DSPy module for translation agent."""
    
    def __init__(self):
        super().__init__(TranslationSignature)
    
    def forward(self, text: str, source_language: str, target_language: str) -> dspy.Prediction:
        """Process translation requests with cultural awareness."""
        return self.chain_of_thought(
            text=text,
            source_language=source_language,
            target_language=target_language
        )
    
    def get_evaluation_metric(self) -> Callable:
        """Evaluation metric for translation quality."""
        def translation_quality_score(example, pred, trace=None):
            score = 0.0
            
            # Check if translation is provided
            if len(pred.translation.strip()) > 0:
                score += 0.4
            
            # Check if cultural notes are relevant
            if len(pred.cultural_notes.strip()) > 10:
                score += 0.3
            
            # Check if pronunciation is provided for non-Latin scripts
            if hasattr(example, 'needs_pronunciation') and example.needs_pronunciation:
                if len(pred.pronunciation.strip()) > 0:
                    score += 0.3
            
            return score >= 0.6
        
        return translation_quality_score


class DSPyOptimizer:
    """Main optimizer class for DSPy modules in ADK agents."""
    
    def __init__(self, lm_model: str = "gpt-3.5-turbo"):
        """Initialize the optimizer with a language model."""
        self.lm = dspy.OpenAI(model=lm_model, max_tokens=1000, temperature=0.1)
        dspy.settings.configure(lm=self.lm)
        
    def optimize_module(
        self,
        module: DSPyAgentModule,
        train_examples: List[dspy.Example],
        val_examples: List[dspy.Example],
        optimization_method: str = "bootstrap"
    ) -> OptimizationResult:
        """
        Optimize a DSPy module using training examples.
        
        Args:
            module: The DSPy module to optimize
            train_examples: Training examples for optimization
            val_examples: Validation examples for evaluation
            optimization_method: Method to use ("bootstrap", "mipro", "bayesian")
        
        Returns:
            OptimizationResult with optimized module and metrics
        """
        start_time = datetime.now()
        
        try:
            # Get optimization configuration
            config = module.get_optimization_config()
            metric = config["metric"]
            
            # Choose optimization method
            if optimization_method == "bootstrap":
                optimizer = BootstrapFewShot(
                    metric=metric,
                    max_bootstrapped_demos=config["max_bootstrapped_demos"],
                    max_labeled_demos=config["max_labeled_demos"],
                    teacher_settings=config["teacher_settings"]
                )
            elif optimization_method == "mipro":
                optimizer = MIPRO(
                    metric=metric,
                    num_threads=config["num_threads"],
                    init_temperature=0.5
                )
            elif optimization_method == "bayesian":
                optimizer = BayesianSignatureOptimizer(
                    metric=metric,
                    views=["accuracy", "efficiency"]
                )
            else:
                raise ValueError(f"Unknown optimization method: {optimization_method}")
            
            # Compile the module
            logger.info(f"Optimizing module with {len(train_examples)} training examples...")
            optimized_module = optimizer.compile(module, trainset=train_examples)
            
            # Evaluate on validation set
            evaluator = Evaluate(
                devset=val_examples,
                metric=metric,
                num_threads=config["num_threads"]
            )
            validation_score = evaluator(optimized_module)
            
            # Extract performance metrics
            performance_metrics = self._calculate_performance_metrics(
                optimized_module, val_examples, metric
            )
            
            # Extract optimized prompts
            optimized_prompts = self._extract_prompts(optimized_module)
            
            optimization_time = (datetime.now() - start_time).total_seconds()
            
            result = OptimizationResult(
                optimized_module=optimized_module,
                performance_metrics=performance_metrics,
                training_time=optimization_time,
                validation_score=validation_score,
                optimized_prompts=optimized_prompts,
                metadata={
                    "optimization_method": optimization_method,
                    "train_size": len(train_examples),
                    "val_size": len(val_examples),
                    "timestamp": datetime.now().isoformat()
                }
            )
            
            logger.info(f"Optimization completed in {optimization_time:.2f}s with score {validation_score:.3f}")
            return result
            
        except Exception as e:
            logger.error(f"Optimization failed: {str(e)}")
            raise
    
    def _calculate_performance_metrics(
        self,
        module: DSPyAgentModule,
        examples: List[dspy.Example],
        metric: Callable
    ) -> Dict[str, float]:
        """Calculate detailed performance metrics."""
        correct = 0
        total = len(examples)
        
        for example in examples:
            try:
                pred = module(**example.inputs())
                if metric(example, pred):
                    correct += 1
            except:
                pass
        
        accuracy = correct / total if total > 0 else 0.0
        
        return {
            "accuracy": accuracy,
            "correct": correct,
            "total": total,
            "error_rate": 1.0 - accuracy
        }
    
    def _extract_prompts(self, module: DSPyAgentModule) -> Dict[str, str]:
        """Extract optimized prompts from the module."""
        prompts = {}
        
        try:
            # Extract prompts from chain of thought
            if hasattr(module, 'chain_of_thought'):
                cot = module.chain_of_thought
                if hasattr(cot, 'signature'):
                    prompts['signature'] = str(cot.signature)
                if hasattr(cot, 'extended_signature'):
                    prompts['extended_signature'] = str(cot.extended_signature)
        except:
            pass
        
        return prompts
    
    def create_training_examples_from_logs(
        self,
        agent_logs: List[Dict[str, Any]],
        module_type: str
    ) -> List[dspy.Example]:
        """
        Create training examples from agent interaction logs.
        
        Args:
            agent_logs: List of agent interaction logs
            module_type: Type of module ("calculator", "weather", "translation")
        
        Returns:
            List of DSPy examples for training
        """
        examples = []
        
        for log in agent_logs:
            try:
                if module_type == "calculator":
                    example = self._create_calculator_example(log)
                elif module_type == "weather":
                    example = self._create_weather_example(log)
                elif module_type == "translation":
                    example = self._create_translation_example(log)
                else:
                    continue
                
                if example:
                    examples.append(example)
            except Exception as e:
                logger.warning(f"Failed to create example from log: {str(e)}")
        
        return examples
    
    def _create_calculator_example(self, log: Dict[str, Any]) -> Optional[dspy.Example]:
        """Create calculator training example from log."""
        if "calculation" in log.get("message", "").lower():
            return dspy.Example(
                problem=log["message"],
                context=log.get("context", ""),
                expected_result=str(log.get("result", "")),
                calculation=log.get("explanation", ""),
                explanation=log.get("explanation", "")
            ).with_inputs("problem", "context")
        return None
    
    def _create_weather_example(self, log: Dict[str, Any]) -> Optional[dspy.Example]:
        """Create weather training example from log."""
        if "weather" in log.get("message", "").lower():
            return dspy.Example(
                query=log["message"],
                location_context=log.get("context", ""),
                weather_data=log.get("response", ""),
                expected_location=log.get("location", ""),
                should_have_advice=True
            ).with_inputs("query", "location_context")
        return None
    
    def _create_translation_example(self, log: Dict[str, Any]) -> Optional[dspy.Example]:
        """Create translation training example from log."""
        if "translate" in log.get("message", "").lower():
            return dspy.Example(
                text=log.get("original_text", ""),
                source_language=log.get("source_lang", "en"),
                target_language=log.get("target_lang", "es"),
                translation=log.get("translation", ""),
                needs_pronunciation=log.get("target_lang") in ["ja", "zh", "ar", "hi"]
            ).with_inputs("text", "source_language", "target_language")
        return None


# Export main classes
__all__ = [
    "DSPyOptimizer",
    "DSPyAgentModule",
    "CalculatorModule",
    "WeatherModule",
    "TranslationModule",
    "OptimizationResult",
    "CalculatorSignature",
    "WeatherSignature",
    "TranslationSignature"
]