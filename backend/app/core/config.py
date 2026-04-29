"""Application configuration management."""

from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime settings loaded from environment variables."""

    app_name: str = "AI Log Anomaly Detection"
    api_prefix: str = "/api"
    model_path: str = "ml/models/isolation_forest.pkl"
    model_contamination: float = Field(default=0.05, ge=0.0, le=0.5)
    log_level: str = "INFO"

    model_config = SettingsConfigDict(env_file=".env", env_prefix="ALAD_")


@lru_cache

def get_settings() -> Settings:
    """Return cached application settings instance."""

    return Settings()
