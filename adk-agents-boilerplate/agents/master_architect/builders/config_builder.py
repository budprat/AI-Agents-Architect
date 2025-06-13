"""Configuration builder for generated agents."""

from typing import Dict, Any
from agents.master_architect.models import AgentDesignSpec
import json


class ConfigBuilder:
    """Generates configuration files for agents."""
    
    def generate_config(self, spec: AgentDesignSpec) -> str:
        """Generate configuration code for the agent."""
        config = self._build_config_dict(spec)
        
        return f"""\"\"\"Configuration for {spec.display_name}.\"\"\"

AGENT_CONFIG = {json.dumps(config, indent=4)}

# Model configuration
MODEL_CONFIG = {{
    "model": "{spec.model_preference}",
    "temperature": {spec.temperature},
    "max_tokens": {spec.max_tokens if spec.max_tokens else "None"},
    "top_p": 0.9,
    "frequency_penalty": 0.0,
    "presence_penalty": 0.0
}}

# Safety configuration  
SAFETY_CONFIG = {{
    "bias_detection": {str(spec.bias_detection).lower()},
    "content_filtering": True,
    "pii_detection": True,
    "max_retries": 3,
    "timeout": 30
}}

# Output configuration
OUTPUT_CONFIG = {{
    "format": "{spec.output_format}",
    "streaming": False,
    "include_metadata": True
}}

# Module configuration
MODULE_CONFIG = {{
    "enabled_modules": {json.dumps(spec.selected_modules)},
    "module_settings": {{
        "memory": {{
            "max_conversation_length": 100,
            "entity_limit": 500
        }},
        "analytics": {{
            "track_performance": True,
            "report_interval": 3600
        }},
        "security": {{
            "rate_limit": 100,
            "require_auth": False
        }}
    }}
}}
"""
    
    def _build_config_dict(self, spec: AgentDesignSpec) -> Dict[str, Any]:
        """Build configuration dictionary."""
        return {
            "agent": {
                "name": spec.name,
                "display_name": spec.display_name,
                "version": "1.0.0",
                "description": spec.description,
                "domain": spec.domain,
                "purpose": spec.purpose
            },
            "behavior": {
                "emotional_tone": spec.emotional_tone,
                "bias_detection": spec.bias_detection,
                "ethical_guidelines": spec.ethical_guidelines,
                "safety_boundaries": spec.safety_boundaries
            },
            "capabilities": {
                "core_tasks": spec.core_tasks,
                "input_types": spec.input_types,
                "selected_modules": spec.selected_modules
            },
            "pipeline": {
                "logic_flow": spec.logic_flow,
                "decision_rules": spec.decision_rules
            },
            "deployment": {
                "model": spec.model_preference,
                "temperature": spec.temperature,
                "max_tokens": spec.max_tokens,
                "output_format": spec.output_format
            }
        }