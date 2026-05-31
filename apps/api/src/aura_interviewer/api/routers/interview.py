"""
Interview Router (US14 + US12 + US13)
01. POST /interview/sessions  Crea sesión, analiza CV con LLM, retorna preguntas semilla.
"""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, status

from aura_interviewer.api.dependencies import (
    get_candidate_repository,
    get_interview_repository,
    get_ollama_service,
)
from aura_interviewer.application.common.models import ApiResponse
from aura_interviewer.application.features.interview.dtos import InitSessionRequest, InitSessionResponse
from aura_interviewer.application.features.interview.handlers import InitSessionHandler
from aura_interviewer.core.interfaces.repositories.base import ICandidateRepository, IInterviewRepository
from aura_interviewer.core.interfaces.services.base import ILlmService

router = APIRouter(prefix="/interview", tags=["interview"])


@router.post(
    "/sessions",
    response_model=ApiResponse[InitSessionResponse],
    status_code=status.HTTP_201_CREATED,
    summary="Inicializa una sesión de entrevista y genera las preguntas semilla con IA.",
)
async def init_session(
    req: InitSessionRequest,
    candidate_repo: Annotated[ICandidateRepository, Depends(get_candidate_repository)] = None,
    interview_repo: Annotated[IInterviewRepository, Depends(get_interview_repository)] = None,
    llm: Annotated[ILlmService, Depends(get_ollama_service)] = None,
) -> ApiResponse[InitSessionResponse]:
    result = await InitSessionHandler(
        candidate_repo=candidate_repo,
        interview_repo=interview_repo,
        llm_service=llm,
    ).execute(req)
    return ApiResponse.ok(result)
