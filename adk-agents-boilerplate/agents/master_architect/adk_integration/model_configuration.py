"""Enhanced model configuration for ADK agents.

This module provides intelligent model selection based on agent capabilities,
task complexity, and performance requirements.
"""

import os
import logging
from typing import Dict, Any, Optional, Union
from datetime import datetime

from .adk_imports import LiteLlm, ADK_AVAILABLE
from .model_constants import (
    MODEL_GEMINI_2_FLASH,
    MODEL_GEMINI_1_5_PRO,
    MODEL_GEMINI_1_5_FLASH,
    MODEL_GPT_4O,
    MODEL_GPT_4,
    MODEL_CLAUDE_3_OPUS,
    MODEL_CLAUDE_3_SONNET,
    DEFAULT_MODEL
)

logger = logging.getLogger(__name__)


class ModelConfiguration:
    """Advanced model configuration system for ADK agents."""
    
    def __init__(self):
        """Initialize model configuration."""
        self.model_registry = self._initialize_models()
        self.usage_stats = {}
        self.performance_cache = {}
        
    def _initialize_models(self) -> Dict[str, Dict[str, Any]]:
        """Initialize model registry with capabilities and metadata."""
        registry = {
            # Gemini Models (Direct ADK Support)
            "gemini-2.0-flash-latest": {
                "name": "Gemini 2.0 Flash",
                "provider": "google",
                "direct_adk": True,
                "capabilities": {
                    "context_window": 32768,
                    "supports_tools": True,
                    "supports_vision": True,
                    "supports_streaming": True,
                    "max_output_tokens": 8192
                },
                "performance": {
                    "speed": "fast",
                    "cost_per_1k_tokens": 0.00035,
                    "latency_ms": 150
                },
                "best_for": ["real-time", "chat", "general", "tools"]
            },
            
            "gemini-1.5-pro-latest": {
                "name": "Gemini 1.5 Pro",
                "provider": "google",
                "direct_adk": True,
                "capabilities": {
                    "context_window": 2097152,  # 2M tokens
                    "supports_tools": True,
                    "supports_vision": True,
                    "supports_streaming": True,
                    "max_output_tokens": 8192
                },
                "performance": {
                    "speed": "medium",
                    "cost_per_1k_tokens": 0.00125,
                    "latency_ms": 500
                },
                "best_for": ["complex", "analysis", "long-context", "research"]
            },
            
            "gemini-1.5-flash-latest": {
                "name": "Gemini 1.5 Flash",
                "provider": "google",
                "direct_adk": True,
                "capabilities": {
                    "context_window": 1048576,  # 1M tokens
                    "supports_tools": True,
                    "supports_vision": True,
                    "supports_streaming": True,
                    "max_output_tokens": 8192
                },
                "performance": {
                    "speed": "very_fast",
                    "cost_per_1k_tokens": 0.00015,
                    "latency_ms": 100
                },
                "best_for": ["quick", "simple", "high-volume", "streaming"]
            },
            
            # OpenAI Models (Via LiteLlm)
            "gpt-4o": {
                "name": "GPT-4 Optimized",
                "provider": "openai",
                "direct_adk": False,
                "capabilities": {
                    "context_window": 128000,
                    "supports_tools": True,
                    "supports_vision": True,
                    "supports_streaming": True,
                    "max_output_tokens": 4096
                },
                "performance": {
                    "speed": "fast",
                    "cost_per_1k_tokens": 0.005,
                    "latency_ms": 300
                },
                "best_for": ["reasoning", "code", "analysis", "creative"]
            },
            
            "gpt-4": {
                "name": "GPT-4",
                "provider": "openai",
                "direct_adk": False,
                "capabilities": {
                    "context_window": 8192,
                    "supports_tools": True,
                    "supports_vision": False,
                    "supports_streaming": True,
                    "max_output_tokens": 4096
                },
                "performance": {
                    "speed": "slow",
                    "cost_per_1k_tokens": 0.03,
                    "latency_ms": 800
                },
                "best_for": ["complex-reasoning", "accuracy", "nuanced"]
            },
            
            # Anthropic Models (Via LiteLlm)
            "claude-3-opus": {
                "name": "Claude 3 Opus",
                "provider": "anthropic",
                "direct_adk": False,
                "capabilities": {
                    "context_window": 200000,
                    "supports_tools": True,
                    "supports_vision": True,
                    "supports_streaming": True,
                    "max_output_tokens": 4096
                },
                "performance": {
                    "speed": "medium",
                    "cost_per_1k_tokens": 0.015,
                    "latency_ms": 600
                },
                "best_for": ["analysis", "writing", "reasoning", "safety"]
            },
            
            "claude-3-sonnet": {
                "name": "Claude 3 Sonnet",
                "provider": "anthropic",
                "direct_adk": False,
                "capabilities": {
                    "context_window": 200000,
                    "supports_tools": True,
                    "supports_vision": True,
                    "supports_streaming": True,
                    "max_output_tokens": 4096
                },
                "performance": {
                    "speed": "fast",
                    "cost_per_1k_tokens": 0.003,
                    "latency_ms": 400
                },
                "best_for": ["balanced", "general", "code", "chat"]
            }
        }
        
        return registry
    
    def get_model_for_agent(self, agent_name: str, agent_category: str, 
                           task_complexity: float = 0.5) -> Union[str, Any]:
        """Select optimal model for an agent based on various factors.
        
        Args:
            agent_name: Name of the agent
            agent_category: Category of the agent
            task_complexity: Complexity score (0.0 to 1.0)
            
        Returns:
            Model identifier or LiteLlm instance for ADK
        """
        # Category-based model preferences
        category_preferences = {
            "planning": ["gemini-1.5-pro-latest", "gpt-4o"],
            "execution": ["gemini-2.0-flash-latest", "gemini-1.5-flash-latest"],
            "reasoning": ["gemini-1.5-pro-latest", "claude-3-opus", "gpt-4"],
            "memory": ["gemini-1.5-pro-latest", "claude-3-sonnet"],
            "decision": ["gemini-1.5-pro-latest", "claude-3-opus"],
            "monitoring": ["gemini-1.5-flash-latest", "gemini-2.0-flash-latest"],
            "security": ["claude-3-opus", "gemini-1.5-pro-latest"],
            "interface": ["claude-3-sonnet", "gpt-4o"],
            "learning": ["gemini-1.5-pro-latest", "claude-3-sonnet"],
            "optimization": ["gemini-2.0-flash-latest", "gpt-4o"],
            "collaboration": ["gpt-4o", "claude-3-sonnet"],
            "default": ["gemini-2.0-flash-latest"]
        }
        
        # Get preferred models for category
        preferred_models = category_preferences.get(
            agent_category.lower(), 
            category_preferences["default"]
        )
        
        # Adjust based on complexity
        if task_complexity > 0.8:
            # High complexity - use most capable models
            high_complexity_models = ["gemini-1.5-pro-latest", "gpt-4", "claude-3-opus"]
            preferred_models = [m for m in high_complexity_models if m in self.model_registry]
        elif task_complexity < 0.3:
            # Low complexity - use fast models
            fast_models = ["gemini-1.5-flash-latest", "gemini-2.0-flash-latest"]
            preferred_models = [m for m in fast_models if m in self.model_registry]
        
        # Select first available model
        selected_model = None
        for model_id in preferred_models:
            if model_id in self.model_registry:
                selected_model = model_id
                break
        
        # Fallback to default
        if not selected_model:
            selected_model = DEFAULT_MODEL
        
        # Return appropriate format for ADK
        if ADK_AVAILABLE:
            model_info = self.model_registry.get(selected_model, {})
            if model_info.get("direct_adk", False):
                # Direct ADK support - return string
                return selected_model
            else:
                # Requires LiteLlm wrapper
                return LiteLlm(model=selected_model)
        else:
            # Development mode - return string
            return selected_model
    
    def get_model_info(self, model_id: str) -> Dict[str, Any]:
        """Get detailed information about a model.
        
        Args:
            model_id: Model identifier (string or LiteLlm object)
            
        Returns:
            Dictionary with model information
        """
        # Handle LiteLlm objects
        if hasattr(model_id, 'model'):
            model_id = model_id.model
        elif "model=" in str(model_id) and "llm_client=" in str(model_id):
            # Extract model from LiteLlm string representation
            model_str = str(model_id)
            if "model='" in model_str:
                start = model_str.find("model='") + 7
                end = model_str.find("'", start)
                model_id = model_str[start:end]
        
        return self.model_registry.get(str(model_id), {})
    
    def track_usage(self, agent_name: str, model_id: str, 
                   tokens_used: int, latency_ms: float):
        """Track model usage for optimization.
        
        Args:
            agent_name: Name of the agent
            model_id: Model identifier used
            tokens_used: Number of tokens consumed
            latency_ms: Response latency in milliseconds
        """
        key = f"{agent_name}:{model_id}"
        
        if key not in self.usage_stats:
            self.usage_stats[key] = {
                "total_calls": 0,
                "total_tokens": 0,
                "total_latency_ms": 0,
                "avg_latency_ms": 0,
                "last_used": None
            }
        
        stats = self.usage_stats[key]
        stats["total_calls"] += 1
        stats["total_tokens"] += tokens_used
        stats["total_latency_ms"] += latency_ms
        stats["avg_latency_ms"] = stats["total_latency_ms"] / stats["total_calls"]
        stats["last_used"] = datetime.now().isoformat()
        
        # Log if latency is unusually high
        model_info = self.get_model_info(model_id)
        expected_latency = model_info.get("performance", {}).get("latency_ms", 500)
        if latency_ms > expected_latency * 2:
            logger.warning(
                f"High latency detected for {agent_name} using {model_id}: "
                f"{latency_ms}ms (expected ~{expected_latency}ms)"
            )
    
    def get_usage_report(self) -> Dict[str, Any]:
        """Get comprehensive usage report.
        
        Returns:
            Dictionary with usage statistics
        """
        report = {
            "total_agents": len(set(k.split(":")[0] for k in self.usage_stats.keys())),
            "total_models_used": len(set(k.split(":")[1] for k in self.usage_stats.keys())),
            "usage_by_agent": {},
            "usage_by_model": {},
            "recommendations": []
        }
        
        # Aggregate by agent
        for key, stats in self.usage_stats.items():
            agent_name, model_id = key.split(":")
            
            if agent_name not in report["usage_by_agent"]:
                report["usage_by_agent"][agent_name] = []
            
            report["usage_by_agent"][agent_name].append({
                "model": model_id,
                "calls": stats["total_calls"],
                "avg_latency_ms": stats["avg_latency_ms"],
                "total_tokens": stats["total_tokens"]
            })
            
            if model_id not in report["usage_by_model"]:
                report["usage_by_model"][model_id] = {
                    "total_calls": 0,
                    "total_tokens": 0,
                    "agents_using": []
                }
            
            report["usage_by_model"][model_id]["total_calls"] += stats["total_calls"]
            report["usage_by_model"][model_id]["total_tokens"] += stats["total_tokens"]
            report["usage_by_model"][model_id]["agents_using"].append(agent_name)
        
        # Generate recommendations
        for agent_name, models in report["usage_by_agent"].items():
            # Check if agent is using expensive models for simple tasks
            for model_data in models:
                model_info = self.get_model_info(model_data["model"])
                if (model_data["avg_latency_ms"] < 100 and 
                    model_info.get("performance", {}).get("cost_per_1k_tokens", 0) > 0.01):
                    report["recommendations"].append(
                        f"Consider using a faster/cheaper model for {agent_name} "
                        f"(currently using {model_data['model']})"
                    )
        
        return report
    
    def optimize_model_selection(self, agent_name: str, 
                               requirements: Dict[str, Any]) -> str:
        """Optimize model selection based on requirements.
        
        Args:
            agent_name: Name of the agent
            requirements: Dictionary with requirements like:
                - max_latency_ms: Maximum acceptable latency
                - max_cost_per_call: Maximum cost per call
                - min_context_window: Minimum context window needed
                - needs_vision: Whether vision support is required
                - needs_tools: Whether tool support is required
                
        Returns:
            Optimal model identifier
        """
        candidates = []
        
        for model_id, info in self.model_registry.items():
            caps = info["capabilities"]
            perf = info["performance"]
            
            # Check requirements
            if requirements.get("needs_vision") and not caps.get("supports_vision"):
                continue
            if requirements.get("needs_tools") and not caps.get("supports_tools"):
                continue
            if requirements.get("min_context_window", 0) > caps.get("context_window", 0):
                continue
            if requirements.get("max_latency_ms", float('inf')) < perf.get("latency_ms", 0):
                continue
            
            # Calculate score
            score = 0
            
            # Prefer lower cost
            cost = perf.get("cost_per_1k_tokens", 1.0)
            score += (1.0 - cost) * 10
            
            # Prefer lower latency
            latency = perf.get("latency_ms", 1000) / 1000.0
            score += (1.0 - latency) * 5
            
            # Bonus for direct ADK support
            if info.get("direct_adk"):
                score += 3
            
            candidates.append((model_id, score))
        
        # Sort by score and return best
        candidates.sort(key=lambda x: x[1], reverse=True)
        
        if candidates:
            selected = candidates[0][0]
            logger.info(f"Optimized model selection for {agent_name}: {selected}")
            return selected
        
        return DEFAULT_MODEL


# Global model configuration instance
model_config = ModelConfiguration()


# Helper functions for easy access
def get_model_for_agent(agent_name: str, agent_category: str, 
                       task_complexity: float = 0.5) -> Union[str, Any]:
    """Select optimal model for an agent."""
    return model_config.get_model_for_agent(agent_name, agent_category, task_complexity)


def optimize_model_selection(agent_name: str, requirements: Dict[str, Any]) -> str:
    """Optimize model selection based on requirements."""
    return model_config.optimize_model_selection(agent_name, requirements)


def track_model_usage(agent_name: str, model_id: str, 
                     tokens_used: int, latency_ms: float):
    """Track model usage for optimization."""
    model_config.track_usage(agent_name, model_id, tokens_used, latency_ms)


def get_usage_report() -> Dict[str, Any]:
    """Get comprehensive usage report."""
    return model_config.get_usage_report()


# Export key functions
__all__ = [
    'ModelConfiguration',
    'model_config',
    'get_model_for_agent',
    'optimize_model_selection',
    'track_model_usage',
    'get_usage_report'
]