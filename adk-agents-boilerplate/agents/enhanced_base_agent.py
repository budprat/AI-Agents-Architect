"""
Enhanced base agent with DSPy optimization capabilities.
Extends the base agent with prompt optimization and performance tracking.
"""

from typing import List, Optional, Dict, Any, Callable, Type
from google.adk.agents import Agent
import logging
import os
import json
import pickle
from datetime import datetime, timedelta
from abc import abstractmethod

from agents.base_agent import BaseAgent
from common.models import AgentRequest, AgentResponse, AgentStatus
from common.dspy_optimization import (
    DSPyOptimizer, 
    DSPyAgentModule, 
    OptimizationResult
)
import dspy

logger = logging.getLogger(__name__)


class EnhancedBaseAgent(BaseAgent):
    """
    Enhanced base agent with DSPy optimization capabilities.
    Provides automatic prompt optimization and performance tracking.
    """
    
    def __init__(
        self,
        name: str,
        description: str,
        model: str = None,
        instruction: str = None,
        tools: List[Callable] = None,
        sub_agents: List[Agent] = None,
        enable_optimization: bool = True,
        optimization_config: Dict[str, Any] = None,
    ):
        super().__init__(name, description, model, instruction, tools, sub_agents)
        
        # DSPy optimization settings
        self.enable_optimization = enable_optimization
        self.optimization_config = optimization_config or self._get_default_optimization_config()
        
        # DSPy components
        self.dspy_module: Optional[DSPyAgentModule] = None
        self.dspy_optimizer: Optional[DSPyOptimizer] = None
        self.optimization_result: Optional[OptimizationResult] = None
        
        # Performance tracking
        self.interaction_logs = []
        self.performance_metrics = {
            "total_requests": 0,
            "successful_requests": 0,
            "average_response_time": 0.0,
            "error_rate": 0.0,
            "optimization_score": 0.0
        }
        
        # Initialize DSPy components if optimization is enabled
        if self.enable_optimization:
            self._initialize_dspy_components()
    
    def _get_default_optimization_config(self) -> Dict[str, Any]:
        """Get default optimization configuration."""
        return {
            "auto_optimize": True,
            "optimization_interval": 100,  # Optimize every 100 requests
            "min_examples_for_optimization": 20,
            "optimization_method": "bootstrap",
            "save_optimized_prompts": True,
            "optimization_data_path": f"./optimization_data/{self.name}",
            "lm_model": os.getenv("DSPY_MODEL", "gpt-3.5-turbo")
        }
    
    def _initialize_dspy_components(self):
        """Initialize DSPy components for optimization."""
        try:
            # Initialize optimizer
            self.dspy_optimizer = DSPyOptimizer(
                lm_model=self.optimization_config["lm_model"]
            )
            
            # Create DSPy module
            self.dspy_module = self.create_dspy_module()
            
            # Load existing optimization results if available
            self._load_optimization_state()
            
            logger.info(f"DSPy optimization initialized for agent: {self.name}")
            
        except Exception as e:
            logger.warning(f"Failed to initialize DSPy components: {str(e)}")
            self.enable_optimization = False
    
    @abstractmethod
    def create_dspy_module(self) -> DSPyAgentModule:
        """Create the DSPy module for this agent. Must be implemented by subclasses."""
        pass
    
    async def process_request(self, request: AgentRequest) -> AgentResponse:
        """Enhanced request processing with optimization tracking."""
        start_time = datetime.now()
        
        try:
            # Process request normally
            response = await super().process_request(request)
            
            # Track performance
            processing_time = (datetime.now() - start_time).total_seconds()
            self._track_interaction(request, response, processing_time)
            
            # Check if optimization should be triggered
            if self.enable_optimization and self._should_optimize():
                await self._trigger_optimization()
            
            return response
            
        except Exception as e:
            # Track error
            error_response = AgentResponse(
                message=f"Error: {str(e)}",
                status=AgentStatus.ERROR,
                errors=[str(e)],
                session_id=request.session_id,
            )
            
            processing_time = (datetime.now() - start_time).total_seconds()
            self._track_interaction(request, error_response, processing_time)
            
            return error_response
    
    def _track_interaction(
        self, 
        request: AgentRequest, 
        response: AgentResponse, 
        processing_time: float
    ):
        """Track agent interactions for optimization."""
        interaction = {
            "timestamp": datetime.now().isoformat(),
            "message": request.message,
            "response": response.message,
            "status": response.status.value,
            "processing_time": processing_time,
            "context": request.context,
            "metadata": request.metadata
        }
        
        # Add to logs
        self.interaction_logs.append(interaction)
        
        # Keep only recent interactions (last 1000)
        if len(self.interaction_logs) > 1000:
            self.interaction_logs = self.interaction_logs[-1000:]
        
        # Update metrics
        self._update_performance_metrics(response.status == AgentStatus.SUCCESS, processing_time)
    
    def _update_performance_metrics(self, success: bool, processing_time: float):
        """Update performance metrics."""
        self.performance_metrics["total_requests"] += 1
        
        if success:
            self.performance_metrics["successful_requests"] += 1
        
        # Update average response time
        total = self.performance_metrics["total_requests"]
        current_avg = self.performance_metrics["average_response_time"]
        self.performance_metrics["average_response_time"] = (
            (current_avg * (total - 1) + processing_time) / total
        )
        
        # Update error rate
        self.performance_metrics["error_rate"] = (
            1.0 - (self.performance_metrics["successful_requests"] / total)
        )
    
    def _should_optimize(self) -> bool:
        """Check if optimization should be triggered."""
        if not self.enable_optimization or not self.dspy_module:
            return False
        
        config = self.optimization_config
        
        # Check if enough requests have been processed
        requests_since_optimization = (
            self.performance_metrics["total_requests"] - 
            getattr(self, '_last_optimization_request_count', 0)
        )
        
        if requests_since_optimization < config["optimization_interval"]:
            return False
        
        # Check if enough examples are available
        if len(self.interaction_logs) < config["min_examples_for_optimization"]:
            return False
        
        # Check if auto optimization is enabled
        return config["auto_optimize"]
    
    async def _trigger_optimization(self):
        """Trigger DSPy optimization process."""
        try:
            logger.info(f"Triggering optimization for agent: {self.name}")
            
            # Create training examples from logs
            train_examples = self._create_training_examples()
            
            if len(train_examples) < self.optimization_config["min_examples_for_optimization"]:
                logger.warning(f"Not enough training examples for optimization: {len(train_examples)}")
                return
            
            # Split into train/validation
            split_idx = int(len(train_examples) * 0.8)
            train_set = train_examples[:split_idx]
            val_set = train_examples[split_idx:]
            
            # Run optimization
            optimization_result = self.dspy_optimizer.optimize_module(
                self.dspy_module,
                train_set,
                val_set,
                self.optimization_config["optimization_method"]
            )
            
            # Update module and metrics
            self.dspy_module = optimization_result.optimized_module
            self.optimization_result = optimization_result
            self.performance_metrics["optimization_score"] = optimization_result.validation_score
            
            # Save optimization state
            self._save_optimization_state()
            
            # Update tracking
            self._last_optimization_request_count = self.performance_metrics["total_requests"]
            
            logger.info(
                f"Optimization completed for {self.name}. "
                f"Validation score: {optimization_result.validation_score:.3f}"
            )
            
        except Exception as e:
            logger.error(f"Optimization failed for {self.name}: {str(e)}")
    
    def _create_training_examples(self) -> List[dspy.Example]:
        """Create training examples from interaction logs."""
        if not self.dspy_optimizer:
            return []
        
        # Filter successful interactions
        successful_logs = [
            log for log in self.interaction_logs 
            if log["status"] == AgentStatus.SUCCESS.value
        ]
        
        # Create examples based on agent type
        return self.dspy_optimizer.create_training_examples_from_logs(
            successful_logs, 
            self.get_agent_type()
        )
    
    @abstractmethod
    def get_agent_type(self) -> str:
        """Get the agent type for DSPy example creation."""
        pass
    
    def _save_optimization_state(self):
        """Save optimization state to disk."""
        if not self.optimization_config["save_optimized_prompts"]:
            return
        
        try:
            data_path = self.optimization_config["optimization_data_path"]
            os.makedirs(data_path, exist_ok=True)
            
            # Save optimization result
            if self.optimization_result:
                result_path = os.path.join(data_path, "optimization_result.json")
                with open(result_path, "w") as f:
                    json.dump({
                        "performance_metrics": self.optimization_result.performance_metrics,
                        "validation_score": self.optimization_result.validation_score,
                        "optimized_prompts": self.optimization_result.optimized_prompts,
                        "metadata": self.optimization_result.metadata
                    }, f, indent=2)
            
            # Save optimized module
            if self.dspy_module:
                module_path = os.path.join(data_path, "optimized_module.pkl")
                with open(module_path, "wb") as f:
                    pickle.dump(self.dspy_module, f)
            
            # Save performance metrics
            metrics_path = os.path.join(data_path, "performance_metrics.json")
            with open(metrics_path, "w") as f:
                json.dump(self.performance_metrics, f, indent=2)
            
        except Exception as e:
            logger.error(f"Failed to save optimization state: {str(e)}")
    
    def _load_optimization_state(self):
        """Load optimization state from disk."""
        try:
            data_path = self.optimization_config["optimization_data_path"]
            
            # Load optimization result
            result_path = os.path.join(data_path, "optimization_result.json")
            if os.path.exists(result_path):
                with open(result_path, "r") as f:
                    result_data = json.load(f)
                
                # Create optimization result object (without the module)
                self.optimization_result = OptimizationResult(
                    optimized_module=None,  # Will be loaded separately
                    performance_metrics=result_data["performance_metrics"],
                    training_time=result_data["metadata"].get("training_time", 0.0),
                    validation_score=result_data["validation_score"],
                    optimized_prompts=result_data["optimized_prompts"],
                    metadata=result_data["metadata"]
                )
            
            # Load optimized module
            module_path = os.path.join(data_path, "optimized_module.pkl")
            if os.path.exists(module_path):
                with open(module_path, "rb") as f:
                    self.dspy_module = pickle.load(f)
                
                if self.optimization_result:
                    self.optimization_result.optimized_module = self.dspy_module
            
            # Load performance metrics
            metrics_path = os.path.join(data_path, "performance_metrics.json")
            if os.path.exists(metrics_path):
                with open(metrics_path, "r") as f:
                    saved_metrics = json.load(f)
                    self.performance_metrics.update(saved_metrics)
            
            logger.info(f"Loaded optimization state for agent: {self.name}")
            
        except Exception as e:
            logger.warning(f"Failed to load optimization state: {str(e)}")
    
    async def force_optimization(self) -> OptimizationResult:
        """Force optimization regardless of thresholds."""
        if not self.enable_optimization:
            raise ValueError("Optimization is not enabled for this agent")
        
        await self._trigger_optimization()
        return self.optimization_result
    
    def get_optimization_status(self) -> Dict[str, Any]:
        """Get current optimization status and metrics."""
        return {
            "optimization_enabled": self.enable_optimization,
            "has_optimized_module": self.dspy_module is not None,
            "performance_metrics": self.performance_metrics.copy(),
            "optimization_config": self.optimization_config.copy(),
            "last_optimization": (
                self.optimization_result.metadata.get("timestamp") 
                if self.optimization_result else None
            ),
            "interaction_logs_count": len(self.interaction_logs)
        }
    
    def reset_optimization(self):
        """Reset optimization state and start fresh."""
        self.interaction_logs.clear()
        self.performance_metrics = {
            "total_requests": 0,
            "successful_requests": 0,
            "average_response_time": 0.0,
            "error_rate": 0.0,
            "optimization_score": 0.0
        }
        self.optimization_result = None
        self._last_optimization_request_count = 0
        
        # Recreate DSPy module
        if self.enable_optimization:
            self.dspy_module = self.create_dspy_module()
        
        logger.info(f"Reset optimization state for agent: {self.name}")


# Helper functions for creating optimized agent instructions
def create_optimized_instruction(
    base_instruction: str,
    optimization_result: OptimizationResult
) -> str:
    """Create an optimized instruction based on DSPy results."""
    if not optimization_result or not optimization_result.optimized_prompts:
        return base_instruction
    
    # Extract key optimizations
    optimizations = []
    
    for prompt_type, prompt_content in optimization_result.optimized_prompts.items():
        if prompt_type == "signature":
            optimizations.append(f"Enhanced reasoning: {prompt_content}")
        elif prompt_type == "extended_signature":
            optimizations.append(f"Detailed process: {prompt_content}")
    
    if optimizations:
        enhanced_instruction = f"{base_instruction}\n\nOptimizations based on usage patterns:\n"
        enhanced_instruction += "\n".join(f"- {opt}" for opt in optimizations)
        return enhanced_instruction
    
    return base_instruction


def analyze_optimization_performance(agents: List[EnhancedBaseAgent]) -> Dict[str, Any]:
    """Analyze optimization performance across multiple agents."""
    analysis = {
        "total_agents": len(agents),
        "optimized_agents": 0,
        "average_optimization_score": 0.0,
        "agents_analysis": []
    }
    
    total_score = 0.0
    
    for agent in agents:
        status = agent.get_optimization_status()
        
        agent_analysis = {
            "name": agent.name,
            "optimization_enabled": status["optimization_enabled"],
            "has_optimized_module": status["has_optimized_module"],
            "optimization_score": status["performance_metrics"]["optimization_score"],
            "total_requests": status["performance_metrics"]["total_requests"],
            "error_rate": status["performance_metrics"]["error_rate"]
        }
        
        analysis["agents_analysis"].append(agent_analysis)
        
        if status["has_optimized_module"]:
            analysis["optimized_agents"] += 1
            total_score += status["performance_metrics"]["optimization_score"]
    
    if analysis["optimized_agents"] > 0:
        analysis["average_optimization_score"] = total_score / analysis["optimized_agents"]
    
    return analysis