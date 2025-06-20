import os
from pathlib import Path
from typing import Optional, Dict, Any, List
from pydantic import Field, validator
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class GoogleCloudSettings(BaseSettings):
    """Google Cloud Platform settings."""
    project_id: Optional[str] = Field(None, env="GOOGLE_CLOUD_PROJECT")
    credentials_path: Optional[str] = Field(None, env="GOOGLE_APPLICATION_CREDENTIALS")
    location: str = Field("us-central1", env="GOOGLE_LOCATION")
    
    class Config:
        env_file = ".env"


class VertexAISettings(BaseSettings):
    """Vertex AI specific settings."""
    location: str = Field("us-central1", env="VERTEX_AI_LOCATION")
    endpoint: Optional[str] = Field(None, env="VERTEX_AI_ENDPOINT")
    model: str = Field("gemini-1.5-flash", env="VERTEX_AI_MODEL")
    
    class Config:
        env_file = ".env"


class BigQuerySettings(BaseSettings):
    """BigQuery settings."""
    dataset: Optional[str] = Field(None, env="BIGQUERY_DATASET")
    table: Optional[str] = Field(None, env="BIGQUERY_TABLE")
    
    class Config:
        env_file = ".env"


class DatabaseSettings(BaseSettings):
    """Database connection settings."""
    url: Optional[str] = Field(None, env="DATABASE_URL")
    mongodb_uri: Optional[str] = Field(None, env="MONGODB_URI")
    
    class Config:
        env_file = ".env"


class AgentSettings(BaseSettings):
    """Agent configuration settings."""
    model: str = Field("gemini-1.5-flash", env="AGENT_MODEL")
    temperature: float = Field(0.7, env="AGENT_TEMPERATURE")
    max_tokens: int = Field(1000, env="AGENT_MAX_TOKENS")
    enable_session: bool = Field(True, env="ENABLE_SESSION")
    enable_artifacts: bool = Field(True, env="ENABLE_ARTIFACTS")
    enable_streaming: bool = Field(False, env="ENABLE_STREAMING")
    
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
    
    class Config:
        env_file = ".env"


class ADKServerSettings(BaseSettings):
    """ADK Server and A2A Protocol settings."""
    host: str = Field("0.0.0.0", env="ADK_HOST")
    port: int = Field(8000, env="ADK_PORT")
    workers: int = Field(1, env="ADK_WORKERS")
    session_db_url: Optional[str] = Field(None, env="ADK_SESSION_DB_URL")
    artifact_storage: str = Field("memory", env="ADK_ARTIFACT_STORAGE")
    enable_auth: bool = Field(False, env="AUTH_ENABLED")
    api_key: Optional[str] = Field(None, env="AUTH_SECRET_KEY")
    
    @validator('port')
    def validate_port(cls, v):
        if not 1 <= v <= 65535:
            raise ValueError('Port must be between 1 and 65535')
        return v
    
    class Config:
        env_file = ".env"


class ToolSettings(BaseSettings):
    """Tool configuration settings."""
    enable_web_tools: bool = Field(True, env="ENABLE_WEB_TOOLS")
    enable_data_tools: bool = Field(True, env="ENABLE_DATA_TOOLS")
    selenium_driver_path: Optional[str] = Field(None, env="SELENIUM_DRIVER_PATH")
    
    class Config:
        env_file = ".env"


class EvaluationSettings(BaseSettings):
    """Evaluation and metrics settings."""
    enabled: bool = Field(True, env="EVALUATION_ENABLED")
    metrics_export_path: str = Field("./metrics", env="METRICS_EXPORT_PATH")
    test_suite_path: str = Field("./tests/test_suites", env="TEST_SUITE_PATH")
    
    class Config:
        env_file = ".env"


class DeploymentSettings(BaseSettings):
    """Deployment configuration."""
    mode: str = Field("development", env="DEPLOYMENT_MODE")  # development, staging, production
    log_level: str = Field("INFO", env="LOG_LEVEL")
    rate_limit: int = Field(100, env="RATE_LIMIT")
    cache_ttl: int = Field(3600, env="CACHE_TTL")
    state_backend: str = Field("memory", env="STATE_BACKEND")  # memory, redis, file
    state_file_path: str = Field("./state", env="STATE_FILE_PATH")
    
    @property
    def is_production(self) -> bool:
        return self.mode == "production"
    
    @property
    def is_development(self) -> bool:
        return self.mode == "development"
    
    @validator('log_level')
    def validate_log_level(cls, v):
        valid_levels = ['DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL']
        if v.upper() not in valid_levels:
            raise ValueError(f'Log level must be one of {valid_levels}')
        return v.upper()
    
    @validator('state_backend')
    def validate_state_backend(cls, v):
        valid_backends = ['memory', 'redis', 'file']
        if v not in valid_backends:
            raise ValueError(f'State backend must be one of {valid_backends}')
        return v
    
    class Config:
        env_file = ".env"


class LangfuseSettings(BaseSettings):
    """Langfuse observability settings."""
    public_key: Optional[str] = Field(None, env="LANGFUSE_PUBLIC_KEY")
    secret_key: Optional[str] = Field(None, env="LANGFUSE_SECRET_KEY")
    host: Optional[str] = Field(None, env="LANGFUSE_HOST")  # For self-hosted instances
    enabled: bool = Field(True, env="LANGFUSE_ENABLED")
    
    class Config:
        env_file = ".env"


class AgentDiscoverySettings(BaseSettings):
    """Agent discovery and management settings."""
    agents_directory: str = Field("agents", env="AGENTS_DIRECTORY")
    enabled_agents: List[str] = Field(
        default_factory=lambda: [
            "calculator", "weather", "translator", "coordinator",
            "router", "data-analyst", "web_research", "vision-analyst", 
            "notion", "master_architect"
        ], 
        env="ENABLED_AGENTS"
    )
    discovery_mode: str = Field("auto", env="DISCOVERY_MODE")
    parallel_execution: bool = Field(True, env="PARALLEL_EXECUTION")
    max_concurrent_tasks: int = Field(10, env="MAX_CONCURRENT_TASKS")
    
    @validator('discovery_mode')
    def validate_discovery_mode(cls, v):
        valid_modes = ['auto', 'manual', 'dynamic']
        if v not in valid_modes:
            raise ValueError(f'Discovery mode must be one of {valid_modes}')
        return v
    
    @validator('enabled_agents', pre=True)
    def parse_enabled_agents(cls, v):
        if isinstance(v, str):
            return v.split(',')
        return v
    
    class Config:
        env_file = ".env"


class ExternalAPISettings(BaseSettings):
    """External API keys and configurations."""
    google_api_key: Optional[str] = Field(None, env="GOOGLE_API_KEY")
    openai_api_key: Optional[str] = Field(None, env="OPENAI_API_KEY")
    anthropic_api_key: Optional[str] = Field(None, env="ANTHROPIC_API_KEY")
    openweathermap_api_key: Optional[str] = Field(None, env="OPENWEATHERMAP_API_KEY")
    redis_url: Optional[str] = Field(None, env="REDIS_URL")
    
    class Config:
        env_file = ".env"


class Settings:
    """Main settings class aggregating all configurations."""
    
    def __init__(self):
        self.google_cloud = GoogleCloudSettings()
        self.vertex_ai = VertexAISettings()
        self.bigquery = BigQuerySettings()
        self.database = DatabaseSettings()
        self.agent = AgentSettings()
        self.adk_server = ADKServerSettings()
        self.tools = ToolSettings()
        self.evaluation = EvaluationSettings()
        self.deployment = DeploymentSettings()
        self.langfuse = LangfuseSettings()
        self.agent_discovery = AgentDiscoverySettings()
        self.external_api = ExternalAPISettings()
        
        # Legacy compatibility
        self.a2a = self.adk_server  # Alias for backward compatibility
        
        # Create necessary directories
        self._create_directories()
    
    def _create_directories(self):
        """Create necessary directories if they don't exist."""
        Path(self.evaluation.metrics_export_path).mkdir(parents=True, exist_ok=True)
        Path(self.evaluation.test_suite_path).mkdir(parents=True, exist_ok=True)
    
    def get_model_config(self) -> Dict[str, Any]:
        """Get model configuration for agents."""
        return {
            "model": self.agent.model,
            "temperature": self.agent.temperature,
            "max_tokens": self.agent.max_tokens,
            "enable_session": self.agent.enable_session,
            "enable_artifacts": self.agent.enable_artifacts,
            "enable_streaming": self.agent.enable_streaming
        }
    
    def get_vertex_ai_config(self) -> Dict[str, Any]:
        """Get Vertex AI configuration."""
        return {
            "project": self.google_cloud.project_id,
            "location": self.vertex_ai.location,
            "endpoint": self.vertex_ai.endpoint,
            "model": self.vertex_ai.model
        }
    
    def validate_production_settings(self) -> bool:
        """Validate settings for production deployment."""
        errors = []
        
        if self.deployment.is_production:
            # Check required settings
            if not self.google_cloud.project_id:
                errors.append("GOOGLE_CLOUD_PROJECT is required for production")
            
            if self.adk_server.enable_auth and not self.adk_server.api_key:
                errors.append("AUTH_SECRET_KEY is required when authentication is enabled")
            
            if not self.google_cloud.credentials_path:
                errors.append("GOOGLE_APPLICATION_CREDENTIALS is required for production")
        
        # Always required
        if not self.external_api.google_api_key and not self.google_cloud.credentials_path:
            errors.append("Either GOOGLE_API_KEY or GOOGLE_APPLICATION_CREDENTIALS is required")
        
        if errors:
            for error in errors:
                print(f"Configuration Error: {error}")
            return False
        
        return True
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert all settings to dictionary."""
        return {
            "google_cloud": self.google_cloud.dict(),
            "vertex_ai": self.vertex_ai.dict(),
            "bigquery": self.bigquery.dict(),
            "database": self.database.dict(),
            "agent": self.agent.dict(),
            "adk_server": self.adk_server.dict(),
            "tools": self.tools.dict(),
            "evaluation": self.evaluation.dict(),
            "deployment": self.deployment.dict(),
            "langfuse": self.langfuse.dict(),
            "agent_discovery": self.agent_discovery.dict(),
            "external_api": self.external_api.dict()
        }
    
    def get_adk_config(self) -> Dict[str, Any]:
        """Get ADK-compatible configuration."""
        return {
            "server": {
                "host": self.adk_server.host,
                "port": self.adk_server.port,
                "workers": self.adk_server.workers,
                "session_db_url": self.adk_server.session_db_url,
                "artifact_storage": self.adk_server.artifact_storage,
                "log_level": self.deployment.log_level
            },
            "agent": {
                "model": self.agent.model,
                "api_key": self.external_api.google_api_key,
                "temperature": self.agent.temperature,
                "max_tokens": self.agent.max_tokens,
                "enable_session": self.agent.enable_session,
                "enable_artifacts": self.agent.enable_artifacts,
                "enable_streaming": self.agent.enable_streaming
            },
            "environment": {
                "google_api_key": self.external_api.google_api_key,
                "openweathermap_api_key": self.external_api.openweathermap_api_key,
                "google_project_id": self.google_cloud.project_id,
                "google_location": self.google_cloud.location,
                "database_url": self.database.url,
                "redis_url": self.external_api.redis_url,
                "auth_enabled": self.adk_server.enable_auth,
                "auth_secret_key": self.adk_server.api_key,
                "rate_limit": self.deployment.rate_limit,
                "cache_ttl": self.deployment.cache_ttl
            },
            "agents_directory": self.agent_discovery.agents_directory,
            "enabled_agents": self.agent_discovery.enabled_agents,
            "discovery_mode": self.agent_discovery.discovery_mode,
            "parallel_execution": self.agent_discovery.parallel_execution,
            "max_concurrent_tasks": self.agent_discovery.max_concurrent_tasks
        }


# Global settings instance
settings = Settings()