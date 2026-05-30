"""
FastAPI dependency injection — resolves services and validates JWT from Supabase Auth.
The frontend handles login via Supabase Auth; this API validates the resulting JWT.
"""

from __future__ import annotations

from functools import lru_cache
from typing import Annotated

import structlog
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError, jwt
from supabase import AsyncClient, acreate_client

from aura_interviewer.core.exceptions import UnauthorizedException
from aura_interviewer.infrastructure.config import Settings, get_settings
from aura_interviewer.infrastructure.external_services.ollama.ollama_service import OllamaService
from aura_interviewer.infrastructure.external_services.storage.supabase_storage import SupabaseStorageService
from aura_interviewer.infrastructure.external_services.whisper.whisper_service import WhisperTranscriptionService
from aura_interviewer.infrastructure.persistence.repositories.supabase_recruiter_repository import SupabaseRecruiterRepository
from aura_interviewer.infrastructure.persistence.repositories.supabase_job_repository import SupabaseJobPostingRepository

logger = structlog.get_logger(__name__)
_bearer = HTTPBearer()


async def get_supabase_client(settings: Annotated[Settings, Depends(get_settings)]) -> AsyncClient:
    return await acreate_client(settings.supabase_url, settings.supabase_service_role_key)


async def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials, Depends(_bearer)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> dict:
    """Validate Supabase JWT and return the decoded claims (sub = user UUID)."""
    try:
        payload = jwt.decode(
            credentials.credentials,
            settings.supabase_jwt_secret,
            algorithms=["HS256"],
            audience="authenticated",
        )
        return payload
    except JWTError as exc:
        logger.warning("auth.jwt_invalid", error=str(exc))
        raise UnauthorizedException("Token inválido o expirado.")


def get_ollama_service(settings: Annotated[Settings, Depends(get_settings)]) -> OllamaService:
    return OllamaService(settings)


def get_whisper_service(settings: Annotated[Settings, Depends(get_settings)]) -> WhisperTranscriptionService:
    return WhisperTranscriptionService(settings)


async def get_storage_service(
    client: Annotated[AsyncClient, Depends(get_supabase_client)],
) -> SupabaseStorageService:
    return SupabaseStorageService(client)


async def get_recruiter_repository(
    client: Annotated[AsyncClient, Depends(get_supabase_client)],
) -> SupabaseRecruiterRepository:
    return SupabaseRecruiterRepository(client)


async def get_job_repository(
    client: Annotated[AsyncClient, Depends(get_supabase_client)],
) -> SupabaseJobPostingRepository:
    return SupabaseJobPostingRepository(client)
