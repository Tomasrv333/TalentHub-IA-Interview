"""App settings — loaded from environment variables / .env file via pydantic-settings."""

from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=[".env", ".env.local"],  # .env.local sobreescribe .env (nunca commitear .env.local)
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    # Supabase
    supabase_url: str = Field(..., description="Supabase project URL")
    supabase_service_role_key: str = Field(..., description="Service role key for backend ops")
    supabase_anon_key: str = Field(..., description="Anon/public key")
    supabase_jwt_secret: str = Field(..., description="JWT secret to validate frontend tokens")

    # Ollama
    ollama_endpoint: str = "http://localhost:11434"
    ollama_model: str = ""
    ollama_timeout: int = 30
    ollama_temperature: float = 0.7

    # Whisper
    whisper_model_size: str = "base"
    whisper_device: str = "cpu"

    # App
    environment: str = "development"
    allowed_origins: list[str] = ["http://localhost:3000"]
    log_level: str = "INFO"

    @property
    def is_production(self) -> bool:
        return self.environment == "production"


@lru_cache
def get_settings() -> Settings:
    return Settings()
