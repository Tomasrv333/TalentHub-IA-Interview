"""App settings — loaded from environment variables / .env file via pydantic-settings."""

import json
from functools import lru_cache

from pydantic import Field, field_validator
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
    supabase_jwt_secret: str = Field(default="", description="Obsoleto — la validación ahora usa supabase.auth.get_user()")

    # LLM provider: "ollama" | "gemini"
    llm_provider: str = "ollama"

    # Ollama
    ollama_endpoint: str = "http://localhost:11434"
    ollama_model: str = ""
    ollama_timeout: int = 120
    ollama_temperature: float = 0.7

    # Gemini
    gemini_api_key: str = ""
    gemini_model: str = "gemini-flash-latest"
    gemini_timeout: int = 30

    # Whisper
    whisper_model_size: str = "base"
    whisper_device: str = "cpu"

    # App
    environment: str = "development"
    # str | list[str] evita que pydantic-settings intente json.loads() antes del validator
    allowed_origins: str | list[str] = "http://localhost:3000"
    log_level: str = "INFO"

    @field_validator("allowed_origins", mode="before")
    @classmethod
    def parse_allowed_origins(cls, v: object) -> list[str]:
        """Acepta string simple, coma-separado o JSON array.
        Ej.: http://localhost:3000  |  http://a,http://b  |  ["http://a","http://b"]
        """
        if isinstance(v, list):
            return v
        if isinstance(v, str):
            stripped = v.strip()
            if stripped.startswith("["):
                return json.loads(stripped)
            return [o.strip() for o in stripped.split(",") if o.strip()]
        return v  # type: ignore[return-value]

    @property
    def is_production(self) -> bool:
        return self.environment == "production"


@lru_cache
def get_settings() -> Settings:
    return Settings()
