"""
DSPy module for Data Analysis agent optimization.
Implements Chain of Thought reasoning for data analysis tasks.
"""

import dspy
from typing import Dict, Any, List, Optional, Union
import json


class DataAnalysisSignature(dspy.Signature):
    """Signature for data analysis tasks with chain of thought reasoning."""
    
    # Input fields
    data = dspy.InputField(desc="The data to analyze (JSON, CSV, or structured format)")
    analysis_type = dspy.InputField(desc="Type of analysis requested (descriptive, statistical, predictive, exploratory)")
    context = dspy.InputField(desc="Additional context about the data and analysis goals")
    
    # Output fields
    reasoning = dspy.OutputField(desc="Step-by-step reasoning for the analysis approach")
    insights = dspy.OutputField(desc="Key insights and findings from the data")
    recommendations = dspy.OutputField(desc="Actionable recommendations based on the analysis")


class DataPatternRecognitionSignature(dspy.Signature):
    """Signature for identifying patterns in data."""
    
    data_summary = dspy.InputField(desc="Summary statistics and data characteristics")
    analysis_context = dspy.InputField(desc="Context about what patterns to look for")
    
    patterns_identified = dspy.OutputField(desc="Patterns, trends, and anomalies found in the data")
    statistical_significance = dspy.OutputField(desc="Statistical significance and confidence levels")


class InsightGenerationSignature(dspy.Signature):
    """Signature for generating actionable insights from analysis results."""
    
    analysis_results = dspy.InputField(desc="Complete analysis results including statistics and patterns")
    business_context = dspy.InputField(desc="Business or domain context for the analysis")
    
    key_insights = dspy.OutputField(desc="Top 3-5 most important insights from the analysis")
    action_items = dspy.OutputField(desc="Specific actionable recommendations")
    next_steps = dspy.OutputField(desc="Suggested follow-up analyses or investigations")


class DSPyDataAnalysisModule(dspy.Module):
    """DSPy module for advanced data analysis with chain of thought reasoning."""
    
    def __init__(self):
        super().__init__()
        
        # Main analysis chain
        self.analyze_data = dspy.ChainOfThought(DataAnalysisSignature)
        
        # Specialized components
        self.pattern_recognition = dspy.ChainOfThought(DataPatternRecognitionSignature)
        self.insight_generation = dspy.ChainOfThought(InsightGenerationSignature)
        
        # Prediction component for more complex analysis
        self.statistical_reasoner = dspy.Predict("statistical_question -> statistical_answer")
        
    def forward(self, data: str, analysis_type: str = "descriptive", 
                context: str = "", business_context: str = "") -> dspy.Prediction:
        """
        Main forward method for data analysis.
        
        Args:
            data: The data to analyze (as string representation)
            analysis_type: Type of analysis (descriptive, statistical, predictive, exploratory)
            context: Additional context about the analysis
            business_context: Business context for generating insights
            
        Returns:
            dspy.Prediction with comprehensive analysis results
        """
        
        # Step 1: Initial analysis with chain of thought
        analysis_result = self.analyze_data(
            data=data,
            analysis_type=analysis_type,
            context=context or "General data analysis"
        )
        
        # Step 2: Pattern recognition
        pattern_result = self.pattern_recognition(
            data_summary=f"Analysis type: {analysis_type}. Reasoning: {analysis_result.reasoning}",
            analysis_context=context or "Look for trends, outliers, and statistical patterns"
        )
        
        # Step 3: Generate actionable insights
        insight_result = self.insight_generation(
            analysis_results=f"Insights: {analysis_result.insights}. Patterns: {pattern_result.patterns_identified}",
            business_context=business_context or "General business context"
        )
        
        # Combine all results
        combined_result = dspy.Prediction(
            reasoning=analysis_result.reasoning,
            insights=analysis_result.insights,
            recommendations=analysis_result.recommendations,
            patterns=pattern_result.patterns_identified,
            statistical_significance=pattern_result.statistical_significance,
            key_insights=insight_result.key_insights,
            action_items=insight_result.action_items,
            next_steps=insight_result.next_steps
        )
        
        return combined_result


class DSPyStatisticalAnalysisModule(dspy.Module):
    """Specialized DSPy module for statistical analysis tasks."""
    
    def __init__(self):
        super().__init__()
        
        # Statistical reasoning components
        self.hypothesis_tester = dspy.ChainOfThought(
            "data_characteristics, research_question -> hypothesis, statistical_test, interpretation"
        )
        
        self.correlation_analyzer = dspy.ChainOfThought(
            "correlation_matrix, variable_descriptions -> relationship_analysis, causation_warnings"
        )
        
        self.distribution_analyzer = dspy.ChainOfThought(
            "data_distribution, sample_size -> normality_assessment, recommended_tests"
        )
    
    def forward(self, statistical_data: Dict[str, Any], 
                research_question: str = "") -> dspy.Prediction:
        """Perform statistical analysis with DSPy optimization."""
        
        # Convert data to string format for DSPy
        data_str = json.dumps(statistical_data, default=str)
        
        # Analyze distributions
        distribution_result = self.distribution_analyzer(
            data_distribution=data_str,
            sample_size=f"Sample size information from: {data_str[:200]}"
        )
        
        # Test hypotheses if research question provided
        if research_question:
            hypothesis_result = self.hypothesis_tester(
                data_characteristics=data_str[:500],
                research_question=research_question
            )
        else:
            hypothesis_result = dspy.Prediction(
                hypothesis="No specific hypothesis to test",
                statistical_test="Descriptive analysis",
                interpretation="General statistical summary"
            )
        
        # Analyze correlations if applicable
        correlation_result = self.correlation_analyzer(
            correlation_matrix=data_str,
            variable_descriptions="Variables from the provided dataset"
        )
        
        return dspy.Prediction(
            distribution_analysis=distribution_result.normality_assessment,
            recommended_tests=distribution_result.recommended_tests,
            hypothesis=hypothesis_result.hypothesis,
            statistical_test=hypothesis_result.statistical_test,
            interpretation=hypothesis_result.interpretation,
            relationship_analysis=correlation_result.relationship_analysis,
            causation_warnings=correlation_result.causation_warnings
        )


class DSPyPredictiveAnalysisModule(dspy.Module):
    """Specialized DSPy module for predictive analysis tasks."""
    
    def __init__(self):
        super().__init__()
        
        # Predictive analysis components
        self.trend_analyzer = dspy.ChainOfThought(
            "time_series_data, historical_context -> trend_analysis, forecast_method, predictions"
        )
        
        self.feature_selector = dspy.ChainOfThought(
            "dataset_features, target_variable -> important_features, feature_engineering_suggestions"
        )
        
        self.model_recommender = dspy.ChainOfThought(
            "data_characteristics, prediction_goal -> recommended_models, validation_strategy"
        )
    
    def forward(self, data: str, prediction_goal: str = "general forecasting",
                time_context: str = "") -> dspy.Prediction:
        """Perform predictive analysis with DSPy optimization."""
        
        # Analyze trends
        trend_result = self.trend_analyzer(
            time_series_data=data,
            historical_context=time_context or "General time series analysis"
        )
        
        # Select important features
        feature_result = self.feature_selector(
            dataset_features=data[:300],
            target_variable=prediction_goal
        )
        
        # Recommend modeling approach
        model_result = self.model_recommender(
            data_characteristics=data[:200],
            prediction_goal=prediction_goal
        )
        
        return dspy.Prediction(
            trend_analysis=trend_result.trend_analysis,
            forecast_method=trend_result.forecast_method,
            predictions=trend_result.predictions,
            important_features=feature_result.important_features,
            feature_engineering=feature_result.feature_engineering_suggestions,
            recommended_models=model_result.recommended_models,
            validation_strategy=model_result.validation_strategy
        )


# Example training data for optimization
TRAINING_EXAMPLES = [
    dspy.Example(
        data='[{"sales": 100, "month": 1}, {"sales": 120, "month": 2}, {"sales": 150, "month": 3}]',
        analysis_type="predictive",
        context="Monthly sales data for trend analysis",
        reasoning="First, I need to examine the time series structure. The data shows monthly sales with an increasing trend. I should calculate the growth rate and project future values.",
        insights="Sales show consistent month-over-month growth of approximately 25%. This indicates strong business momentum.",
        recommendations="Continue monitoring this growth trend and prepare for scaling operations to meet increasing demand."
    ),
    
    dspy.Example(
        data='[{"price": 10, "demand": 100}, {"price": 15, "demand": 80}, {"price": 20, "demand": 60}]',
        analysis_type="statistical",
        context="Price-demand relationship analysis",
        reasoning="This appears to be price elasticity data. I should calculate the correlation between price and demand, then determine the elasticity coefficient.",
        insights="Strong negative correlation (-0.95) between price and demand, indicating high price sensitivity.",
        recommendations="Consider price optimization strategies. Small price decreases could significantly boost demand and potentially increase total revenue."
    ),
    
    dspy.Example(
        data='[{"revenue": 10000, "customers": 50}, {"revenue": 15000, "customers": 75}, {"revenue": 20000, "customers": 100}]',
        analysis_type="descriptive",
        context="Business performance metrics",
        reasoning="I need to analyze the relationship between customer count and revenue. First, calculate revenue per customer, then examine growth patterns.",
        insights="Consistent revenue per customer of $200. Strong linear relationship between customer acquisition and revenue growth.",
        recommendations="Focus on customer acquisition as it directly translates to proportional revenue growth. Current customer value is stable."
    ),
    
    dspy.Example(
        data='[{"score": 85, "hours": 10}, {"score": 92, "hours": 15}, {"score": 78, "hours": 8}, {"score": 95, "hours": 18}]',
        analysis_type="exploratory",
        context="Study time vs test score analysis",
        reasoning="Exploring the relationship between study hours and test scores. I should examine correlation, look for outliers, and assess if the relationship is linear.",
        insights="Moderate positive correlation (r=0.73) between study hours and scores. One potential outlier at 8 hours/78 score.",
        recommendations="Generally, more study time correlates with better scores, but efficiency matters. Investigate study methods for the outlier case."
    )
]


def get_training_examples() -> List[dspy.Example]:
    """Get training examples for DSPy optimization."""
    return TRAINING_EXAMPLES


def create_optimized_data_analysis_module(
    training_examples: Optional[List[dspy.Example]] = None,
    optimization_method: str = "bootstrap"
) -> DSPyDataAnalysisModule:
    """
    Create an optimized data analysis module using DSPy.
    
    Args:
        training_examples: Training examples for optimization
        optimization_method: Optimization method to use
        
    Returns:
        Optimized DSPyDataAnalysisModule
    """
    
    # Create the module
    module = DSPyDataAnalysisModule()
    
    # Use provided examples or defaults
    examples = training_examples or get_training_examples()
    
    # Configure optimization
    if optimization_method == "bootstrap":
        optimizer = dspy.BootstrapFewShot(
            metric=lambda example, pred, trace=None: (
                # Custom metric for data analysis quality
                len(pred.reasoning.split('.')) >= 3 and  # At least 3 reasoning steps
                len(pred.insights) > 50 and              # Substantial insights
                len(pred.recommendations) > 30           # Actionable recommendations
            ),
            max_bootstrapped_demos=8,
            max_labeled_demos=4
        )
    elif optimization_method == "mipro":
        optimizer = dspy.MIPRO(
            metric=lambda example, pred, trace=None: (
                pred.reasoning and pred.insights and pred.recommendations
            ),
            num_threads=2,
            init_temperature=0.5
        )
    else:
        # Default to basic prediction
        return module
    
    # Optimize the module
    try:
        optimized_module = optimizer.compile(
            module,
            trainset=examples,
            valset=examples[-2:]  # Use last 2 as validation
        )
        return optimized_module
    except Exception as e:
        print(f"Optimization failed: {e}")
        return module