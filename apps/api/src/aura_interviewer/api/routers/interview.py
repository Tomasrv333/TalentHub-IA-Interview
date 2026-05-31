"""
Interview Router (US12-US27)
01. POST /interview/sessions                   Crea sesión + preguntas semilla.
02. POST /interview/sessions/{id}/turn         Procesa turno: audio → STT → LLM.
03. POST /interview/sessions/{id}/report       Genera reporte evaluación 0-100 (US24).
04. GET  /interview/sessions/{id}/transcript   Historial completo (US27).
"""

from __future__ import annotations

from uuid import UUID
from typing import Annotated

from fastapi import APIRouter, Depends, File, Form, UploadFile, status

from aura_interviewer.api.dependencies import (
    get_candidate_repository,
    get_interview_repository,
    get_llm_service,
    get_whisper_service,
)
from aura_interviewer.application.common.models import ApiResponse
from aura_interviewer.application.features.interview.dtos import (
    EvaluationReportResponse,
    GenerateReportRequest,
    InitSessionRequest,
    InitSessionResponse,
    MessageResponse,
    TurnResponse,
)
from aura_interviewer.application.features.interview.handlers import (
    GenerateReportHandler,
    GetTranscriptHandler,
    InitSessionHandler,
    ProcessTurnHandler,
)
from aura_interviewer.core.exceptions import ValidationException
from aura_interviewer.core.interfaces.repositories.base import ICandidateRepository, IInterviewRepository
from aura_interviewer.core.interfaces.services.base import ILlmService, ITranscriptionService

router = APIRouter(prefix="/interview", tags=["interview"])

_MAX_AUDIO_BYTES = 25 * 1024 * 1024  # 25 MB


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
    llm: Annotated[ILlmService, Depends(get_llm_service)] = None,
) -> ApiResponse[InitSessionResponse]:
    result = await InitSessionHandler(
        candidate_repo=candidate_repo,
        interview_repo=interview_repo,
        llm_service=llm,
    ).execute(req)
    return ApiResponse.ok(result)


@router.post(
    "/sessions/{session_id}/turn",
    response_model=ApiResponse[TurnResponse],
    status_code=status.HTTP_200_OK,
    summary="Procesa un turno: recibe audio, transcribe con Whisper y obtiene respuesta del agente.",
)
async def process_turn(
    session_id: UUID,
    audio: Annotated[UploadFile, File(description="Audio del candidato (WAV/WebM)")],
    language: Annotated[str, Form(description="Idioma de la entrevista: 'es' o 'en'")] = "es",
    interview_repo: Annotated[IInterviewRepository, Depends(get_interview_repository)] = None,
    llm: Annotated[ILlmService, Depends(get_llm_service)] = None,
    stt: Annotated[ITranscriptionService, Depends(get_whisper_service)] = None,
) -> ApiResponse[TurnResponse]:
    content = await audio.read()
    if len(content) > _MAX_AUDIO_BYTES:
        raise ValidationException("El archivo de audio supera el límite de 25 MB.")

    result = await ProcessTurnHandler(
        interview_repo=interview_repo,
        llm_service=llm,
        transcription_service=stt,
    ).execute(session_id, content, language)

    return ApiResponse.ok(result)


@router.post(
    "/sessions/{session_id}/report",
    response_model=ApiResponse[EvaluationReportResponse],
    status_code=status.HTTP_201_CREATED,
    summary="Genera el reporte de evaluación con score 0-100 al finalizar la entrevista (US24).",
)
async def generate_report(
    session_id: UUID,
    interview_repo: Annotated[IInterviewRepository, Depends(get_interview_repository)] = None,
    llm: Annotated[ILlmService, Depends(get_llm_service)] = None,
) -> ApiResponse[EvaluationReportResponse]:
    result = await GenerateReportHandler(
        interview_repo=interview_repo,
        llm_service=llm,
    ).execute(GenerateReportRequest(session_id=session_id))
    return ApiResponse.ok(result)


@router.get(
    "/sessions/{session_id}/transcript",
    response_model=ApiResponse[list[MessageResponse]],
    status_code=status.HTTP_200_OK,
    summary="Retorna el historial completo de mensajes de la sesión (US27).",
)
async def get_transcript(
    session_id: UUID,
    interview_repo: Annotated[IInterviewRepository, Depends(get_interview_repository)] = None,
) -> ApiResponse[list[MessageResponse]]:
    result = await GetTranscriptHandler(interview_repo=interview_repo).execute(session_id)
    return ApiResponse.ok(result)
