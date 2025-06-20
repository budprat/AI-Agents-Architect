"""Model constants for ADK-compatible model references.

This module provides standardized model references that work with Google ADK.
"""

from .adk_imports import LiteLlm, ADK_AVAILABLE

# Gemini models (can be used as direct strings in ADK)
MODEL_GEMINI_2_FLASH = "gemini-2.0-flash-latest"
MODEL_GEMINI_1_5_PRO = "gemini-1.5-pro-latest"
MODEL_GEMINI_1_5_FLASH = "gemini-1.5-flash-latest"

# Default model for agents
DEFAULT_MODEL = MODEL_GEMINI_2_FLASH

# Other models (require LiteLlm wrapper in ADK)
# Only create LiteLlm instances if ADK is available
if ADK_AVAILABLE:
    MODEL_GPT_4O = LiteLlm(model="gpt-4o")
    MODEL_GPT_4 = LiteLlm(model="gpt-4")
    MODEL_GPT_35_TURBO = LiteLlm(model="gpt-3.5-turbo")
    MODEL_CLAUDE_3_OPUS = LiteLlm(model="claude-3-opus")
    MODEL_CLAUDE_3_SONNET = LiteLlm(model="claude-3-sonnet")
    MODEL_CLAUDE_3_HAIKU = LiteLlm(model="claude-3-haiku")
else:
    # For development, just use string representations
    MODEL_GPT_4O = "gpt-4o"
    MODEL_GPT_4 = "gpt-4"
    MODEL_GPT_35_TURBO = "gpt-3.5-turbo"
    MODEL_CLAUDE_3_OPUS = "claude-3-opus"
    MODEL_CLAUDE_3_SONNET = "claude-3-sonnet"
    MODEL_CLAUDE_3_HAIKU = "claude-3-haiku"


# Model selection helper
def get_model_for_complexity(complexity: float) -> str:
    """Select appropriate model based on task complexity.
    
    Args:
        complexity: Complexity score from 0.0 to 1.0
        
    Returns:
        Model identifier suitable for ADK
    """
    if complexity > 0.8:
        # High complexity - use most capable model
        return MODEL_GEMINI_1_5_PRO
    elif complexity > 0.5:
        # Medium complexity - use balanced model
        return MODEL_GEMINI_2_FLASH
    else:
        # Low complexity - use fast model
        return MODEL_GEMINI_1_5_FLASH


# Model capabilities metadata
MODEL_CAPABILITIES = {
    MODEL_GEMINI_2_FLASH: {
        "context_window": 32768,
        "supports_tools": True,
        "supports_vision": True,
        "speed": "fast",
        "cost": "low"
    },
    MODEL_GEMINI_1_5_PRO: {
        "context_window": 128000,
        "supports_tools": True,
        "supports_vision": True,
        "speed": "medium",
        "cost": "medium"
    },
    MODEL_GEMINI_1_5_FLASH: {
        "context_window": 32768,
        "supports_tools": True,
        "supports_vision": True,
        "speed": "very_fast",
        "cost": "very_low"
    }
}


# Export all model constants
__all__ = [
    # Gemini models
    'MODEL_GEMINI_2_FLASH',
    'MODEL_GEMINI_1_5_PRO',
    'MODEL_GEMINI_1_5_FLASH',
    
    # Other models
    'MODEL_GPT_4O',
    'MODEL_GPT_4',
    'MODEL_GPT_35_TURBO',
    'MODEL_CLAUDE_3_OPUS',
    'MODEL_CLAUDE_3_SONNET',
    'MODEL_CLAUDE_3_HAIKU',
    
    # Default and helpers
    'DEFAULT_MODEL',
    'get_model_for_complexity',
    'MODEL_CAPABILITIES',
]