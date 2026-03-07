"""WCA MCP Server configuration."""

from functools import lru_cache
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings."""
    
    api_base_url: str = "https://www.worldcubeassociation.org/api/v0"
    log_level: str = "INFO"
    request_timeout: float = 30.0
    
    model_config = {
        "env_prefix": "WCA_",
    }


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()
