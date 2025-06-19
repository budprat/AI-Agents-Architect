"""Configuration module for ADK Agents Boilerplate."""

from .settings import settings, Settings

# Export ADK compatibility functions
from .adk_config import (
    load_adk_config,
    validate_adk_environment,
    generate_adk_env_file,
    ADKConfig
)

__all__ = [
    'settings',
    'Settings',
    'load_adk_config',
    'validate_adk_environment', 
    'generate_adk_env_file',
    'ADKConfig'
]