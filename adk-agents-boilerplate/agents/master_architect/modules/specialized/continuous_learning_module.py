"""Continuous Learning Module for self-improving agents."""

import logging
from typing import Dict, Any, List, Optional, Tuple
import json
import statistics
from datetime import datetime
from collections import defaultdict, deque
from agents.master_architect.modules.base_module import BaseModule

logger = logging.getLogger(__name__)


class ContinuousLearningModule(BaseModule):
    """Enable agents to learn from interactions and improve over time."""
    
    def __init__(self):
        super().__init__()
        self.name = "continuous_learning"
        self.description = "Self-improvement through feedback loops, performance tracking, and strategy evolution"
        self.dependencies = ["scikit-learn>=1.3.0", "numpy>=1.24.0"]
        self.imports = ["logging", "json", "statistics", "collections", "datetime", "typing", "pickle"]
    
    def generate_code(self, config: Dict[str, Any]) -> str:
        """Generate continuous learning code."""
        enable_feedback_loops = config.get('enable_feedback_loops', True)
        enable_performance_tracking = config.get('enable_performance_tracking', True)
        enable_strategy_evolution = config.get('enable_strategy_evolution', True)
        enable_ab_testing = config.get('enable_ab_testing', True)
        enable_meta_learning = config.get('enable_meta_learning', True)
        learning_rate = config.get('learning_rate', 0.1)
        memory_size = config.get('memory_size', 1000)
        
        return f'''
    # Continuous Learning Module
    
    def _initialize_continuous_learning(self):
        """Initialize continuous learning components."""
        self.enable_feedback_loops = {enable_feedback_loops}
        self.enable_performance_tracking = {enable_performance_tracking}
        self.enable_strategy_evolution = {enable_strategy_evolution}
        self.enable_ab_testing = {enable_ab_testing}
        self.enable_meta_learning = {enable_meta_learning}
        self.learning_rate = {learning_rate}
        self.memory_size = {memory_size}
        
        # Learning components
        self.interaction_memory = deque(maxlen=self.memory_size)
        self.performance_metrics = self._initialize_performance_metrics()
        self.strategy_pool = self._initialize_strategy_pool()
        self.ab_test_results = defaultdict(lambda: {{"A": {{}}, "B": {{}}}})
        self.meta_patterns = self._initialize_meta_patterns()
        
        # Feedback mechanisms
        self.feedback_weights = defaultdict(float)
        self.success_patterns = defaultdict(int)
        self.failure_patterns = defaultdict(int)
        
        logger.info(f"Continuous learning initialized with learning rate: {{self.learning_rate}}")
    
    def _initialize_performance_metrics(self) -> Dict[str, Any]:
        """Initialize performance tracking metrics."""
        return {{
            "response_quality": {{"scores": deque(maxlen=100), "trend": 0.0}},
            "user_satisfaction": {{"scores": deque(maxlen=100), "trend": 0.0}},
            "task_completion": {{"rate": 0.0, "total": 0, "successful": 0}},
            "error_rate": {{"rate": 0.0, "total": 0, "errors": 0}},
            "efficiency": {{"avg_time": 0.0, "times": deque(maxlen=100)}},
            "learning_curve": {{"improvement_rate": 0.0, "checkpoints": []}}
        }}
    
    def _initialize_strategy_pool(self) -> Dict[str, Dict[str, Any]]:
        """Initialize pool of response strategies."""
        return {{
            "direct_answer": {{
                "description": "Provide direct, concise answers",
                "performance": 0.5,
                "usage_count": 0,
                "success_rate": 0.5,
                "contexts": ["factual", "technical", "quick_query"]
            }},
            "exploratory": {{
                "description": "Ask clarifying questions before answering",
                "performance": 0.5,
                "usage_count": 0,
                "success_rate": 0.5,
                "contexts": ["ambiguous", "complex", "multi_faceted"]
            }},
            "educational": {{
                "description": "Provide detailed explanations with examples",
                "performance": 0.5,
                "usage_count": 0,
                "success_rate": 0.5,
                "contexts": ["learning", "tutorial", "explanation"]
            }},
            "creative": {{
                "description": "Use analogies and creative approaches",
                "performance": 0.5,
                "usage_count": 0,
                "success_rate": 0.5,
                "contexts": ["brainstorming", "ideation", "problem_solving"]
            }},
            "empathetic": {{
                "description": "Focus on emotional support and understanding",
                "performance": 0.5,
                "usage_count": 0,
                "success_rate": 0.5,
                "contexts": ["emotional", "support", "personal"]
            }}
        }}
    
    def _initialize_meta_patterns(self) -> Dict[str, Any]:
        """Initialize meta-learning patterns."""
        return {{
            "successful_patterns": {{}},
            "context_mappings": defaultdict(list),
            "strategy_combinations": defaultdict(float),
            "temporal_patterns": defaultdict(list),
            "user_preference_models": defaultdict(dict)
        }}
    
    async def record_interaction(self, interaction: Dict[str, Any]) -> None:
        """Record an interaction for learning.
        
        Args:
            interaction: Dict containing interaction details
        """
        if not self.enable_feedback_loops:
            return
        
        # Add timestamp if not present
        if "timestamp" not in interaction:
            interaction["timestamp"] = datetime.now().isoformat()
        
        # Store in memory
        self.interaction_memory.append(interaction)
        
        # Update performance metrics
        if self.enable_performance_tracking:
            await self._update_performance_metrics(interaction)
        
        # Learn from feedback
        if "feedback" in interaction:
            await self._process_feedback(interaction)
        
        # Update strategy performance
        if self.enable_strategy_evolution and "strategy_used" in interaction:
            await self._update_strategy_performance(interaction)
        
        # Meta-learning
        if self.enable_meta_learning:
            await self._extract_meta_patterns(interaction)
    
    async def _update_performance_metrics(self, interaction: Dict[str, Any]) -> None:
        """Update performance tracking metrics."""
        # Response quality
        if "quality_score" in interaction:
            self.performance_metrics["response_quality"]["scores"].append(interaction["quality_score"])
            self.performance_metrics["response_quality"]["trend"] = self._calculate_trend(
                self.performance_metrics["response_quality"]["scores"]
            )
        
        # User satisfaction
        if "user_satisfaction" in interaction:
            self.performance_metrics["user_satisfaction"]["scores"].append(interaction["user_satisfaction"])
            self.performance_metrics["user_satisfaction"]["trend"] = self._calculate_trend(
                self.performance_metrics["user_satisfaction"]["scores"]
            )
        
        # Task completion
        if "task_completed" in interaction:
            self.performance_metrics["task_completion"]["total"] += 1
            if interaction["task_completed"]:
                self.performance_metrics["task_completion"]["successful"] += 1
            self.performance_metrics["task_completion"]["rate"] = (
                self.performance_metrics["task_completion"]["successful"] / 
                self.performance_metrics["task_completion"]["total"]
            )
        
        # Error tracking
        if "error_occurred" in interaction:
            self.performance_metrics["error_rate"]["total"] += 1
            if interaction["error_occurred"]:
                self.performance_metrics["error_rate"]["errors"] += 1
            self.performance_metrics["error_rate"]["rate"] = (
                self.performance_metrics["error_rate"]["errors"] / 
                self.performance_metrics["error_rate"]["total"]
            )
        
        # Efficiency
        if "response_time" in interaction:
            self.performance_metrics["efficiency"]["times"].append(interaction["response_time"])
            self.performance_metrics["efficiency"]["avg_time"] = statistics.mean(
                self.performance_metrics["efficiency"]["times"]
            )
    
    def _calculate_trend(self, scores: deque) -> float:
        """Calculate trend from recent scores."""
        if len(scores) < 2:
            return 0.0
        
        # Simple linear trend
        recent = list(scores)[-10:]  # Last 10 scores
        if len(recent) < 2:
            return 0.0
        
        # Calculate slope
        n = len(recent)
        x_mean = (n - 1) / 2
        y_mean = sum(recent) / n
        
        numerator = sum((i - x_mean) * (y - y_mean) for i, y in enumerate(recent))
        denominator = sum((i - x_mean) ** 2 for i in range(n))
        
        if denominator == 0:
            return 0.0
        
        return numerator / denominator
    
    async def _process_feedback(self, interaction: Dict[str, Any]) -> None:
        """Process user feedback to improve responses."""
        feedback = interaction["feedback"]
        context = interaction.get("context", {{}})
        
        # Update feedback weights
        feedback_type = feedback.get("type", "general")
        feedback_value = feedback.get("value", 0)  # -1 to 1 scale
        
        # Extract features from interaction
        features = self._extract_features(interaction)
        
        # Update weights using simple gradient descent
        for feature, value in features.items():
            current_weight = self.feedback_weights[feature]
            self.feedback_weights[feature] = current_weight + self.learning_rate * feedback_value * value
        
        # Track success/failure patterns
        if feedback_value > 0.5:
            for pattern in self._extract_patterns(interaction):
                self.success_patterns[pattern] += 1
        elif feedback_value < -0.5:
            for pattern in self._extract_patterns(interaction):
                self.failure_patterns[pattern] += 1
    
    def _extract_features(self, interaction: Dict[str, Any]) -> Dict[str, float]:
        """Extract features from interaction for learning."""
        features = {{}}
        
        # Response length feature
        response_text = interaction.get("response", "")
        features["response_length"] = min(len(response_text) / 1000, 1.0)
        
        # Strategy features
        strategy = interaction.get("strategy_used", "direct_answer")
        for s in self.strategy_pool:
            features[f"strategy_{{s}}"] = 1.0 if s == strategy else 0.0
        
        # Context features
        context = interaction.get("context", {{}})
        features["is_technical"] = 1.0 if context.get("domain") == "technical" else 0.0
        features["is_creative"] = 1.0 if context.get("domain") == "creative" else 0.0
        features["user_expertise"] = context.get("user_expertise", 0.5)
        
        # Time features
        hour = datetime.fromisoformat(interaction.get("timestamp", datetime.now().isoformat())).hour
        features["time_of_day"] = hour / 24.0
        
        return features
    
    def _extract_patterns(self, interaction: Dict[str, Any]) -> List[str]:
        """Extract patterns from interaction."""
        patterns = []
        
        # Strategy pattern
        strategy = interaction.get("strategy_used", "unknown")
        patterns.append(f"strategy:{{strategy}}")
        
        # Context patterns
        context = interaction.get("context", {{}})
        if "domain" in context:
            patterns.append(f"domain:{{context['domain']}}")
        
        # Query type pattern
        query_type = interaction.get("query_type", "general")
        patterns.append(f"query_type:{{query_type}}")
        
        # Combination patterns
        if strategy and "domain" in context:
            patterns.append(f"{{strategy}}_in_{{context['domain']}}")
        
        return patterns
    
    async def _update_strategy_performance(self, interaction: Dict[str, Any]) -> None:
        """Update performance metrics for strategies."""
        strategy_name = interaction.get("strategy_used")
        if not strategy_name or strategy_name not in self.strategy_pool:
            return
        
        strategy = self.strategy_pool[strategy_name]
        strategy["usage_count"] += 1
        
        # Update success rate
        success = interaction.get("successful", False)
        if "feedback" in interaction:
            success = interaction["feedback"].get("value", 0) > 0
        
        # Exponential moving average for success rate
        alpha = 0.1  # Smoothing factor
        strategy["success_rate"] = (1 - alpha) * strategy["success_rate"] + alpha * (1.0 if success else 0.0)
        
        # Update overall performance score
        quality = interaction.get("quality_score", 0.5)
        efficiency = 1.0 - min(interaction.get("response_time", 1.0) / 10.0, 1.0)  # Normalize time
        
        performance_score = 0.6 * strategy["success_rate"] + 0.3 * quality + 0.1 * efficiency
        strategy["performance"] = (1 - alpha) * strategy["performance"] + alpha * performance_score
    
    async def _extract_meta_patterns(self, interaction: Dict[str, Any]) -> None:
        """Extract meta-patterns for higher-level learning."""
        # Successful pattern combinations
        if interaction.get("feedback", {{}}).get("value", 0) > 0.7:
            patterns = self._extract_patterns(interaction)
            pattern_key = "_".join(sorted(patterns))
            self.meta_patterns["successful_patterns"][pattern_key] = \
                self.meta_patterns["successful_patterns"].get(pattern_key, 0) + 1
        
        # Context to strategy mapping
        context_key = json.dumps(interaction.get("context", {{}}), sort_keys=True)
        strategy = interaction.get("strategy_used", "unknown")
        success_rate = interaction.get("feedback", {{}}).get("value", 0.5)
        
        self.meta_patterns["context_mappings"][context_key].append({{
            "strategy": strategy,
            "success": success_rate,
            "timestamp": interaction.get("timestamp")
        }})
        
        # User preference modeling
        user_id = interaction.get("user_id", "anonymous")
        if user_id != "anonymous":
            prefs = self.meta_patterns["user_preference_models"][user_id]
            prefs["preferred_strategy"] = strategy
            prefs["avg_satisfaction"] = prefs.get("avg_satisfaction", 0.5) * 0.9 + success_rate * 0.1
    
    async def select_strategy(self, context: Dict[str, Any]) -> str:
        """Select best strategy based on context and learning.
        
        Args:
            context: Current interaction context
            
        Returns:
            Selected strategy name
        """
        if not self.enable_strategy_evolution:
            return "direct_answer"
        
        # A/B testing mode
        if self.enable_ab_testing and random.random() < 0.1:  # 10% exploration
            return await self._select_ab_test_strategy(context)
        
        # Find best strategy for context
        context_key = json.dumps(context, sort_keys=True)
        
        # Check if we have historical data for this context
        if context_key in self.meta_patterns["context_mappings"]:
            historical_data = self.meta_patterns["context_mappings"][context_key]
            
            # Calculate average success for each strategy in this context
            strategy_scores = defaultdict(list)
            for entry in historical_data:
                strategy_scores[entry["strategy"]].append(entry["success"])
            
            # Select strategy with highest average success
            best_strategy = max(
                strategy_scores.items(),
                key=lambda x: statistics.mean(x[1]) if x[1] else 0
            )[0]
            
            return best_strategy
        
        # Fallback to performance-based selection
        eligible_strategies = []
        for name, strategy in self.strategy_pool.items():
            # Check if strategy is suitable for context
            context_type = context.get("type", "general")
            if context_type in strategy.get("contexts", []) or "general" in strategy.get("contexts", []):
                eligible_strategies.append((name, strategy["performance"]))
        
        if not eligible_strategies:
            return "direct_answer"
        
        # Select strategy with highest performance
        return max(eligible_strategies, key=lambda x: x[1])[0]
    
    async def _select_ab_test_strategy(self, context: Dict[str, Any]) -> str:
        """Select strategy for A/B testing."""
        # Create test key from context
        test_key = f"{{context.get('type', 'general')}}_{{context.get('domain', 'general')}}"
        
        test_data = self.ab_test_results[test_key]
        
        # If we don't have enough data, alternate between strategies
        if not test_data["A"] or not test_data["B"]:
            # Pick two strategies to test
            strategies = list(self.strategy_pool.keys())
            if "A" not in test_data or not test_data["A"]:
                test_data["A"] = {{"strategy": strategies[0], "trials": 0, "successes": 0}}
            if "B" not in test_data or not test_data["B"]:
                test_data["B"] = {{"strategy": strategies[1 % len(strategies)], "trials": 0, "successes": 0}}
        
        # Use epsilon-greedy for selection
        if random.random() < 0.3:  # 30% exploration
            return random.choice([test_data["A"]["strategy"], test_data["B"]["strategy"]])
        else:
            # Choose based on success rate
            rate_a = test_data["A"]["successes"] / max(test_data["A"]["trials"], 1)
            rate_b = test_data["B"]["successes"] / max(test_data["B"]["trials"], 1)
            
            return test_data["A"]["strategy"] if rate_a >= rate_b else test_data["B"]["strategy"]
    
    async def update_ab_test(self, context: Dict[str, Any], strategy: str, success: bool) -> None:
        """Update A/B test results."""
        if not self.enable_ab_testing:
            return
        
        test_key = f"{{context.get('type', 'general')}}_{{context.get('domain', 'general')}}"
        test_data = self.ab_test_results[test_key]
        
        # Update the appropriate variant
        for variant in ["A", "B"]:
            if test_data.get(variant, {{}}).get("strategy") == strategy:
                test_data[variant]["trials"] += 1
                if success:
                    test_data[variant]["successes"] += 1
                break
    
    async def get_learning_insights(self) -> Dict[str, Any]:
        """Get insights from continuous learning.
        
        Returns:
            Dict containing learning insights and recommendations
        """
        insights = {{
            "performance_summary": {{}},
            "strategy_effectiveness": {{}},
            "improvement_areas": [],
            "successful_patterns": [],
            "recommendations": []
        }}
        
        # Performance summary
        for metric_name, metric_data in self.performance_metrics.items():
            if "trend" in metric_data:
                insights["performance_summary"][metric_name] = {{
                    "current": metric_data["scores"][-1] if metric_data["scores"] else 0,
                    "trend": metric_data["trend"],
                    "improving": metric_data["trend"] > 0
                }}
            elif "rate" in metric_data:
                insights["performance_summary"][metric_name] = {{
                    "rate": metric_data["rate"],
                    "total": metric_data.get("total", 0)
                }}
        
        # Strategy effectiveness
        for name, strategy in self.strategy_pool.items():
            insights["strategy_effectiveness"][name] = {{
                "performance": strategy["performance"],
                "success_rate": strategy["success_rate"],
                "usage_count": strategy["usage_count"],
                "rank": 0  # Will be set below
            }}
        
        # Rank strategies
        ranked = sorted(
            insights["strategy_effectiveness"].items(),
            key=lambda x: x[1]["performance"],
            reverse=True
        )
        for i, (name, _) in enumerate(ranked):
            insights["strategy_effectiveness"][name]["rank"] = i + 1
        
        # Identify improvement areas
        if self.performance_metrics["error_rate"]["rate"] > 0.1:
            insights["improvement_areas"].append("High error rate detected")
        
        if self.performance_metrics["task_completion"]["rate"] < 0.8:
            insights["improvement_areas"].append("Task completion rate below target")
        
        if self.performance_metrics["response_quality"]["trend"] < 0:
            insights["improvement_areas"].append("Declining response quality trend")
        
        # Successful patterns
        top_patterns = sorted(
            self.meta_patterns["successful_patterns"].items(),
            key=lambda x: x[1],
            reverse=True
        )[:5]
        insights["successful_patterns"] = [
            {{"pattern": pattern, "frequency": count}}
            for pattern, count in top_patterns
        ]
        
        # Generate recommendations
        insights["recommendations"] = await self._generate_learning_recommendations(insights)
        
        return insights
    
    async def _generate_learning_recommendations(self, insights: Dict[str, Any]) -> List[str]:
        """Generate recommendations based on learning insights."""
        recommendations = []
        
        # Strategy recommendations
        best_strategy = min(
            insights["strategy_effectiveness"].items(),
            key=lambda x: x[1]["rank"]
        )[0]
        worst_strategy = max(
            insights["strategy_effectiveness"].items(),
            key=lambda x: x[1]["rank"]
        )[0]
        
        if insights["strategy_effectiveness"][worst_strategy]["usage_count"] > 10:
            recommendations.append(
                f"Consider retiring '{{worst_strategy}}' strategy (success rate: "
                f"{{insights['strategy_effectiveness'][worst_strategy]['success_rate']:.1%}})"
            )
        
        recommendations.append(
            f"'{{best_strategy}}' strategy is most effective (performance: "
            f"{{insights['strategy_effectiveness'][best_strategy]['performance']:.2f}})"
        )
        
        # Performance recommendations
        for area in insights["improvement_areas"]:
            if "error rate" in area:
                recommendations.append("Implement additional error handling and validation")
            elif "completion rate" in area:
                recommendations.append("Review task understanding and clarification processes")
            elif "quality trend" in area:
                recommendations.append("Focus on response quality improvements")
        
        # Pattern recommendations
        if insights["successful_patterns"]:
            top_pattern = insights["successful_patterns"][0]["pattern"]
            recommendations.append(f"Leverage successful pattern: {{top_pattern}}")
        
        return recommendations
    
    async def export_learning_state(self) -> Dict[str, Any]:
        """Export current learning state for persistence.
        
        Returns:
            Dict containing learning state
        """
        return {{
            "performance_metrics": dict(self.performance_metrics),
            "strategy_pool": dict(self.strategy_pool),
            "feedback_weights": dict(self.feedback_weights),
            "success_patterns": dict(self.success_patterns),
            "failure_patterns": dict(self.failure_patterns),
            "meta_patterns": {{
                "successful_patterns": dict(self.meta_patterns["successful_patterns"]),
                "context_mappings": {{k: v for k, v in self.meta_patterns["context_mappings"].items()}},
                "user_preference_models": dict(self.meta_patterns["user_preference_models"])
            }},
            "ab_test_results": dict(self.ab_test_results),
            "learning_rate": self.learning_rate
        }}
    
    async def import_learning_state(self, state: Dict[str, Any]) -> None:
        """Import learning state from persistence.
        
        Args:
            state: Previously exported learning state
        """
        if "performance_metrics" in state:
            self.performance_metrics.update(state["performance_metrics"])
        
        if "strategy_pool" in state:
            self.strategy_pool.update(state["strategy_pool"])
        
        if "feedback_weights" in state:
            self.feedback_weights.update(state["feedback_weights"])
        
        if "success_patterns" in state:
            self.success_patterns.update(state["success_patterns"])
        
        if "failure_patterns" in state:
            self.failure_patterns.update(state["failure_patterns"])
        
        if "meta_patterns" in state:
            self.meta_patterns.update(state["meta_patterns"])
        
        if "ab_test_results" in state:
            self.ab_test_results.update(state["ab_test_results"])
        
        if "learning_rate" in state:
            self.learning_rate = state["learning_rate"]
        
        logger.info("Learning state imported successfully")
'''
    
    def generate_imports(self) -> List[str]:
        """Generate import statements."""
        return [
            "import logging",
            "import json",
            "import statistics", 
            "import random",
            "import pickle",
            "from collections import defaultdict, deque",
            "from datetime import datetime",
            "from typing import Dict, Any, List, Optional, Tuple"
        ]
    
    def get_initialization_code(self, config: Dict[str, Any]) -> str:
        """Generate initialization code."""
        return """
        # Initialize continuous learning
        self._initialize_continuous_learning()
        self.learning_enabled = True"""
    
    def validate_config(self, config: Dict[str, Any]) -> bool:
        """Validate continuous learning configuration."""
        # Boolean validations
        boolean_options = ['enable_feedback_loops', 'enable_performance_tracking', 
                          'enable_strategy_evolution', 'enable_ab_testing', 'enable_meta_learning']
        
        for option in boolean_options:
            value = config.get(option, True)
            if not isinstance(value, bool):
                logger.error(f"{option} must be a boolean")
                return False
        
        # Numeric validations
        learning_rate = config.get('learning_rate', 0.1)
        if not isinstance(learning_rate, (int, float)) or learning_rate <= 0 or learning_rate > 1:
            logger.error("learning_rate must be between 0 and 1")
            return False
        
        memory_size = config.get('memory_size', 1000)
        if not isinstance(memory_size, int) or memory_size < 100:
            logger.error("memory_size must be an integer >= 100")
            return False
        
        return True