#!/usr/bin/env python3
"""
ADK Configuration Management

This module handles configuration for Google ADK api_server integration.
Provides settings, validation, and environment setup for ADK compatibility.
"""

import os
import sys
from pathlib import Path
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field, validator
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class ADKServerConfig(BaseModel):
    """Configuration for ADK API Server"""
    
    host: str = Field(default="0.0.0.0", description="Host to bind ADK server")
    port: int = Field(default=8000, description="Port for ADK server")
    workers: int = Field(default=1, description="Number of worker processes")
    session_db_url: Optional[str] = Field(default=None, description="Session database URL")
    artifact_storage: str = Field(default="memory", description="Artifact storage backend")
    log_level: str = Field(default="INFO", description="Logging level")
    
    @validator('port')
    def validate_port(cls, v):
        if not 1 <= v <= 65535:
            raise ValueError('Port must be between 1 and 65535')
        return v
    
    @validator('log_level')
    def validate_log_level(cls, v):
        valid_levels = ['DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL']
        if v.upper() not in valid_levels:
            raise ValueError(f'Log level must be one of {valid_levels}')
        return v.upper()


class ADKAgentConfig(BaseModel):
    """Configuration for individual ADK agents"""
    
    model: str = Field(default="gemini-1.5-flash", description="Model to use")
    api_key: Optional[str] = Field(default=None, description="API key for the model")
    temperature: float = Field(default=0.7, description="Model temperature")
    max_tokens: int = Field(default=1000, description="Maximum tokens")
    enable_session: bool = Field(default=True, description="Enable session management")
    enable_artifacts: bool = Field(default=True, description="Enable artifact support")
    enable_streaming: bool = Field(default=False, description="Enable streaming responses")
    
    @validator('temperature')
    def validate_temperature(cls, v):
        if not 0.0 <= v <= 2.0:
            raise ValueError('Temperature must be between 0.0 and 2.0')
        return v
    
    @validator('max_tokens')
    def validate_max_tokens(cls, v):
        if v <= 0:
            raise ValueError('Max tokens must be positive')
        return v


class ADKEnvironmentConfig(BaseModel):
    """Environment configuration for ADK setup"""
    
    google_api_key: Optional[str] = Field(default=None, description="Google API key")
    openweathermap_api_key: Optional[str] = Field(default=None, description="OpenWeatherMap API key")
    google_project_id: Optional[str] = Field(default=None, description="Google Cloud Project ID")
    google_location: str = Field(default="us-central1", description="Google Cloud location")
    
    # Database settings
    database_url: Optional[str] = Field(default=None, description="Database URL for persistence")
    redis_url: Optional[str] = Field(default=None, description="Redis URL for caching")
    
    # Security settings
    auth_enabled: bool = Field(default=False, description="Enable authentication")
    auth_secret_key: Optional[str] = Field(default=None, description="Secret key for authentication")
    
    # Performance settings
    rate_limit: int = Field(default=100, description="Rate limit per minute")
    cache_ttl: int = Field(default=3600, description="Cache TTL in seconds")


class ADKConfig(BaseModel):
    """Complete ADK configuration"""
    
    server: ADKServerConfig = Field(default_factory=ADKServerConfig)
    agent: ADKAgentConfig = Field(default_factory=ADKAgentConfig)
    environment: ADKEnvironmentConfig = Field(default_factory=ADKEnvironmentConfig)
    
    # Agent discovery settings
    agents_directory: str = Field(default="agents", description="Directory containing agents")
    enabled_agents: List[str] = Field(default_factory=lambda: [
        "calculator", "weather", "translator", "coordinator", 
        "router", "data_analysis", "web_research", "vision", "notion"
    ], description="List of enabled agents")
    
    # Advanced settings
    discovery_mode: str = Field(default="auto", description="Agent discovery mode")
    parallel_execution: bool = Field(default=True, description="Enable parallel agent execution")
    max_concurrent_tasks: int = Field(default=10, description="Maximum concurrent tasks")
    
    @validator('discovery_mode')
    def validate_discovery_mode(cls, v):
        valid_modes = ['auto', 'manual', 'dynamic']
        if v not in valid_modes:
            raise ValueError(f'Discovery mode must be one of {valid_modes}')
        return v


def load_adk_config() -> ADKConfig:
    """
    Load ADK configuration from environment variables and defaults.
    
    Returns:
        ADKConfig: Complete configuration object
    """
    # Server configuration
    server_config = ADKServerConfig(
        host=os.getenv("ADK_HOST", "0.0.0.0"),
        port=int(os.getenv("ADK_PORT", "8000")),
        workers=int(os.getenv("ADK_WORKERS", "1")),
        session_db_url=os.getenv("ADK_SESSION_DB_URL"),
        artifact_storage=os.getenv("ADK_ARTIFACT_STORAGE", "memory"),
        log_level=os.getenv("ADK_LOG_LEVEL", "INFO")
    )
    
    # Agent configuration
    agent_config = ADKAgentConfig(
        model=os.getenv("GOOGLE_MODEL", "gemini-1.5-flash"),
        api_key=os.getenv("GOOGLE_API_KEY"),
        temperature=float(os.getenv("MODEL_TEMPERATURE", "0.7")),
        max_tokens=int(os.getenv("MODEL_MAX_TOKENS", "1000")),
        enable_session=os.getenv("ENABLE_SESSION", "true").lower() == "true",
        enable_artifacts=os.getenv("ENABLE_ARTIFACTS", "true").lower() == "true",
        enable_streaming=os.getenv("ENABLE_STREAMING", "false").lower() == "true"
    )
    
    # Environment configuration
    env_config = ADKEnvironmentConfig(
        google_api_key=os.getenv("GOOGLE_API_KEY"),
        openweathermap_api_key=os.getenv("OPENWEATHERMAP_API_KEY"),
        google_project_id=os.getenv("GOOGLE_PROJECT_ID"),
        google_location=os.getenv("GOOGLE_LOCATION", "us-central1"),
        database_url=os.getenv("DATABASE_URL"),
        redis_url=os.getenv("REDIS_URL"),
        auth_enabled=os.getenv("AUTH_ENABLED", "false").lower() == "true",
        auth_secret_key=os.getenv("AUTH_SECRET_KEY"),
        rate_limit=int(os.getenv("RATE_LIMIT", "100")),
        cache_ttl=int(os.getenv("CACHE_TTL", "3600"))
    )
    
    # Complete configuration
    config = ADKConfig(
        server=server_config,
        agent=agent_config,
        environment=env_config,
        agents_directory=os.getenv("AGENTS_DIRECTORY", "agents"),
        enabled_agents=os.getenv("ENABLED_AGENTS", 
            "calculator,weather,translator,coordinator,router,data_analysis,web_research,vision"
        ).split(","),
        discovery_mode=os.getenv("DISCOVERY_MODE", "auto"),
        parallel_execution=os.getenv("PARALLEL_EXECUTION", "true").lower() == "true",
        max_concurrent_tasks=int(os.getenv("MAX_CONCURRENT_TASKS", "10"))
    )
    
    return config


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
        # Load and validate configuration
        config = load_adk_config()
        validation_results["config"] = config
        
        # Check required environment variables
        required_vars = ["GOOGLE_API_KEY"]
        for var in required_vars:
            if not os.getenv(var):
                validation_results["errors"].append(f"Missing required environment variable: {var}")
                validation_results["valid"] = False
        
        # Check optional but recommended variables
        recommended_vars = {
            "OPENWEATHERMAP_API_KEY": "Weather agent functionality",
            "GOOGLE_PROJECT_ID": "Google Cloud integration",
            "DATABASE_URL": "Persistent session storage"
        }
        
        for var, purpose in recommended_vars.items():
            if not os.getenv(var):
                validation_results["warnings"].append(f"Optional variable {var} not set (needed for: {purpose})")
        
        # Validate agent directory exists
        agents_dir = Path(config.agents_directory)
        if not agents_dir.exists():
            validation_results["errors"].append(f"Agents directory not found: {agents_dir}")
            validation_results["valid"] = False
        
        # Check for agent.py files in enabled agents
        for agent_name in config.enabled_agents:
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

# Google API Key (required)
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
ADK_LOG_LEVEL=INFO

# Session database URL (optional, defaults to memory)
# ADK_SESSION_DB_URL=sqlite:///adk_sessions.db

# Artifact storage backend (memory, file, gcs)
ADK_ARTIFACT_STORAGE=memory

# ============================================
# AGENT SETTINGS
# ============================================

# Default model for agents
GOOGLE_MODEL=gemini-1.5-flash

# Model parameters
MODEL_TEMPERATURE=0.7
MODEL_MAX_TOKENS=1000

# Agent features
ENABLE_SESSION=true
ENABLE_ARTIFACTS=true
ENABLE_STREAMING=false

# ============================================
# OPTIONAL API KEYS
# ============================================

# OpenWeatherMap API key (for weather agent)
# OPENWEATHERMAP_API_KEY=your_openweathermap_key

# Google Cloud Project settings
# GOOGLE_PROJECT_ID=your_project_id
# GOOGLE_LOCATION=us-central1

# ============================================
# AGENT DISCOVERY
# ============================================

# Directory containing agents
AGENTS_DIRECTORY=agents

# Enabled agents (comma-separated)
ENABLED_AGENTS=calculator,weather,translator,coordinator,router,data_analysis,web_research,vision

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

# Redis URL for caching
# REDIS_URL=redis://localhost:6379/0

# ============================================
# SECURITY SETTINGS (Optional)
# ============================================

# Enable authentication
AUTH_ENABLED=false

# Secret key for authentication
# AUTH_SECRET_KEY=your_secret_key_here
"""
    
    with open(output_path, 'w') as f:
        f.write(env_content)
    
    print(f"ADK environment template written to: {output_path}")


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
        print(f"   Server: {config.server.host}:{config.server.port}")
        print(f"   Agents: {', '.join(config.enabled_agents)}")
    else:
        print("\n❌ ADK environment needs configuration")
        print("   Run: python config/adk_config.py --generate-env")
    
    # Generate environment file if requested
    if len(sys.argv) > 1 and sys.argv[1] == "--generate-env":
        generate_adk_env_file()