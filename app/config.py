from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_env: str = "development"
    log_level: str = "INFO"
    t_ai_api_key: str
    database_url: str = "sqlite:///./t_ai.db"
    redis_url: str = "redis://localhost:6379/0"
    # Ollama's OpenAI-compatible endpoint; no model API key is required.
    model_base_url: str = "http://127.0.0.1:11434/v1"
    model_api_key: str = ""
    model_name: str = "qwen2.5:1.5b"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")


@lru_cache
def get_settings() -> Settings:
    return Settings()
