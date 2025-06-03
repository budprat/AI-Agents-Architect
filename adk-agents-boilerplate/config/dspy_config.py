"""
DSPy configuration for ADK agents.
Provides centralized configuration for DSPy optimization across all agents.
"""

import os
from typing import Dict, Any, Optional
from dataclasses import dataclass
from enum import Enum


class OptimizationMethod(Enum):
    """Available DSPy optimization methods."""
    BOOTSTRAP_FEW_SHOT = "bootstrap"
    MIPRO = "mipro"
    BAYESIAN = "bayesian"
    COPRO = "copro"


class ModelProvider(Enum):
    """Supported language model providers."""
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    COHERE = "cohere"
    HUGGINGFACE = "huggingface"
    LOCAL = "local"


@dataclass
class DSPyModelConfig:
    """Configuration for DSPy language models."""
    provider: ModelProvider
    model_name: str
    api_key: Optional[str] = None
    max_tokens: int = 1000
    temperature: float = 0.1
    timeout: int = 30
    base_url: Optional[str] = None  # For custom endpoints
    
    def to_dspy_lm(self):
        """Convert to DSPy language model instance."""
        import dspy
        
        if self.provider == ModelProvider.OPENAI:
            return dspy.OpenAI(
                model=self.model_name,
                api_key=self.api_key or os.getenv("OPENAI_API_KEY"),
                max_tokens=self.max_tokens,
                temperature=self.temperature,
                timeout=self.timeout
            )
        elif self.provider == ModelProvider.ANTHROPIC:
            return dspy.Claude(
                model=self.model_name,
                api_key=self.api_key or os.getenv("ANTHROPIC_API_KEY"),
                max_tokens=self.max_tokens,
                temperature=self.temperature
            )
        elif self.provider == ModelProvider.COHERE:
            return dspy.Cohere(
                model=self.model_name,
                api_key=self.api_key or os.getenv("COHERE_API_KEY"),
                max_tokens=self.max_tokens,
                temperature=self.temperature
            )
        elif self.provider == ModelProvider.HUGGINGFACE:
            return dspy.HFTransformers(
                model=self.model_name,
                max_tokens=self.max_tokens,
                temperature=self.temperature
            )
        else:
            raise ValueError(f"Unsupported provider: {self.provider}")


@dataclass
class AgentOptimizationConfig:
    """Optimization configuration for a specific agent type."""
    agent_type: str
    enabled: bool = True
    optimization_method: OptimizationMethod = OptimizationMethod.BOOTSTRAP_FEW_SHOT
    optimization_interval: int = 100  # Requests between optimizations
    min_examples_for_optimization: int = 20
    max_examples_per_optimization: int = 200
    optimization_timeout: int = 300  # Seconds
    save_optimization_data: bool = True
    auto_deploy_threshold: float = 0.1  # Minimum improvement to auto-deploy
    
    # Bootstrap Few-Shot specific
    max_bootstrapped_demos: int = 8
    max_labeled_demos: int = 16
    teacher_temperature: float = 0.1
    
    # MIPRO specific
    num_threads: int = 4
    init_temperature: float = 0.5
    
    # Bayesian specific
    views: list = None
    
    def __post_init__(self):
        if self.views is None:
            self.views = ["accuracy", "efficiency"]


class DSPyConfig:
    """Main DSPy configuration class."""
    
    def __init__(self, config_file: Optional[str] = None):
        """Initialize DSPy configuration."""
        self.config_file = config_file
        self._load_config()
    
    def _load_config(self):
        """Load configuration from environment variables and files."""
        
        # Default model configurations
        self.models = {
            "primary": DSPyModelConfig(
                provider=ModelProvider(os.getenv("DSPY_PRIMARY_PROVIDER", "openai")),
                model_name=os.getenv("DSPY_PRIMARY_MODEL", "gpt-3.5-turbo"),
                max_tokens=int(os.getenv("DSPY_MAX_TOKENS", "1000")),
                temperature=float(os.getenv("DSPY_TEMPERATURE", "0.1"))
            ),
            "teacher": DSPyModelConfig(
                provider=ModelProvider(os.getenv("DSPY_TEACHER_PROVIDER", "openai")),
                model_name=os.getenv("DSPY_TEACHER_MODEL", "gpt-4"),
                max_tokens=int(os.getenv("DSPY_TEACHER_MAX_TOKENS", "2000")),
                temperature=float(os.getenv("DSPY_TEACHER_TEMPERATURE", "0.1"))
            ),
            "evaluator": DSPyModelConfig(
                provider=ModelProvider(os.getenv("DSPY_EVAL_PROVIDER", "openai")),
                model_name=os.getenv("DSPY_EVAL_MODEL", "gpt-3.5-turbo"),
                max_tokens=int(os.getenv("DSPY_EVAL_MAX_TOKENS", "500")),
                temperature=float(os.getenv("DSPY_EVAL_TEMPERATURE", "0.0"))
            )
        }
        
        # Agent-specific configurations
        self.agent_configs = {
            "calculator": AgentOptimizationConfig(
                agent_type="calculator",
                optimization_interval=50,  # More frequent for math
                min_examples_for_optimization=15,
                max_bootstrapped_demos=12,
                optimization_method=OptimizationMethod.BOOTSTRAP_FEW_SHOT
            ),
            "weather": AgentOptimizationConfig(
                agent_type="weather",
                optimization_interval=75,
                min_examples_for_optimization=20,
                optimization_method=OptimizationMethod.MIPRO
            ),
            "translator": AgentOptimizationConfig(
                agent_type="translator",
                optimization_interval=60,
                min_examples_for_optimization=25,
                max_bootstrapped_demos=15,
                optimization_method=OptimizationMethod.BOOTSTRAP_FEW_SHOT
            ),
            "coordinator": AgentOptimizationConfig(
                agent_type="coordinator",
                optimization_interval=100,
                min_examples_for_optimization=30,
                optimization_method=OptimizationMethod.BAYESIAN
            )
        }
        
        # Global settings
        self.global_settings = {
            "optimization_data_path": os.getenv("DSPY_DATA_PATH", "./optimization_data"),
            "enable_caching": bool(os.getenv("DSPY_ENABLE_CACHING", "true").lower() == "true"),
            "cache_ttl": int(os.getenv("DSPY_CACHE_TTL", "3600")),  # 1 hour
            "max_concurrent_optimizations": int(os.getenv("DSPY_MAX_CONCURRENT", "2")),
            "log_level": os.getenv("DSPY_LOG_LEVEL", "INFO"),
            "metrics_collection": bool(os.getenv("DSPY_COLLECT_METRICS", "true").lower() == "true"),
            "backup_optimization_data": bool(os.getenv("DSPY_BACKUP_DATA", "true").lower() == "true")
        }
        
        # Performance settings
        self.performance_settings = {
            "batch_size": int(os.getenv("DSPY_BATCH_SIZE", "10")),
            "max_retries": int(os.getenv("DSPY_MAX_RETRIES", "3")),
            "retry_delay": float(os.getenv("DSPY_RETRY_DELAY", "1.0")),
            "evaluation_timeout": int(os.getenv("DSPY_EVAL_TIMEOUT", "300")),
            "optimization_memory_limit": int(os.getenv("DSPY_MEMORY_LIMIT", "2048"))  # MB
        }
    
    def get_model_config(self, model_type: str = "primary") -> DSPyModelConfig:
        """Get model configuration by type."""
        return self.models.get(model_type, self.models["primary"])
    
    def get_agent_config(self, agent_type: str) -> AgentOptimizationConfig:
        """Get optimization configuration for an agent type."""
        return self.agent_configs.get(agent_type, AgentOptimizationConfig(agent_type=agent_type))
    
    def configure_dspy(self):
        """Configure DSPy with the loaded settings."""
        import dspy
        
        # Set primary language model
        primary_lm = self.get_model_config("primary").to_dspy_lm()
        dspy.settings.configure(lm=primary_lm)
        
        # Configure caching if enabled
        if self.global_settings["enable_caching"]:
            # DSPy caching configuration would go here
            pass
    
    def update_agent_config(self, agent_type: str, **kwargs):
        """Update configuration for a specific agent type."""
        if agent_type not in self.agent_configs:
            self.agent_configs[agent_type] = AgentOptimizationConfig(agent_type=agent_type)
        
        config = self.agent_configs[agent_type]
        for key, value in kwargs.items():
            if hasattr(config, key):
                setattr(config, key, value)
    
    def validate_config(self) -> bool:
        """Validate the current configuration."""
        try:
            # Check model configurations
            for model_type, model_config in self.models.items():
                if model_config.provider == ModelProvider.OPENAI and not model_config.api_key and not os.getenv("OPENAI_API_KEY"):
                    raise ValueError(f"OpenAI API key required for {model_type} model")
                
                if model_config.provider == ModelProvider.ANTHROPIC and not model_config.api_key and not os.getenv("ANTHROPIC_API_KEY"):
                    raise ValueError(f"Anthropic API key required for {model_type} model")
            
            # Check data paths
            data_path = self.global_settings["optimization_data_path"]
            os.makedirs(data_path, exist_ok=True)
            
            # Validate agent configurations
            for agent_type, config in self.agent_configs.items():
                if config.min_examples_for_optimization <= 0:
                    raise ValueError(f"Invalid min_examples_for_optimization for {agent_type}")
                
                if config.optimization_interval <= 0:
                    raise ValueError(f"Invalid optimization_interval for {agent_type}")
            
            return True
            
        except Exception as e:
            print(f"Configuration validation failed: {str(e)}")
            return False
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert configuration to dictionary format."""
        return {
            "models": {k: {
                "provider": v.provider.value,
                "model_name": v.model_name,
                "max_tokens": v.max_tokens,
                "temperature": v.temperature,
                "timeout": v.timeout
            } for k, v in self.models.items()},
            "agent_configs": {k: {
                "agent_type": v.agent_type,
                "enabled": v.enabled,
                "optimization_method": v.optimization_method.value,
                "optimization_interval": v.optimization_interval,
                "min_examples_for_optimization": v.min_examples_for_optimization,
                "auto_deploy_threshold": v.auto_deploy_threshold
            } for k, v in self.agent_configs.items()},
            "global_settings": self.global_settings.copy(),
            "performance_settings": self.performance_settings.copy()
        }
    
    def save_config(self, file_path: str):
        """Save configuration to file."""
        import json
        with open(file_path, 'w') as f:
            json.dump(self.to_dict(), f, indent=2)
    
    @classmethod
    def load_from_file(cls, file_path: str) -> 'DSPyConfig':
        """Load configuration from file."""
        config = cls()
        # Implementation would load from JSON file
        return config


# Default configuration instance
default_config = DSPyConfig()


def get_dspy_config() -> DSPyConfig:
    """Get the default DSPy configuration."""
    return default_config


def configure_dspy_for_production():
    """Configure DSPy for production environment."""
    config = get_dspy_config()
    
    # Production-specific settings
    config.global_settings.update({
        "enable_caching": True,
        "cache_ttl": 7200,  # 2 hours
        "max_concurrent_optimizations": 1,  # Conservative for production
        "log_level": "WARNING",
        "backup_optimization_data": True
    })
    
    # Use more conservative optimization settings
    for agent_config in config.agent_configs.values():
        agent_config.optimization_interval *= 2  # Less frequent optimization
        agent_config.auto_deploy_threshold = 0.15  # Higher threshold for auto-deploy
    
    config.configure_dspy()
    return config


def configure_dspy_for_development():
    """Configure DSPy for development environment."""
    config = get_dspy_config()
    
    # Development-specific settings
    config.global_settings.update({
        "enable_caching": False,  # Disable caching for development
        "max_concurrent_optimizations": 4,
        "log_level": "DEBUG",
        "backup_optimization_data": False
    })
    
    # Use more aggressive optimization for faster iteration
    for agent_config in config.agent_configs.values():
        agent_config.optimization_interval = max(10, agent_config.optimization_interval // 2)
        agent_config.min_examples_for_optimization = max(5, agent_config.min_examples_for_optimization // 2)
        agent_config.auto_deploy_threshold = 0.05  # Lower threshold for development
    
    config.configure_dspy()
    return config


# Example usage and configuration templates
CONFIGURATION_EXAMPLES = {
    "production": {
        "description": "Production-ready configuration with conservative settings",
        "models": {
            "primary": ("openai", "gpt-3.5-turbo"),
            "teacher": ("openai", "gpt-4"),
            "evaluator": ("openai", "gpt-3.5-turbo")
        },
        "optimization_frequency": "conservative",
        "auto_deploy": False
    },
    "development": {
        "description": "Development configuration for rapid iteration",
        "models": {
            "primary": ("openai", "gpt-3.5-turbo"),
            "teacher": ("openai", "gpt-3.5-turbo"),  # Use cheaper model for dev
            "evaluator": ("openai", "gpt-3.5-turbo")
        },
        "optimization_frequency": "aggressive", 
        "auto_deploy": True
    },
    "budget_conscious": {
        "description": "Cost-optimized configuration using cheaper models",
        "models": {
            "primary": ("openai", "gpt-3.5-turbo"),
            "teacher": ("openai", "gpt-3.5-turbo"),
            "evaluator": ("openai", "gpt-3.5-turbo")
        },
        "optimization_frequency": "minimal",
        "auto_deploy": False
    }
}