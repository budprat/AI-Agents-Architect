#!/usr/bin/env python3
"""
ADK Configuration Management

This module provides ADK-specific configuration utilities and compatibility layer.
Configuration is now unified in settings.py - this module provides ADK-specific
helper functions and validation.
"""

import os
import sys
from pathlib import Path
from typing import Dict, Any, List, Optional

# Import unified settings
from .settings import settings


def load_adk_config() -> Dict[str, Any]:
    """
    Load ADK configuration from unified settings.
    
    Returns:
        Dict: ADK-compatible configuration object
    """
    return settings.get_adk_config()


def validate_adk_environment() -> Dict[str, Any]:
    """
    Validate ADK environment and return status.
    
    Returns:
        Dict containing validation results
    """
    validation_results = {
        "valid": True,
        "errors": [],
        "warnings": [],
        "config": None
    }
    
    try:
        # Load configuration
        config = settings.get_adk_config()
        validation_results["config"] = config
        
        # Check required environment variables
        if not settings.external_api.google_api_key and not settings.google_cloud.credentials_path:
            validation_results["errors"].append("Either GOOGLE_API_KEY or GOOGLE_APPLICATION_CREDENTIALS is required")
            validation_results["valid"] = False
        
        # Check optional but recommended variables
        recommended_vars = {
            "openweathermap_api_key": "Weather agent functionality",
            "google_cloud.project_id": "Google Cloud integration",
            "database.url": "Persistent session storage"
        }
        
        for attr_path, purpose in recommended_vars.items():
            obj = settings
            for attr in attr_path.split('.'):
                obj = getattr(obj, attr, None)
            
            if not obj:
                validation_results["warnings"].append(f"Optional setting {attr_path} not set (needed for: {purpose})")
        
        # Validate agent directory exists
        agents_dir = Path(settings.agent_discovery.agents_directory)
        if not agents_dir.exists():
            validation_results["errors"].append(f"Agents directory not found: {agents_dir}")
            validation_results["valid"] = False
        
        # Check for agent.py files in enabled agents
        for agent_name in settings.agent_discovery.enabled_agents:
            agent_path = agents_dir / agent_name / "agent.py"
            if not agent_path.exists():
                validation_results["warnings"].append(f"No agent.py found for {agent_name} (path: {agent_path})")
        
    except Exception as e:
        validation_results["valid"] = False
        validation_results["errors"].append(f"Configuration validation error: {str(e)}")
    
    return validation_results


def generate_adk_env_file(output_path: str = ".env.adk") -> None:
    """
    Generate environment file template for ADK configuration.
    
    Args:
        output_path: Path to write the environment file
    """
    env_content = """# ADK Configuration Environment Variables
# Copy this file to .env and configure your settings

# ============================================
# REQUIRED SETTINGS
# ============================================

# Google API Key (required unless using service account)
GOOGLE_API_KEY=your_google_api_key_here

# ============================================
# ADK SERVER SETTINGS
# ============================================

# ADK Server host and port
ADK_HOST=0.0.0.0
ADK_PORT=8000

# Number of worker processes
ADK_WORKERS=1

# Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
LOG_LEVEL=INFO

# Session database URL (optional, defaults to memory)
# ADK_SESSION_DB_URL=sqlite:///adk_sessions.db

# Artifact storage backend (memory, file, gcs)
ADK_ARTIFACT_STORAGE=memory

# ============================================
# AGENT SETTINGS
# ============================================

# Default model for agents
AGENT_MODEL=gemini-1.5-flash

# Model parameters
AGENT_TEMPERATURE=0.7
AGENT_MAX_TOKENS=1000

# Agent features
ENABLE_SESSION=true
ENABLE_ARTIFACTS=true
ENABLE_STREAMING=false

# ============================================
# OPTIONAL API KEYS
# ============================================

# OpenWeatherMap API key (for weather agent)
# OPENWEATHERMAP_API_KEY=your_openweathermap_key

# Other model providers
# OPENAI_API_KEY=your_openai_key
# ANTHROPIC_API_KEY=your_anthropic_key

# Google Cloud Project settings
# GOOGLE_CLOUD_PROJECT=your_project_id
# GOOGLE_LOCATION=us-central1
# GOOGLE_APPLICATION_CREDENTIALS=/path/to/service-account.json

# ============================================
# AGENT DISCOVERY
# ============================================

# Directory containing agents
AGENTS_DIRECTORY=agents

# Enabled agents (comma-separated)
ENABLED_AGENTS=calculator,weather,translator,coordinator,router,data-analyst,web_research,vision-analyst,notion,master_architect

# Discovery mode (auto, manual, dynamic)
DISCOVERY_MODE=auto

# ============================================
# PERFORMANCE SETTINGS
# ============================================

# Parallel execution
PARALLEL_EXECUTION=true

# Maximum concurrent tasks
MAX_CONCURRENT_TASKS=10

# Rate limiting (requests per minute)
RATE_LIMIT=100

# Cache TTL (seconds)
CACHE_TTL=3600

# ============================================
# DATABASE SETTINGS (Optional)
# ============================================

# Primary database URL
# DATABASE_URL=postgresql://user:pass@localhost/adk_db

# MongoDB URI
# MONGODB_URI=mongodb://localhost:27017/adk_db

# Redis URL for caching
# REDIS_URL=redis://localhost:6379/0

# ============================================
# SECURITY SETTINGS (Optional)
# ============================================

# Enable authentication
AUTH_ENABLED=false

# Secret key for authentication
# AUTH_SECRET_KEY=your_secret_key_here

# ============================================
# OBSERVABILITY (Optional)
# ============================================

# Langfuse settings
# LANGFUSE_ENABLED=true
# LANGFUSE_PUBLIC_KEY=your_public_key
# LANGFUSE_SECRET_KEY=your_secret_key
# LANGFUSE_HOST=https://cloud.langfuse.com  # or self-hosted URL

# ============================================
# DEPLOYMENT SETTINGS
# ============================================

# Deployment mode (development, staging, production)
DEPLOYMENT_MODE=development

# ============================================
# TOOL SETTINGS
# ============================================

# Enable specific tool categories
ENABLE_WEB_TOOLS=true
ENABLE_DATA_TOOLS=true

# Selenium driver path (for web automation)
# SELENIUM_DRIVER_PATH=/path/to/chromedriver

# ============================================
# EVALUATION SETTINGS
# ============================================

# Enable evaluation metrics
EVALUATION_ENABLED=true

# Paths for metrics and test suites
METRICS_EXPORT_PATH=./metrics
TEST_SUITE_PATH=./tests/test_suites
"""
    
    with open(output_path, 'w') as f:
        f.write(env_content)
    
    print(f"ADK environment template written to: {output_path}")


# Backward compatibility - expose ADK config classes for imports
from .settings import (
    ADKServerSettings as ADKServerConfig,
    AgentSettings as ADKAgentConfig,
    ExternalAPISettings as ADKEnvironmentConfig
)

# Create a compatibility class that mimics the old ADKConfig structure
class ADKConfig:
    """ADK configuration compatibility wrapper."""
    
    def __init__(self):
        self.server = settings.adk_server
        self.agent = settings.agent
        self.environment = settings.external_api
        self.agents_directory = settings.agent_discovery.agents_directory
        self.enabled_agents = settings.agent_discovery.enabled_agents
        self.discovery_mode = settings.agent_discovery.discovery_mode
        self.parallel_execution = settings.agent_discovery.parallel_execution
        self.max_concurrent_tasks = settings.agent_discovery.max_concurrent_tasks


if __name__ == "__main__":
    # Validate current environment
    results = validate_adk_environment()
    
    print("ADK Environment Validation Results:")
    print("=" * 50)
    print(f"Valid: {results['valid']}")
    
    if results['errors']:
        print("\nErrors:")
        for error in results['errors']:
            print(f"  ❌ {error}")
    
    if results['warnings']:
        print("\nWarnings:")
        for warning in results['warnings']:
            print(f"  ⚠️  {warning}")
    
    if results['valid']:
        print("\n✅ ADK environment is ready!")
        config = results['config']
        print(f"   Server: {config['server']['host']}:{config['server']['port']}")
        print(f"   Agents: {', '.join(config['enabled_agents'])}")
    else:
        print("\n❌ ADK environment needs configuration")
        print("   Run: python config/adk_config.py --generate-env")
    
    # Generate environment file if requested
    if len(sys.argv) > 1 and sys.argv[1] == "--generate-env":
        generate_adk_env_file()