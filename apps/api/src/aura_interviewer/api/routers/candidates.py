"""
Candidates Router (US09 + US10)
01. POST /candidates/cv   Recibe PDF, extrae texto, sube a Storage (sin auth).
02. POST /candidates      Crea candidato vinculado a una vacante (sin auth).
"""

from __future__ import annotations

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, File, Form, UploadFile, status

from aura_interviewer.api.dependencies import (
    get_candidate_repository,
    get_job_repository,
    get_pdf_extractor,
    get_storage_service,
)
from aura_interviewer.application.common.models import ApiResponse
from aura_interviewer.application.features.candidates.dtos import (
    CandidateResponse,
    CreateCandidateRequest,
    CvUploadResponse,
)
from aura_interviewer.application.features.candidates.handlers import (
    CreateCandidateHandler,
    UploadCvHandler,
)
from aura_interviewer.core.exceptions import ValidationException
from aura_interviewer.core.interfaces.repositories.base import ICandidateRepository, IJobPostingRepository
from aura_interviewer.core.interfaces.services.base import IStorageService
from aura_interviewer.infrastructure.external_services.pdf.pdf_extractor import PdfExtractorService

router = APIRouter(prefix="/candidates", tags=["candidates"])

_MAX_CV_BYTES = 5 * 1024 * 1024  # 5 MB


@router.post(
    "/cv",
    response_model=ApiResponse[CvUploadResponse],
    status_code=status.HTTP_200_OK,
    summary="Recibe un CV en PDF, extrae su texto y lo sube a Storage.",
)
async def upload_cv(
    file: Annotated[UploadFile, File(description="Archivo PDF del CV (máx 5 MB)")],
    job_id: Annotated[UUID, Form(description="ID de la vacante a la que aplica")],
    job_repo: Annotated[IJobPostingRepository, Depends(get_job_repository)] = None,
    pdf_service: Annotated[PdfExtractorService, Depends(get_pdf_extractor)] = None,
    storage: Annotated[IStorageService, Depends(get_storage_service)] = None,
) -> ApiResponse[CvUploadResponse]:
    if file.content_type != "application/pdf":
        raise ValidationException("Solo se aceptan archivos PDF.")

    content = await file.read()
    if len(content) > _MAX_CV_BYTES:
        raise ValidationException("El archivo supera el límite de 5 MB.")

    result = await UploadCvHandler(
        job_repo=job_repo,
        pdf_service=pdf_service,
        storage_service=storage,
    ).execute(job_id, content, file.filename or "cv.pdf")

    return ApiResponse.ok(result)


@router.post(
    "",
    response_model=ApiResponse[CandidateResponse],
    status_code=status.HTTP_201_CREATED,
    summary="Registra un candidato vinculado a una vacante.",
)
async def create_candidate(
    req: CreateCandidateRequest,
    repo: Annotated[ICandidateRepository, Depends(get_candidate_repository)] = None,
) -> ApiResponse[CandidateResponse]:
    result = await CreateCandidateHandler(repo=repo).execute(req)
    return ApiResponse.ok(result)
