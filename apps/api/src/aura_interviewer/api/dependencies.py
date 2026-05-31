"""
FastAPI dependency injection — resolves services and validates JWT from Supabase Auth.
The frontend handles login via Supabase Auth; this API validates the resulting JWT.
"""

from __future__ import annotations

from typing import Annotated

import structlog
from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from supabase import AsyncClient, acreate_client

from aura_interviewer.core.exceptions import ExternalServiceException, UnauthorizedException
from aura_interviewer.infrastructure.config import Settings, get_settings
from aura_interviewer.infrastructure.external_services.ollama.ollama_service import OllamaService
from aura_interviewer.infrastructure.external_services.storage.supabase_storage import SupabaseStorageService
from aura_interviewer.infrastructure.external_services.whisper.whisper_service import WhisperTranscriptionService
from aura_interviewer.infrastructure.external_services.gemini.gemini_service import GeminiService
from aura_interviewer.infrastructure.external_services.pdf.pdf_extractor import PdfExtractorService
from aura_interviewer.infrastructure.persistence.repositories.supabase_candidate_repository import SupabaseCandidateRepository
from aura_interviewer.infrastructure.persistence.repositories.supabase_interview_repository import SupabaseInterviewRepository
from aura_interviewer.infrastructure.persistence.repositories.supabase_recruiter_repository import SupabaseRecruiterRepository
from aura_interviewer.infrastructure.persistence.repositories.supabase_job_repository import SupabaseJobPostingRepository

logger = structlog.get_logger(__name__)
_bearer = HTTPBearer()


async def get_supabase_client(settings: Annotated[Settings, Depends(get_settings)]) -> AsyncClient:
    return await acreate_client(settings.supabase_url, settings.supabase_service_role_key)


async def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials, Depends(_bearer)],
    client: Annotated[AsyncClient, Depends(get_supabase_client)],
) -> dict:
    """Valida el JWT llamando a Supabase Auth (funciona con HS256, RS256, etc.)
    y retorna {sub: uuid, email: str}.
    """
    try:
        response = await client.auth.get_user(credentials.credentials)
        user = response.user
        if not user:
            raise UnauthorizedException("Token inválido o expirado.")
        return {"sub": str(user.id), "email": user.email or ""}
    except UnauthorizedException:
        raise
    except Exception as exc:
        logger.warning("auth.jwt_invalid", error=str(exc))
        raise UnauthorizedException("Token inválido o expirado.")


def get_ollama_service(settings: Annotated[Settings, Depends(get_settings)]) -> OllamaService:
    return OllamaService(settings)


def get_llm_service(settings: Annotated[Settings, Depends(get_settings)]) -> OllamaService | GeminiService:
    """Selecciona el proveedor LLM según LLM_PROVIDER en .env: 'ollama' | 'gemini'."""
    if settings.llm_provider == "gemini":
        if not settings.gemini_api_key:
            raise ExternalServiceException("Gemini", "GEMINI_API_KEY no configurado.")
        return GeminiService(settings)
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


async def get_candidate_repository(
    client: Annotated[AsyncClient, Depends(get_supabase_client)],
) -> SupabaseCandidateRepository:
    return SupabaseCandidateRepository(client)


def get_pdf_extractor() -> PdfExtractorService:
    return PdfExtractorService()


async def get_interview_repository(
    client: Annotated[AsyncClient, Depends(get_supabase_client)],
) -> SupabaseInterviewRepository:
    return SupabaseInterviewRepository(client)
