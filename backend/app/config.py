"""
Configuration management for QUANTARA.

Loads environment variables safely from backend/.env so API keys
never leak into frontend code or version control.
"""

from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables or .env."""

    APP_NAME: str = "QUANTARA API"
    APP_ENV: str = "development"
    DEBUG: bool = True

    DATABASE_URL: str = "sqlite:///./quantara.db"
    MONGODB_URI: str = ""
    MONGODB_DB_NAME: str = "quantara"
    CORS_ORIGINS: str = "http://localhost:5173,http://127.0.0.1:5173"

    # LLM Provider Configuration ("none" | "openai" | "gemini")
    LLM_PROVIDER: str = "none"
    OPENAI_API_KEY: str = ""
    OPENAI_MODEL: str = "gpt-4o-mini"
    GEMINI_API_KEY: str = ""
    GEMINI_MODEL: str = "gemini-2.0-flash"

    # Safety guards to prevent infinite loops or runaway execution
    MAX_AGENT_STEPS: int = 25
    SIMULATION_TIMEOUT_SECONDS: int = 30
    MAX_RETRIES_PER_TASK: int = 2

    # First-run seed flag (seeded runs are marked is_sample=True)
    SEED_SAMPLE_DATA: bool = True

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def cors_origin_list(self) -> List[str]:
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",") if origin.strip()]

    @property
    def active_execution_mode(self) -> str:
        """
        Return the honest execution mode based on actual backend configuration.
        Never claim LLM-powered execution when no API key is configured.
        """
        provider = (self.LLM_PROVIDER or "none").lower().strip()
        if provider == "openai" and self.OPENAI_API_KEY.strip():
            return "llm_openai"
        if provider == "gemini" and self.GEMINI_API_KEY.strip():
            return "llm_gemini"
        return "deterministic_engine"


settings = Settings()
