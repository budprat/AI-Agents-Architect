import os
from pathlib import Path
from typing import Optional, Dict, Any
from pydantic import Field
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class GoogleCloudSettings(BaseSettings):
    """Google Cloud Platform settings."""
    project_id: Optional[str] = Field(None, env="GOOGLE_CLOUD_PROJECT")
    credentials_path: Optional[str] = Field(None, env="GOOGLE_APPLICATION_CREDENTIALS")
    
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
    
    class Config:
        env_file = ".env"


class A2ASettings(BaseSettings):
    """A2A Protocol settings."""
    host: str = Field("0.0.0.0", env="A2A_HOST")
    port: int = Field(8000, env="A2A_PORT")
    enable_auth: bool = Field(False, env="A2A_ENABLE_AUTH")
    api_key: Optional[str] = Field(None, env="A2A_API_KEY")
    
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
    
    @property
    def is_production(self) -> bool:
        return self.mode == "production"
    
    @property
    def is_development(self) -> bool:
        return self.mode == "development"
    
    class Config:
        env_file = ".env"


class LangfuseSettings(BaseSettings):
    """Langfuse observability settings."""
    public_key: Optional[str] = Field("pk-lf-d0ef9fb1-346e-44f3-af48-c99a1cbab9d2", env="LANGFUSE_PUBLIC_KEY")
    secret_key: Optional[str] = Field("sk-lf-908f48da-2a72-4602-bf6a-1d00b0704752", env="LANGFUSE_SECRET_KEY")
    host: Optional[str] = Field(None, env="LANGFUSE_HOST")  # For self-hosted instances
    enabled: bool = Field(True, env="LANGFUSE_ENABLED")
    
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
        self.a2a = A2ASettings()
        self.tools = ToolSettings()
        self.evaluation = EvaluationSettings()
        self.deployment = DeploymentSettings()
        self.langfuse = LangfuseSettings()
        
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
            "max_tokens": self.agent.max_tokens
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
            
            if self.a2a.enable_auth and not self.a2a.api_key:
                errors.append("A2A_API_KEY is required when authentication is enabled")
            
            if not self.google_cloud.credentials_path:
                errors.append("GOOGLE_APPLICATION_CREDENTIALS is required for production")
        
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
            "a2a": self.a2a.dict(),
            "tools": self.tools.dict(),
            "evaluation": self.evaluation.dict(),
            "deployment": self.deployment.dict(),
            "langfuse": self.langfuse.dict()
        }


# Global settings instance
settings = Settings()