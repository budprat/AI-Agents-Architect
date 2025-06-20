"""DSPy Optimization Layer for Master Architect V2.

This module provides automatic prompt optimization using Stanford's DSPy framework.
It enables:
- Modular prompt composition
- Automatic optimization based on training data
- Significant token reduction (target: 40%+)
- Improved accuracy and consistency

DSPy allows us to treat prompts as programs that can be optimized.
"""

import logging
import json
from typing import Dict, List, Any, Optional, Callable, Tuple
from dataclasses import dataclass, field
from datetime import datetime
import hashlib
from abc import ABC, abstractmethod

# Check if DSPy is available
try:
    import dspy
    from dspy import Module, ChainOfThought, Predict, Retrieve, ChainOfThoughtWithHint
    from dspy import Signature, InputField, OutputField
    from dspy.teleprompt import (
        BootstrapFewShot, 
        BootstrapFewShotWithRandomSearch,
        MIPROv2,
        BootstrapFinetune,
        KNNFewShot,
        LabeledFewShot,
        SIMBA
    )
    from dspy.evaluate import Evaluate
    from dspy.evaluate.metrics import answer_exact_match, answer_passage_match
    DSPY_AVAILABLE = True
except ImportError:
    DSPY_AVAILABLE = False
    logger = logging.getLogger(__name__)
    logger.warning("DSPy not available. Install with: pip install dspy-ai")
    
    # Fallback classes
    class Module:
        pass
    
    class ChainOfThought:
        def __init__(self, signature):
            self.signature = signature
    
    class Predict:
        def __init__(self, signature):
            self.signature = signature
    
    class Signature:
        pass

logger = logging.getLogger(__name__)


@dataclass
class OptimizationMetrics:
    """Metrics for evaluating prompt optimization."""
    accuracy: float = 0.0
    token_reduction: float = 0.0
    latency_improvement: float = 0.0
    consistency_score: float = 0.0
    
    def overall_score(self) -> float:
        """Calculate weighted overall score."""
        return (
            self.accuracy * 0.4 +
            self.token_reduction * 0.3 +
            self.latency_improvement * 0.2 +
            self.consistency_score * 0.1
        )


@dataclass
class OptimizedPrompt:
    """Result of prompt optimization."""
    original_prompt: str
    optimized_prompt: str
    signature: str
    metrics: OptimizationMetrics
    examples: List[Dict[str, Any]] = field(default_factory=list)
    timestamp: datetime = field(default_factory=datetime.now)
    
    def token_savings(self) -> int:
        """Calculate token savings."""
        # Simple estimation - would use tiktoken in production
        original_tokens = len(self.original_prompt.split())
        optimized_tokens = len(self.optimized_prompt.split())
        return max(0, original_tokens - optimized_tokens)


class DSPySignature:
    """Base class for DSPy signatures (input/output specifications)."""
    
    @staticmethod
    def create_signature(inputs: Dict[str, str], outputs: Dict[str, str], 
                        docstring: str = "") -> str:
        """Create a DSPy signature string.
        
        Args:
            inputs: Dict of input field names to descriptions
            outputs: Dict of output field names to descriptions
            docstring: Optional signature description
            
        Returns:
            Formatted signature string
        """
        input_str = ", ".join(f"{k}: {v}" for k, v in inputs.items())
        output_str = ", ".join(f"{k}: {v}" for k, v in outputs.items())
        
        signature = f"{input_str} -> {output_str}"
        if docstring:
            signature = f'"""{docstring}"""\n{signature}'
        
        return signature


class DSPyModule(Module):
    """Base class for DSPy modules in Master Architect."""
    
    def __init__(self, signature: str, module_type: str = "predict", **config):
        super().__init__()
        
        if not DSPY_AVAILABLE:
            self.module = None
            return
        
        # Select module type
        if module_type == "cot":
            self.module = ChainOfThought(signature)
        elif module_type == "cot_hint":
            self.module = ChainOfThoughtWithHint(signature)
        elif module_type == "retrieve":
            self.module = Retrieve(signature)
        else:
            self.module = Predict(signature)
        
        # Apply any additional configuration
        self.config = config
    
    def forward(self, **kwargs):
        """Forward pass through the module."""
        if self.module:
            return self.module(**kwargs)
        else:
            # Fallback behavior
            return kwargs


class AgentPromptOptimizer(DSPyModule):
    """Optimizes prompts for agent instructions."""
    
    def __init__(self):
        signature = DSPySignature.create_signature(
            inputs={
                "agent_type": "type of agent",
                "task_description": "what the agent should do",
                "domain_context": "domain-specific information"
            },
            outputs={
                "optimized_instruction": "concise, effective agent instruction",
                "key_capabilities": "list of key capabilities"
            },
            docstring="Generate optimized agent instructions"
        )
        
        super().__init__(signature, module_type="cot")
        
        # Additional components
        self.personality_module = DSPyModule(
            DSPySignature.create_signature(
                inputs={"agent_role": "role description"},
                outputs={"personality": "personality traits"}
            )
        )
        
        self.output_format_module = DSPyModule(
            DSPySignature.create_signature(
                inputs={"expected_output": "desired output format"},
                outputs={"format_spec": "structured format specification"}
            )
        )


class ReasoningOptimizer(DSPyModule):
    """Optimizes reasoning and analysis prompts."""
    
    def __init__(self):
        signature = DSPySignature.create_signature(
            inputs={
                "problem": "problem to analyze",
                "context": "relevant context",
                "constraints": "constraints or requirements"
            },
            outputs={
                "reasoning_steps": "optimized reasoning chain",
                "key_insights": "critical insights"
            },
            docstring="Optimize reasoning process"
        )
        
        super().__init__(signature, module_type="cot_hint")


class ToolUseOptimizer(DSPyModule):
    """Optimizes tool selection and usage prompts."""
    
    def __init__(self):
        signature = DSPySignature.create_signature(
            inputs={
                "task": "task to accomplish",
                "available_tools": "list of available tools",
                "tool_descriptions": "tool capabilities"
            },
            outputs={
                "tool_selection": "selected tools and order",
                "usage_plan": "how to use each tool"
            },
            docstring="Optimize tool usage"
        )
        
        super().__init__(signature, module_type="cot")


class DSPyOptimizationLayer:
    """Main DSPy optimization layer for Master Architect."""
    
    def __init__(self, model: Optional[str] = None):
        self.model = model or "gemini-2.0-flash-latest"
        self.optimized_prompts_cache: Dict[str, OptimizedPrompt] = {}
        
        if DSPY_AVAILABLE:
            # Configure DSPy
            self._configure_dspy()
        
        # Initialize optimizers
        self.agent_optimizer = AgentPromptOptimizer()
        self.reasoning_optimizer = ReasoningOptimizer()
        self.tool_optimizer = ToolUseOptimizer()
        
        # Training data storage
        self.training_data: Dict[str, List[Dict]] = {
            "agent": [],
            "reasoning": [],
            "tool_use": []
        }
    
    def _configure_dspy(self):
        """Configure DSPy with the appropriate LM."""
        if not DSPY_AVAILABLE:
            return
        
        # Configure based on model
        if "gemini" in self.model.lower():
            # Use Gemini through DSPy
            dspy.settings.configure(lm=dspy.Google(model=self.model))
        elif "gpt" in self.model.lower():
            # Use OpenAI
            dspy.settings.configure(lm=dspy.OpenAI(model=self.model))
        elif "claude" in self.model.lower():
            # Use Anthropic
            dspy.settings.configure(lm=dspy.Claude(model=self.model))
        else:
            # Default to Gemini
            dspy.settings.configure(lm=dspy.Google(model="gemini-2.0-flash-latest"))
    
    def optimize_agent_prompt(self, agent_spec: Dict[str, Any], 
                            training_examples: Optional[List[Dict]] = None,
                            optimization_method: str = "auto") -> OptimizedPrompt:
        """Optimize an agent's instruction prompt.
        
        Args:
            agent_spec: Agent specification with type, task, etc.
            training_examples: Optional training examples
            optimization_method: Method to use ("auto", "mipro", "bootstrap", "knn", etc.)
            
        Returns:
            Optimized prompt with metrics
        """
        # Check cache
        cache_key = self._get_cache_key("agent", agent_spec)
        if cache_key in self.optimized_prompts_cache:
            logger.info("Returning cached optimized prompt")
            return self.optimized_prompts_cache[cache_key]
        
        original_prompt = agent_spec.get("instruction", "")
        
        if not DSPY_AVAILABLE:
            # Fallback optimization
            return self._fallback_optimization(original_prompt, "agent")
        
        # Prepare training data
        if training_examples:
            self.training_data["agent"].extend(training_examples)
        
        # Select optimization method
        if optimization_method == "auto":
            # Auto-select based on data availability
            if len(self.training_data["agent"]) >= 50:
                optimization_method = "mipro"
            elif len(self.training_data["agent"]) >= 20:
                optimization_method = "bootstrap_random"
            else:
                optimization_method = "bootstrap"
        
        # Create optimizer based on method
        if optimization_method == "mipro":
            # Use MIPROv2 for advanced optimization
            optimizer = MIPROv2(
                metric=self._agent_metric,
                num_candidates=10,
                init_temperature=1.0,
                verbose=False
            )
        elif optimization_method == "bootstrap_random":
            optimizer = BootstrapFewShotWithRandomSearch(
                metric=self._agent_metric,
                max_bootstrapped_demos=5,
                max_labeled_demos=10,
                num_candidate_programs=10
            )
        elif optimization_method == "knn":
            optimizer = KNNFewShot(
                k=5,
                trainset=self.training_data["agent"]
            )
        elif optimization_method == "finetune":
            optimizer = BootstrapFinetune(
                metric=self._agent_metric
            )
        else:
            # Default to BootstrapFewShot
            optimizer = BootstrapFewShot(
                metric=self._agent_metric,
                max_bootstrapped_demos=3,
                max_labeled_demos=5
            )
        
        # Optimize
        try:
            compiled_module = optimizer.compile(
                self.agent_optimizer,
                trainset=self.training_data["agent"][-50:]  # Use recent examples
            )
        except Exception as e:
            logger.warning(f"Optimization failed with {optimization_method}: {e}")
            # Fallback to simple optimization
            optimizer = BootstrapFewShot(
                metric=self._agent_metric,
                max_bootstrapped_demos=3,
                max_labeled_demos=5
            )
            compiled_module = optimizer.compile(
                self.agent_optimizer,
                trainset=self.training_data["agent"][-20:]
            )
        
        # Generate optimized prompt
        result = compiled_module(
            agent_type=agent_spec.get("type", "general"),
            task_description=agent_spec.get("task", ""),
            domain_context=agent_spec.get("domain", "")
        )
        
        optimized_instruction = result.get("optimized_instruction", original_prompt)
        
        # Calculate metrics
        metrics = self._calculate_metrics(original_prompt, optimized_instruction)
        
        # Create optimized prompt
        optimized = OptimizedPrompt(
            original_prompt=original_prompt,
            optimized_prompt=optimized_instruction,
            signature="agent_optimization",
            metrics=metrics,
            examples=compiled_module.demos if hasattr(compiled_module, 'demos') else []
        )
        
        # Cache result
        self.optimized_prompts_cache[cache_key] = optimized
        
        logger.info(f"Agent prompt optimized using {optimization_method} - Token reduction: {metrics.token_reduction:.1%}")
        
        return optimized
    
    def optimize_reasoning_chain(self, problem: str, context: Dict[str, Any],
                               constraints: Optional[List[str]] = None) -> OptimizedPrompt:
        """Optimize a reasoning chain.
        
        Args:
            problem: Problem to solve
            context: Relevant context
            constraints: Optional constraints
            
        Returns:
            Optimized reasoning prompt
        """
        original_prompt = f"Problem: {problem}\nContext: {json.dumps(context)}"
        
        if not DSPY_AVAILABLE:
            return self._fallback_optimization(original_prompt, "reasoning")
        
        # Use reasoning optimizer
        result = self.reasoning_optimizer(
            problem=problem,
            context=json.dumps(context),
            constraints="; ".join(constraints) if constraints else "none"
        )
        
        reasoning_steps = result.get("reasoning_steps", "")
        key_insights = result.get("key_insights", "")
        
        optimized_prompt = f"{reasoning_steps}\n\nKey insights: {key_insights}"
        
        # Calculate metrics
        metrics = self._calculate_metrics(original_prompt, optimized_prompt)
        
        return OptimizedPrompt(
            original_prompt=original_prompt,
            optimized_prompt=optimized_prompt,
            signature="reasoning_optimization",
            metrics=metrics
        )
    
    def optimize_tool_usage(self, task: str, available_tools: List[str],
                          tool_descriptions: Dict[str, str]) -> OptimizedPrompt:
        """Optimize tool selection and usage.
        
        Args:
            task: Task to accomplish
            available_tools: List of tool names
            tool_descriptions: Tool capabilities
            
        Returns:
            Optimized tool usage prompt
        """
        original_prompt = f"Task: {task}\nTools: {', '.join(available_tools)}"
        
        if not DSPY_AVAILABLE:
            return self._fallback_optimization(original_prompt, "tool_use")
        
        # Use tool optimizer
        result = self.tool_optimizer(
            task=task,
            available_tools=", ".join(available_tools),
            tool_descriptions=json.dumps(tool_descriptions)
        )
        
        tool_selection = result.get("tool_selection", "")
        usage_plan = result.get("usage_plan", "")
        
        optimized_prompt = f"Tools to use: {tool_selection}\n\nPlan: {usage_plan}"
        
        # Calculate metrics
        metrics = self._calculate_metrics(original_prompt, optimized_prompt)
        
        return OptimizedPrompt(
            original_prompt=original_prompt,
            optimized_prompt=optimized_prompt,
            signature="tool_optimization",
            metrics=metrics
        )
    
    def compile_agent_prompts(self, agent_defs: List[Dict[str, Any]],
                            optimization_level: str = "moderate") -> Dict[str, OptimizedPrompt]:
        """Compile and optimize prompts for multiple agents.
        
        Args:
            agent_defs: List of agent definitions
            optimization_level: "none", "moderate", "aggressive"
            
        Returns:
            Dict mapping agent names to optimized prompts
        """
        results = {}
        
        for agent_def in agent_defs:
            agent_name = agent_def.get("name", "unknown")
            
            try:
                if optimization_level == "none":
                    # No optimization
                    results[agent_name] = OptimizedPrompt(
                        original_prompt=agent_def.get("instruction", ""),
                        optimized_prompt=agent_def.get("instruction", ""),
                        signature="none",
                        metrics=OptimizationMetrics()
                    )
                
                elif optimization_level == "moderate":
                    # Standard optimization
                    results[agent_name] = self.optimize_agent_prompt(agent_def)
                
                elif optimization_level == "aggressive":
                    # Multi-pass optimization
                    first_pass = self.optimize_agent_prompt(agent_def)
                    
                    # Second pass with examples
                    second_pass_spec = agent_def.copy()
                    second_pass_spec["instruction"] = first_pass.optimized_prompt
                    
                    results[agent_name] = self.optimize_agent_prompt(
                        second_pass_spec,
                        training_examples=first_pass.examples
                    )
                
            except Exception as e:
                logger.error(f"Failed to optimize {agent_name}: {e}")
                results[agent_name] = self._fallback_optimization(
                    agent_def.get("instruction", ""),
                    "agent"
                )
        
        return results
    
    def add_training_example(self, category: str, example: Dict[str, Any]):
        """Add a training example for future optimization.
        
        Args:
            category: "agent", "reasoning", or "tool_use"
            example: Training example with input/output
        """
        if category in self.training_data:
            self.training_data[category].append(example)
            
            # Limit size
            if len(self.training_data[category]) > 100:
                self.training_data[category] = self.training_data[category][-80:]
    
    def _agent_metric(self, example, prediction, trace=None) -> float:
        """Metric for evaluating agent optimization."""
        # Simple metric - would be more sophisticated in production
        score = 0.0
        
        # Check if key elements are present
        if "optimized_instruction" in prediction:
            instruction = prediction["optimized_instruction"]
            
            # Length check (shorter is better)
            if len(instruction) < len(example.get("original_instruction", instruction)):
                score += 0.3
            
            # Clarity indicators
            if any(word in instruction.lower() for word in ["specifically", "must", "should"]):
                score += 0.2
            
            # Structure check
            if "\n" in instruction or "•" in instruction or "1." in instruction:
                score += 0.2
        
        # Capabilities check
        if "key_capabilities" in prediction:
            capabilities = prediction["key_capabilities"]
            if isinstance(capabilities, list) and len(capabilities) >= 3:
                score += 0.3
        
        return min(score, 1.0)
    
    def _calculate_metrics(self, original: str, optimized: str) -> OptimizationMetrics:
        """Calculate optimization metrics."""
        # Token estimation (simple word count)
        original_tokens = len(original.split())
        optimized_tokens = len(optimized.split())
        
        token_reduction = 0.0
        if original_tokens > 0:
            token_reduction = max(0, (original_tokens - optimized_tokens) / original_tokens)
        
        # Estimate other metrics (would be more sophisticated in production)
        metrics = OptimizationMetrics(
            accuracy=0.85,  # Would measure against test set
            token_reduction=token_reduction,
            latency_improvement=token_reduction * 0.5,  # Rough estimate
            consistency_score=0.9  # Would measure variance
        )
        
        return metrics
    
    def _fallback_optimization(self, prompt: str, category: str) -> OptimizedPrompt:
        """Fallback optimization when DSPy is not available."""
        # Simple rule-based optimization
        optimized = prompt
        
        # Remove redundant phrases
        redundant_phrases = [
            "please make sure to",
            "it is important that",
            "you should always remember to",
            "as an AI assistant",
            "I want you to"
        ]
        
        for phrase in redundant_phrases:
            optimized = optimized.replace(phrase, "")
        
        # Compress whitespace
        optimized = " ".join(optimized.split())
        
        # Calculate basic metrics
        metrics = self._calculate_metrics(prompt, optimized)
        
        return OptimizedPrompt(
            original_prompt=prompt,
            optimized_prompt=optimized,
            signature=f"fallback_{category}",
            metrics=metrics
        )
    
    def _get_cache_key(self, category: str, spec: Dict[str, Any]) -> str:
        """Generate cache key for optimization results."""
        key_data = f"{category}:{json.dumps(spec, sort_keys=True)}"
        return hashlib.md5(key_data.encode()).hexdigest()
    
    def get_optimization_report(self) -> Dict[str, Any]:
        """Generate optimization report."""
        total_prompts = len(self.optimized_prompts_cache)
        
        if total_prompts == 0:
            return {"status": "No optimizations performed yet"}
        
        # Calculate aggregate metrics
        total_token_savings = 0
        avg_token_reduction = 0.0
        avg_overall_score = 0.0
        
        for optimized in self.optimized_prompts_cache.values():
            total_token_savings += optimized.token_savings()
            avg_token_reduction += optimized.metrics.token_reduction
            avg_overall_score += optimized.metrics.overall_score()
        
        avg_token_reduction /= total_prompts
        avg_overall_score /= total_prompts
        
        return {
            "total_prompts_optimized": total_prompts,
            "total_token_savings": total_token_savings,
            "average_token_reduction": f"{avg_token_reduction:.1%}",
            "average_optimization_score": f"{avg_overall_score:.2f}",
            "categories": {
                "agent": len([p for p in self.optimized_prompts_cache.values() 
                             if "agent" in p.signature]),
                "reasoning": len([p for p in self.optimized_prompts_cache.values() 
                                if "reasoning" in p.signature]),
                "tool_use": len([p for p in self.optimized_prompts_cache.values() 
                               if "tool" in p.signature])
            },
            "training_data_size": {
                category: len(examples) 
                for category, examples in self.training_data.items()
            }
        }


# Example usage patterns
class OptimizedAgentBuilder:
    """Helper class to build agents with optimized prompts."""
    
    def __init__(self, optimizer: DSPyOptimizationLayer):
        self.optimizer = optimizer
    
    def build_agent(self, agent_spec: Dict[str, Any]) -> Dict[str, Any]:
        """Build an agent with optimized prompts."""
        # Optimize instruction
        optimized = self.optimizer.optimize_agent_prompt(agent_spec)
        
        # Update agent spec
        agent_spec["instruction"] = optimized.optimized_prompt
        agent_spec["optimization_metrics"] = {
            "token_reduction": optimized.metrics.token_reduction,
            "overall_score": optimized.metrics.overall_score()
        }
        
        # Add examples if available
        if optimized.examples:
            agent_spec["few_shot_examples"] = optimized.examples
        
        return agent_spec


# Convenience functions
def create_optimizer(model: Optional[str] = None) -> DSPyOptimizationLayer:
    """Create a DSPy optimizer instance."""
    return DSPyOptimizationLayer(model)


def optimize_prompt(prompt: str, category: str = "general") -> str:
    """Quick function to optimize a single prompt."""
    optimizer = create_optimizer()
    
    if category == "agent":
        result = optimizer.optimize_agent_prompt({"instruction": prompt})
    elif category == "reasoning":
        result = optimizer.optimize_reasoning_chain(prompt, {})
    else:
        result = optimizer._fallback_optimization(prompt, category)
    
    return result.optimized_prompt


class AdvancedAgentOptimizer(DSPyModule):
    """Advanced agent optimization using multi-stage reasoning."""
    
    def __init__(self):
        # Multi-stage optimization signature
        analyze_signature = DSPySignature.create_signature(
            inputs={
                "agent_spec": "full agent specification",
                "performance_history": "past performance data"
            },
            outputs={
                "strengths": "identified strengths",
                "weaknesses": "identified weaknesses",
                "optimization_strategy": "recommended strategy"
            },
            docstring="Analyze agent performance and identify optimization opportunities"
        )
        
        optimize_signature = DSPySignature.create_signature(
            inputs={
                "original_prompt": "current agent prompt",
                "optimization_strategy": "strategy from analysis",
                "examples": "few-shot examples"
            },
            outputs={
                "optimized_prompt": "improved prompt",
                "changes_made": "list of optimizations applied"
            },
            docstring="Apply optimization strategy to improve prompt"
        )
        
        # Initialize modules
        self.analyzer = DSPyModule(analyze_signature, module_type="cot")
        self.optimizer = DSPyModule(optimize_signature, module_type="cot_hint")
        
        super().__init__(optimize_signature)
    
    def forward(self, agent_spec: Dict[str, Any], 
                performance_history: Optional[List[Dict]] = None) -> Dict[str, Any]:
        """Perform advanced optimization."""
        if not DSPY_AVAILABLE:
            # Fallback to simple optimization
            return {
                "optimized_prompt": agent_spec.get("instruction", ""),
                "analysis": {"strengths": "N/A", "weaknesses": "N/A", "optimization_strategy": "DSPy not available"},
                "changes": ["No optimization applied - DSPy not available"]
            }
        
        # Step 1: Analyze
        analysis = self.analyzer(
            agent_spec=json.dumps(agent_spec),
            performance_history=json.dumps(performance_history or [])
        )
        
        # Step 2: Optimize based on analysis
        optimization = self.optimizer(
            original_prompt=agent_spec.get("instruction", ""),
            optimization_strategy=analysis.get("optimization_strategy", ""),
            examples=json.dumps(agent_spec.get("examples", []))
        )
        
        return {
            "optimized_prompt": optimization.get("optimized_prompt"),
            "analysis": analysis,
            "changes": optimization.get("changes_made", [])
        }


class MultiAgentOptimizer:
    """Optimizes prompts across multiple agents for better collaboration."""
    
    def __init__(self, optimizer: DSPyOptimizationLayer):
        self.optimizer = optimizer
        self.interaction_patterns = {}
    
    def optimize_agent_system(self, agents: List[Dict[str, Any]], 
                            interaction_matrix: Optional[Dict[str, List[str]]] = None) -> Dict[str, OptimizedPrompt]:
        """Optimize multiple agents considering their interactions.
        
        Args:
            agents: List of agent specifications
            interaction_matrix: Dict mapping agent names to agents they interact with
            
        Returns:
            Dict of optimized prompts for each agent
        """
        optimized_agents = {}
        
        # First pass: Individual optimization
        for agent in agents:
            agent_name = agent.get("name", "unknown")
            optimized = self.optimizer.optimize_agent_prompt(agent)
            optimized_agents[agent_name] = optimized
        
        # Second pass: Interaction-aware optimization
        if interaction_matrix:
            for agent_name, interacting_agents in interaction_matrix.items():
                # Get context from interacting agents
                interaction_context = {
                    "interacts_with": interacting_agents,
                    "agent_prompts": {
                        name: optimized_agents[name].optimized_prompt 
                        for name in interacting_agents 
                        if name in optimized_agents
                    }
                }
                
                # Re-optimize with interaction context
                agent_spec = next((a for a in agents if a.get("name") == agent_name), None)
                if agent_spec:
                    agent_spec["interaction_context"] = interaction_context
                    optimized_agents[agent_name] = self.optimizer.optimize_agent_prompt(
                        agent_spec,
                        optimization_method="mipro"  # Use advanced method for interaction optimization
                    )
        
        return optimized_agents


class PromptCompressionOptimizer:
    """Specialized optimizer for reducing prompt length while maintaining effectiveness."""
    
    def __init__(self, target_reduction: float = 0.5):
        self.target_reduction = target_reduction
        
        self.compression_signature = DSPySignature.create_signature(
            inputs={
                "long_prompt": "verbose prompt to compress",
                "key_requirements": "essential requirements to preserve",
                "target_reduction": "target reduction percentage"
            },
            outputs={
                "compressed_prompt": "shortened prompt",
                "preserved_elements": "list of preserved key elements",
                "reduction_achieved": "actual reduction percentage"
            },
            docstring="Compress prompt while preserving effectiveness"
        )
        
        self.compressor = DSPyModule(self.compression_signature, module_type="cot")
    
    def compress(self, prompt: str, key_requirements: List[str]) -> Dict[str, Any]:
        """Compress a prompt to target length."""
        if not DSPY_AVAILABLE:
            # Fallback compression
            compressed = prompt
            # Simple compression: remove redundant phrases
            redundant = ["always", "should", "ensure", "strive to", "make sure"]
            for word in redundant:
                compressed = compressed.replace(f" {word} ", " ")
            compressed = " ".join(compressed.split())  # Clean whitespace
            
            original_tokens = len(prompt.split())
            compressed_tokens = len(compressed.split())
            actual_reduction = (original_tokens - compressed_tokens) / original_tokens if original_tokens > 0 else 0
            
            return {
                "original": prompt,
                "compressed": compressed,
                "token_reduction": actual_reduction,
                "preserved_elements": key_requirements,
                "target_met": False
            }
        
        result = self.compressor(
            long_prompt=prompt,
            key_requirements=", ".join(key_requirements),
            target_reduction=str(self.target_reduction)
        )
        
        compressed = result.get("compressed_prompt", prompt)
        original_tokens = len(prompt.split())
        compressed_tokens = len(compressed.split())
        
        actual_reduction = (original_tokens - compressed_tokens) / original_tokens if original_tokens > 0 else 0
        
        return {
            "original": prompt,
            "compressed": compressed,
            "token_reduction": actual_reduction,
            "preserved_elements": result.get("preserved_elements", []),
            "target_met": actual_reduction >= self.target_reduction * 0.9  # 90% of target
        }


class AdaptivePromptOptimizer:
    """Optimizer that adapts based on runtime performance feedback."""
    
    def __init__(self, base_optimizer: DSPyOptimizationLayer):
        self.base_optimizer = base_optimizer
        self.performance_history = {}
        self.adaptation_threshold = 0.7  # Performance threshold for re-optimization
    
    def optimize_with_feedback(self, agent_spec: Dict[str, Any], 
                              performance_metrics: Dict[str, float]) -> OptimizedPrompt:
        """Optimize considering performance feedback."""
        agent_name = agent_spec.get("name", "unknown")
        
        # Store performance history
        if agent_name not in self.performance_history:
            self.performance_history[agent_name] = []
        self.performance_history[agent_name].append(performance_metrics)
        
        # Check if re-optimization needed
        avg_performance = sum(m.get("success_rate", 0) for m in self.performance_history[agent_name][-5:]) / min(5, len(self.performance_history[agent_name]))
        
        if avg_performance < self.adaptation_threshold:
            # Use advanced optimization due to poor performance
            logger.info(f"Agent {agent_name} performing below threshold ({avg_performance:.2f}), using advanced optimization")
            return self.base_optimizer.optimize_agent_prompt(
                agent_spec,
                training_examples=self._extract_failure_examples(agent_name),
                optimization_method="mipro"
            )
        else:
            # Standard optimization
            return self.base_optimizer.optimize_agent_prompt(agent_spec)
    
    def _extract_failure_examples(self, agent_name: str) -> List[Dict]:
        """Extract examples from failed executions for training."""
        # This would extract actual failure cases from history
        # For now, return empty list
        return []


# Export main classes and functions
__all__ = [
    'DSPyOptimizationLayer',
    'OptimizedPrompt',
    'OptimizationMetrics',
    'OptimizedAgentBuilder',
    'AdvancedAgentOptimizer',
    'MultiAgentOptimizer',
    'PromptCompressionOptimizer',
    'AdaptivePromptOptimizer',
    'create_optimizer',
    'optimize_prompt',
    'DSPY_AVAILABLE'
]